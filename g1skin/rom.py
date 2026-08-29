"""Phase 12–14: per-pose interference check of the padded robot. A foam surface point on link A interferes when its
distance to link B is less than t_A + t_B(nearest point of B) + alignment tolerance (foam-to-foam), or < t_A (bare B).
Runs the same pose sets as the clearance sweep; reports single-joint ROM loss vs the stock-collision-free range,
grid/canonical/corpus pass rates, and the pads responsible."""
from __future__ import annotations
import os, json, time, numpy as np
from scipy.spatial import cKDTree
from . import assets as A, model as M, poses as P, clearance as CL, panels as PN

TOL = 0.002          # m alignment tolerance
SOFT = 0.001         # m: penetration up to this is foam compression (soft contact), not interference
NPROC = 16
_G = {}


PAD_R = 0.002        # m: a probe/target point belongs to a pad if within this distance of the pad's inner (robot-facing) surface


def pad_point_maps(pads_json, C):
    """Per link: stacked foam thickness per probe / per target point and pad index per probe, by exact shell-face membership
    (a point belongs to a pad if its nearest shell face is one the pad covers). Thickness = sum of layers over that face."""
    J = json.load(open(pads_json)); pad_ids = [p["id"] for p in J["pads"]]
    tprobe = {l: np.zeros(len(C.probe[l])) for l in C.links}; ttarget = {l: np.zeros(len(C.target[l])) for l in C.links}
    padid = {l: np.full(len(C.probe[l]), -1, int) for l in C.links}
    face_t = {}; face_pad = {}
    for k, p in enumerate(J["pads"]):
        l = p["link"]; ff = os.path.join(A.OUT, "panels", "meshes", f"patch_{p['id']}_faces.npy")
        if not os.path.exists(ff): continue
        faces = np.load(ff); m = PN.surface(l)
        ft = face_t.setdefault(l, np.zeros(len(m.faces))); fp = face_pad.setdefault(l, np.full(len(m.faces), -1, int))
        ft[faces] += p["thickness_mm"] * 1e-3
        if p.get("layer", "base") == "base": fp[faces] = k
        else: fp[faces] = np.where(fp[faces] < 0, k, fp[faces])
    for l in C.links:
        if l not in face_t: continue
        m = PN.surface(l); tree = cKDTree(m.triangles_center)
        dp, jp = tree.query(C.probe[l]); ok = dp < 0.004
        tprobe[l][ok] = face_t[l][jp[ok]]; padid[l][ok] = face_pad[l][jp[ok]]
        dt, jt = tree.query(C.target[l]); ok = dt < 0.004; ttarget[l][ok] = face_t[l][jt[ok]]
    return tprobe, ttarget, padid, pad_ids


def _worker(args):
    Q, pid0 = args
    C, links, cand, pairs, jd, hulls, excl, tprobe, ttarget, padid_probe = (_G[k] for k in ("C", "links", "cand", "pairs", "jd", "hulls", "excl", "tprobe", "ttarget", "padid_probe"))
    fk = M.FK(); li = {l: i for i, l in enumerate(links)}
    rad = np.array([C.radius[l][1] for l in links]); res = []
    for k, q in enumerate(Q):
        pi = pid0 + k; fk.set(body29=q); T = {l: fk.pose(l) for l in links}
        cen = np.array([T[l][:3, :3] @ C.radius[l][0] + T[l][:3, 3] for l in links])
        worst = (0.0, None, None, None); pen_stock = 0.0
        for a, b in pairs:
            if np.linalg.norm(cen[li[a]] - cen[li[b]]) > rad[li[a]] + rad[li[b]] + CL.CUTOFF: continue
            Tab = np.linalg.inv(T[b]) @ T[a]; p = C.probe[a] @ Tab[:3, :3].T + Tab[:3, 3]
            d, j = C.tree[b].query(p, distance_upper_bound=CL.CUTOFF)
            if jd[a][b] >= 3 and (a, b) not in excl and b in hulls and not any(f in b for f in CL.FINGER) and not any(f in a for f in CL.FINGER) and d.min() < CL.PEN_TOL * 2:
                pen_stock = max(pen_stock, CL.penetration(p, hulls[b]))
            ta = tprobe[a]; tb = np.where(np.isfinite(d), ttarget[b][np.minimum(j, len(ttarget[b]) - 1)], 0.0)
            need = ta + tb + np.where(ta > 0, TOL, 0.0)
            v = need - d; v[ta <= 0] = -1      # only padded probes of A can interfere
            i = int(np.argmax(v))
            if v[i] > worst[0]:
                worst = (float(v[i]), a, b, int(padid_probe[a][i]))
        res.append((pi, pen_stock, worst))
    return res


def run(pads_json=None, out=None, corpus_target=6000, sets=("corpus", "sweep", "grid", "canon")):
    import multiprocessing as mp
    pads_json = pads_json or os.path.join(A.OUT, "panels", "pads.json"); out = out or os.path.join(A.OUT, "rom")
    os.makedirs(out, exist_ok=True)
    C = CL.Clouds(); jd = A.joint_distance(); hulls, excl = CL.load_hulls(); cand = CL.candidates(); links = C.links
    tprobe, ttarget, padid_probe, pad_ids = pad_point_maps(pads_json, C)
    pairs = [(a, b) for a in cand for b in links if a != b and jd[a][b] >= 1 and not any(h in b for h in CL.HAND) and not any(h in a for h in CL.HAND)]   # hand/wrist contacts are soft, guard-managed
    S = P.all_sets(corpus_target)
    _G.update(C=C, links=links, cand=cand, pairs=pairs, jd=jd, hulls=hulls, excl=excl, tprobe=tprobe, ttarget=ttarget, padid_probe=padid_probe)
    report = {}; t0 = time.time()
    with mp.get_context("fork").Pool(NPROC) as pool:
        for s in sets:
            Q, tags = S[s][0], S[s][1]; n = max(1, len(Q) // (NPROC * 4))
            rows = []
            for r in pool.imap_unordered(_worker, [(Q[i:i + n], i) for i in range(0, len(Q), n)]):
                rows += r
            rows.sort(); report[s] = [dict(tag=tags[pi], stock_pen_mm=round(pen * 1e3, 2), stock_ok=pen <= CL.PEN_TOL, foam_pen_mm=round(w[0] * 1e3, 2),
                                            link=w[1], vs=w[2], pad=pad_ids[w[3]] if w[3] is not None and w[3] >= 0 else None) for pi, pen, w in rows]
            print(f"{s}: {len(Q)} poses, {time.time()-t0:.0f}s", flush=True)
    json.dump(report, open(os.path.join(out, "rom_raw.json"), "w"))
    return summarize(report, S, out)


def summarize(report, S, out):
    names = A.body_joints(); lim = P.limits(); stance = S["stance"]; deg = np.degrees
    # single-joint sweeps: contiguous ranges around stance
    table = []
    sw = report["sweep"]; n = 21
    for i, j in enumerate(names):
        rows = sw[i * n:(i + 1) * n]; vals = np.linspace(lim[j][0], lim[j][1], n)
        ok_stock = np.array([r["stock_ok"] for r in rows]); ok_foam = ok_stock & np.array([r["foam_pen_mm"] <= SOFT * 1e3 for r in rows])
        k0 = int(np.argmin(np.abs(vals - stance[i])))
        def rng(ok):
            lo = k0
            while lo - 1 >= 0 and ok[lo - 1]: lo -= 1
            hi = k0
            while hi + 1 < n and ok[hi + 1]: hi += 1
            return deg(vals[lo]), deg(vals[hi])
        s_lo, s_hi = rng(ok_stock); f_lo, f_hi = rng(ok_foam)
        cause = [(r["tag"].split("=")[-1] + "°", r["pad"], r["vs"], r["foam_pen_mm"]) for r in rows if r["stock_ok"] and r["foam_pen_mm"] > SOFT * 1e3]
        table.append(dict(joint=j, vendor_min=round(deg(lim[j][0]), 1), vendor_max=round(deg(lim[j][1]), 1), stock_min=round(s_lo, 1), stock_max=round(s_hi, 1),
                          foam_min=round(f_lo, 1), foam_max=round(f_hi, 1), lost_deg=round((s_hi - s_lo) - (f_hi - f_lo), 1), cause=cause[:4]))
    def rate(s):
        rows = [r for r in report[s] if r["stock_ok"]]; bad = [r for r in rows if r["foam_pen_mm"] > SOFT * 1e3]
        soft = [r for r in rows if 0 < r["foam_pen_mm"] <= SOFT * 1e3]
        blame = {}
        for r in bad: blame[r["pad"]] = blame.get(r["pad"], 0) + 1
        return dict(stock_ok_poses=len(rows), foam_violations=len(bad), soft_contacts=len(soft), pass_rate=1 - len(bad) / max(len(rows), 1), max_pen_mm=max([r["foam_pen_mm"] for r in bad] + [0]),
                    worst=sorted(bad, key=lambda r: -r["foam_pen_mm"])[:8], blame=sorted(blame.items(), key=lambda x: -x[1])[:12])
    summary = dict(single_joint=table, corpus=rate("corpus"), grid=rate("grid"), canon=rate("canon"), sweep=rate("sweep"))
    json.dump(summary, open(os.path.join(out, "rom_summary.json"), "w"), indent=1)
    with open(os.path.join(out, "rom_table.md"), "w") as f:
        f.write("| joint | vendor min | vendor max | stock-free min | stock-free max | foam min | foam max | lost ° | cause |\n|---|---|---|---|---|---|---|---|---|\n")
        for r in table:
            f.write(f"| {r['joint']} | {r['vendor_min']} | {r['vendor_max']} | {r['stock_min']} | {r['stock_max']} | {r['foam_min']} | {r['foam_max']} | {r['lost_deg']} | {'; '.join(f'{c[0]} {c[1]} vs {c[2]} ({c[3]} mm)' for c in r['cause'])} |\n")
        for s in ("corpus", "canon", "grid"):
            r = summary[s]; f.write(f"\n{s}: {r['foam_violations']} / {r['stock_ok_poses']} stock-valid poses interfere > {SOFT*1e3:.0f} mm (pass {r['pass_rate']*100:.2f} %), {r['soft_contacts']} soft contacts ≤ {SOFT*1e3:.0f} mm, max {r['max_pen_mm']} mm; blame {r['blame'][:6]}\n")
    return summary


if __name__ == "__main__":
    run()
