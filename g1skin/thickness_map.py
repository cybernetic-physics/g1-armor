"""Phase 2/3 product: per-face max-allowable thickness map (exposure ∧ swept clearance ∧ keep-outs), renders, segmentation."""
from __future__ import annotations
import os, json, yaml, numpy as np, trimesh
from . import assets as A, model as M, clearance as CL, panels as PN, mjcf_edit as ME

COLORS = {0.0: (0.55, 0.55, 0.55, 1), 1.5875: (0.95, 0.85, 0.2, 1), 3.175: (0.95, 0.5, 0.1, 1), 6.35: (0.8, 0.1, 0.1, 1), "keepout": (0.7, 0.2, 0.8, 1)}
OP_SETS = ("corpus", "canon")
SKIN_MIN_CLEAR = 0.001   # m: below this the surfaces mate/nest by design → no foam
ALL_SETS = ("corpus", "sweep", "grid", "canon")


def keepouts():
    return yaml.safe_load(open(os.path.join(A.SKIN, "config", "keepouts.yaml")))


def keepout_mask(link, m):
    c = m.triangles_center; mask = np.zeros(len(c), bool); why = []
    for k in keepouts():
        if k["link"] != link:
            continue
        b = np.array(k["box"])
        mask |= (c >= b[:3]).all(1) & (c <= b[3:]).all(1); why.append(k["why"])
    return mask, why


def build(out=os.path.join(A.OUT, "thickness"), cldir=os.path.join(A.OUT, "clearance")):
    os.makedirs(os.path.join(out, "meshes"), exist_ok=True)
    z = np.load(os.path.join(cldir, "clearance.npz")); cand = list(z["cand"])
    fk = M.FK(); fk.set(body29=z["stance"]); clouds = CL.Clouds()
    maps, rows, geoms = {}, [], []
    for l in cand:
        m = PN.surface(l); pr = z[f"probe__{l}"]
        d_op = PN.face_values_from_probes(l, pr, np.min([z[f"{s}__{l}__d"] for s in OP_SETS], axis=0))
        d_all = PN.face_values_from_probes(l, pr, np.min([z[f"{s}__{l}__d"] for s in ALL_SETS], axis=0))
        exp = PN.exposure(l, fk, clouds)
        ko, why = keepout_mask(l, m)
        t_op = CL.quantize(CL.allowed_thickness(d_op)); t_all = CL.quantize(CL.allowed_thickness(d_all))
        # contact skin: 1/16" closed-cell neoprene compresses to <1 mm, so brushing contact is not a kinematic block —
        # every exposed, non-keep-out face that is not a nested/mating surface (clearance ≥ SKIN_MIN_CLEAR) gets the skin class
        skin_op = (t_op == 0) & (d_op >= SKIN_MIN_CLEAR); skin_all = (t_all == 0) & (d_all >= SKIN_MIN_CLEAR)
        t_op[skin_op] = 1.5875; t_all[skin_all] = 1.5875
        t_op[~exp | ko] = 0; t_all[~exp | ko] = 0
        maps[l] = dict(d_op=d_op, d_all=d_all, exposed=exp, keepout=ko, t_op=t_op, t_all=t_all, skin_op=skin_op & exp & ~ko, skin_all=skin_all & exp & ~ko)
        fa = m.area_faces; tot = fa.sum() * 1e4
        row = dict(link=l, area_cm2=round(tot, 1), stl_area_cm2=round(A.link_mesh(l).area * 1e4, 1), exposed_cm2=round(fa[exp].sum() * 1e4, 1), keepout_cm2=round(fa[ko & exp].sum() * 1e4, 1), keepout_why=why,
                   allowed_cm2_all={str(v): round(fa[t_all == v].sum() * 1e4, 1) for v in COLORS if v != "keepout"},
                   allowed_cm2_op={str(v): round(fa[t_op == v].sum() * 1e4, 1) for v in COLORS if v != "keepout"})
        rows.append(row)
        for key, tm, grp in (("all", t_all, 2), ("op", t_op, 3)):
            for v in (1.5875, 3.175, 6.35):
                idx = np.nonzero(tm == v)[0]
                if len(idx) == 0:
                    continue
                sub = m.submesh([idx], append=True, repair=False); sub.merge_vertices(); sub.remove_unreferenced_vertices()
                sub = PN.foam_solid(sub, 0.0008, 0.0006)
                if len(sub.vertices) < 8:
                    continue
                f = os.path.join(out, "meshes", f"{l}__{key}__{str(v).replace('.', 'p')}.stl"); sub.export(f)
                geoms.append(dict(name=f"tm_{key}_{l}_{str(v).replace('.', 'p')}", link=l, file=f, rgba=COLORS[v], group=grp))
        idx = np.nonzero(ko & exp)[0]
        if len(idx):
            sub = m.submesh([idx], append=True, repair=False); sub.merge_vertices(); sub.remove_unreferenced_vertices()
            sub = PN.foam_solid(sub, 0.0008, 0.0004)
            if len(sub.vertices) < 8:
                continue
            f = os.path.join(out, "meshes", f"{l}__keepout.stl"); sub.export(f)
            geoms.append(dict(name=f"tm_{l}_keepout", link=l, file=f, rgba=COLORS["keepout"], group=4))
    np.savez_compressed(os.path.join(out, "face_maps.npz"), **{f"{l}__{k}": v for l, d in maps.items() for k, v in d.items()})
    json.dump(rows, open(os.path.join(out, "thickness_map.json"), "w"), indent=1)
    with open(os.path.join(out, "thickness_map.md"), "w") as f:
        f.write("# Max-allowable thickness map (shell-envelope area cm² per class; 'all' = full vendor joint limits incl. 2-joint grids, 'op' = recorded SONIC envelope + canonical poses)\n\n")
        f.write("| link | total | exposed | keep-out | all: none / 1.59 / 3.18 / 6.35 | op: none / 1.59 / 3.18 / 6.35 |\n|---|---|---|---|---|---|\n")
        for r in rows:
            a, o = r["allowed_cm2_all"], r["allowed_cm2_op"]
            f.write(f"| {r['link']} | {r['area_cm2']} | {r['exposed_cm2']} | {r['keepout_cm2']} | {a['0.0']} / {a['1.5875']} / {a['3.175']} / {a['6.35']} | {o['0.0']} / {o['1.5875']} / {o['3.175']} / {o['6.35']} |\n")
    stock = ME.stock_mjcf(os.path.join(out, "g1_stock.xml"))
    ME.inject(stock, os.path.join(out, "g1_thickness_map.xml"), geoms, os.path.join(out, "meshes"))
    return maps, rows


def render(out=os.path.join(A.OUT, "thickness")):
    import mujoco
    m = mujoco.MjModel.from_xml_path(os.path.join(out, "g1_thickness_map.xml"))
    z = np.load(os.path.join(A.OUT, "clearance", "clearance.npz"))
    fk = M.FK(m); fk.set(body29=z["stance"])
    for v in M.VIEWS:
        M.render(m, fk.d, os.path.join(out, f"thickness_all_{v}.png"), v, geomgroups=(1, 2, 4))
        M.render(m, fk.d, os.path.join(out, f"thickness_op_{v}.png"), v, geomgroups=(1, 3, 4))
    from PIL import Image
    for key in ("all", "op"):
        ims = [Image.open(os.path.join(out, f"thickness_{key}_{v}.png")).crop((300, 100, 980, 1200)) for v in ("front", "left", "rear", "right")]
        W = sum(i.width for i in ims); im = Image.new("RGB", (W, ims[0].height)); x = 0
        for i in ims:
            im.paste(i, (x, 0)); x += i.width
        im.save(os.path.join(out, f"thickness_{key}_4up.png"))


if __name__ == "__main__":
    build(); render()
