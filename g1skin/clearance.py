"""Phase 3: per-surface-point minimum clearance to every other link over pose sets → max allowable foam thickness."""
from __future__ import annotations
import os, json, time, numpy as np
from scipy.spatial import cKDTree
import trimesh
from . import assets as A, model as M, poses as P

CUTOFF = 0.040        # m; clearances beyond this are reported as >= cutoff
TOL_ALIGN = 0.002     # m installation/alignment tolerance
TOL_SAMPLE = 0.002    # m point-sampling error bound
FINGER = ("hand_thumb", "hand_index", "hand_middle")
HAND = ("hand_thumb", "hand_index", "hand_middle", "hand_palm", "wrist_", "logo_link")   # soft/end-effector opponents (hand + wrist gimbal) and the cosmetic logo insert: tracked separately, never block foam
CANDIDATES_EXCLUDE = ("imu", "d435", "mid360")
HULLS = A.HULLS
PEN_TOL = 0.008       # m; hull pieces are thinned to <=4 mm error; squat/crouch corpus poses show up to ~6.6 mm hull overlap by design
NPROC = 16


def links_with_mesh():
    return [l for l in A.urdf()["links"] if A.link_mesh(l) is not None]


def candidates():
    return [l for l in links_with_mesh() if not any(f in l for f in FINGER) and l not in ("logo_link",)]


def load_hulls():
    """Per-link convex pieces as halfspaces (N, d) with inside <=> N·x + d <= 0."""
    d = json.load(open(HULLS)); out = {}
    for l, v in d["links"].items():
        hs = []
        for h in v["hulls"]:
            P = np.array(h["planes"]); V = np.array(h["verts"])
            N, dd = P[:, :3], P[:, 3]
            if np.median(V @ N.T + dd) > 0:      # flip to inside-negative convention
                N, dd = -N, -dd
            hs.append((N, dd))
        out[l] = hs
    excl = {(e["a"], e["b"]) for e in d["exclude"]} | {(e["b"], e["a"]) for e in d["exclude"]}
    return out, excl


def penetration(p, hulls):
    """Max penetration depth (m) of points p into any convex piece (0 if outside all)."""
    best = 0.0
    for N, d in hulls:
        s = p @ N.T + d                     # (n, k) signed distances to planes
        inside = (s <= 0).all(1)
        if inside.any():
            best = max(best, float((-s[inside].max(1)).max()))
    return best


class Clouds:
    """Even surface samples per link (link frame): dense 'target' cloud + kd-tree, sparser 'probe' cloud + normals."""
    def __init__(self, probe_per_cm2=2.0, target_per_cm2=8.0, seed=0):
        self.links = links_with_mesh()
        self.tree, self.target, self.probe, self.probe_n, self.probe_face, self.radius = {}, {}, {}, {}, {}, {}
        for l in self.links:
            m = A.link_mesh(l); a = m.area * 1e4
            nt = int(max(400, a * target_per_cm2)); npb = int(max(200, a * probe_per_cm2))
            pt, _ = trimesh.sample.sample_surface_even(m, nt, seed=seed)
            self.target[l] = pt; self.tree[l] = cKDTree(pt)
            pp, fi = trimesh.sample.sample_surface_even(m, npb, seed=seed + 1)
            self.probe[l] = pp; self.probe_n[l] = m.face_normals[fi]; self.probe_face[l] = fi
            c = m.bounding_sphere
            self.radius[l] = (c.primitive.center, c.primitive.radius)


_G = {}


def _worker2(args):
    Q, pid0 = args
    C, links, cand, pairs, jd, hulls, excl = (_G[k] for k in ("C", "links", "cand", "pairs", "jd", "hulls", "excl"))
    fk = M.FK(); li = {l: i for i, l in enumerate(links)}
    res = {a: dict(d=np.full(len(C.probe[a]), CUTOFF), link=np.full(len(C.probe[a]), -1, int), pose=np.full(len(C.probe[a]), -1, int),
                   dh=np.full(len(C.probe[a]), CUTOFF), linkh=np.full(len(C.probe[a]), -1, int), poseh=np.full(len(C.probe[a]), -1, int)) for a in cand}
    invalid = []
    rad = np.array([C.radius[l][1] for l in links])
    for k, q in enumerate(Q):
        pi = pid0 + k
        fk.set(body29=q)
        T = {l: fk.pose(l) for l in links}
        cen = np.array([T[l][:3, :3] @ C.radius[l][0] + T[l][:3, 3] for l in links])
        hits, pen = [], 0.0
        for a, b in pairs:
            if np.linalg.norm(cen[li[a]] - cen[li[b]]) > rad[li[a]] + rad[li[b]] + CUTOFF:
                continue
            Tab = np.linalg.inv(T[b]) @ T[a]
            p = C.probe[a] @ Tab[:3, :3].T + Tab[:3, 3]
            d, _ = C.tree[b].query(p, distance_upper_bound=CUTOFF)
            hits.append((a, b, d))
            if jd[a][b] >= 3 and (a, b) not in excl and b in hulls and not any(f in b for f in FINGER) and not any(f in a for f in FINGER) and d.min() < PEN_TOL * 2:
                pen = max(pen, penetration(p, hulls[b]))
                if pen > PEN_TOL:
                    break
        if pen > PEN_TOL:
            invalid.append((pi, round(pen * 1e3, 1)))
            continue
        for a, b, d in hits:
            r = res[a]
            if any(h in b for h in HAND):
                better = d < r["dh"]; r["dh"][better] = d[better]; r["linkh"][better] = li[b]; r["poseh"][better] = pi
            else:
                better = d < r["d"]; r["d"][better] = d[better]; r["link"][better] = li[b]; r["pose"][better] = pi
    return res, invalid


def run(out=os.path.join(A.OUT, "clearance"), corpus_target=6000, sets=("corpus", "sweep", "grid", "canon")):
    import multiprocessing as mp
    os.makedirs(out, exist_ok=True)
    C = Clouds(); jd = A.joint_distance(); hulls, excl = load_hulls()
    cand = candidates(); links = C.links
    S = P.all_sets(corpus_target)
    pairs = [(a, b) for a in cand for b in links if a != b and jd[a][b] >= 1]
    _G.update(C=C, links=links, cand=cand, pairs=pairs, jd=jd, hulls=hulls, excl=excl)
    res, invalid = {}, {}
    t0 = time.time()
    with mp.get_context("fork").Pool(NPROC) as pool:
        for s in sets:
            Q = S[s][0]; n = max(1, len(Q) // (NPROC * 4))
            chunks = [(Q[i:i + n], i) for i in range(0, len(Q), n)]
            res[s] = {a: dict(d=np.full(len(C.probe[a]), CUTOFF), link=np.full(len(C.probe[a]), -1, int), pose=np.full(len(C.probe[a]), -1, int),
                              dh=np.full(len(C.probe[a]), CUTOFF), linkh=np.full(len(C.probe[a]), -1, int), poseh=np.full(len(C.probe[a]), -1, int)) for a in cand}
            invalid[s] = []
            for r, inv in pool.imap_unordered(_worker2, chunks):
                invalid[s] += inv
                for a in cand:
                    for dk, lk, pk in (("d", "link", "pose"), ("dh", "linkh", "poseh")):
                        better = r[a][dk] < res[s][a][dk]
                        for k in (dk, lk, pk):
                            res[s][a][k][better] = r[a][k][better]
            print(f"{s}: {len(Q)} poses, {len(invalid[s])} rejected as stock self-colliding, {time.time()-t0:.0f}s", flush=True)
    np.savez_compressed(os.path.join(out, "clearance.npz"),
                        links=np.array(links), cand=np.array(cand), stance=S["stance"],
                        **{f"{s}__{a}__{k}": res[s][a][k] for s in sets for a in cand for k in ("d", "link", "pose", "dh", "linkh", "poseh")},
                        **{f"probe__{a}": C.probe[a] for a in cand}, **{f"probe_n__{a}": C.probe_n[a] for a in cand},
                        **{f"probe_face__{a}": C.probe_face[a] for a in cand},
                        **{f"poses__{s}": S[s][0] for s in sets})
    json.dump({s: S[s][1] for s in sets}, open(os.path.join(out, "pose_tags.json"), "w"))
    json.dump({s: [dict(pose=S[s][1][i], penetration_mm=p) for i, p in sorted(invalid[s])] for s in sets}, open(os.path.join(out, "rejected_poses.json"), "w"), indent=1)
    summary(out)


def allowed_thickness(d, both_padded=True):
    """Max foam thickness (m) per probe point given raw clearance d (m)."""
    free = d - TOL_ALIGN - TOL_SAMPLE
    return np.clip(free / (2 if both_padded else 1), 0, None)


def quantize(t_m):
    t = t_m * 1e3
    out = np.zeros_like(t)
    for v in sorted(A.THICK.values()):
        out[t >= v] = v
    return out


def summary(out=os.path.join(A.OUT, "clearance")):
    z = np.load(os.path.join(out, "clearance.npz"), allow_pickle=True)
    links = list(z["links"]); cand = list(z["cand"]); tags = json.load(open(os.path.join(out, "pose_tags.json")))
    sets = sorted({k.split("__")[0] for k in z.files if "__" in k and not k.startswith(("probe", "poses"))})
    rows = []
    for a in cand:
        m = A.link_mesh(a); fa = m.area_faces; fi = z[f"probe_face__{a}"]
        w = fa[fi] / np.bincount(fi, minlength=len(fa))[fi]  # area weight per probe
        row = dict(link=a, area_cm2=round(m.area * 1e4, 1), n_probe=len(fi))
        for s in sets:
            d = z[f"{s}__{a}__d"]; lk = z[f"{s}__{a}__link"]; po = z[f"{s}__{a}__pose"]
            q = quantize(allowed_thickness(d))
            frac = {f"{v}": round(float(w[q == v].sum() / w.sum()), 3) for v in [0.0] + sorted(A.THICK.values())}
            i = int(np.argmin(d))
            row[s] = dict(min_mm=round(float(d.min()) * 1e3, 1), p05_mm=round(float(np.percentile(d, 5)) * 1e3, 1),
                          median_mm=round(float(np.median(d)) * 1e3, 1),
                          worst_vs=links[lk[i]] if lk[i] >= 0 else None, worst_pose=tags[s][po[i]] if po[i] >= 0 else None,
                          area_frac_by_max_thick_mm=frac,
                          neighbours={links[k]: round(float((w[lk == k]).sum() / w.sum()), 3) for k in np.unique(lk) if k >= 0})
        rows.append(row)
    json.dump(rows, open(os.path.join(out, "summary.json"), "w"), indent=1)
    with open(os.path.join(out, "summary.md"), "w") as f:
        f.write(f"# Clearance summary (raw geometry, m→mm) against rigid links (hands/fingers tracked separately in clearance.npz `dh`). allowed t = (d − {TOL_ALIGN*1e3:.0f} − {TOL_SAMPLE*1e3:.0f} mm)/2 (both sides padded)\n\n")
        for s in sets:
            f.write(f"\n## pose set: {s}\n\n| link | area cm² | min mm | p05 mm | median mm | worst vs | worst pose | area frac allowed 0 / 1.59 / 3.18 / 6.35 |\n|---|---|---|---|---|---|---|---|\n")
            for r in rows:
                x = r[s]; fr = x["area_frac_by_max_thick_mm"]
                f.write(f"| {r['link']} | {r['area_cm2']} | {x['min_mm']} | {x['p05_mm']} | {x['median_mm']} | {x['worst_vs']} | {x['worst_pose']} | {fr['0.0']} / {fr['1.5875']} / {fr['3.175']} / {fr['6.35']} |\n")
    return rows


if __name__ == "__main__":
    run()
