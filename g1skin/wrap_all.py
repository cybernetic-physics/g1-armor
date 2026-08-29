"""Coverage-first panel set for the whole robot (wrap.py per link) → results/panels (pads.json, meshes) → fabrication package."""
from __future__ import annotations
import os, json, numpy as np
from . import assets as A, clearance as CL, panelize as PZ, patterns as PT, panels as PN, wrap as W, flatten as FL
import trimesh

OUT = os.path.join(A.OUT, "panels")


def run(thickness_override=None, notch=None):
    """thickness_override: {link: mm}; notch: {link: [(point_xyz_link_frame, radius_m), ...]} faces removed before wrapping."""
    os.makedirs(os.path.join(OUT, "meshes"), exist_ok=True)
    fm = np.load(os.path.join(A.OUT, "thickness", "face_maps.npz")); pads = []; cover = {}
    for l in CL.candidates():
        if f"{l}__d_all" not in fm.files: continue
        t = (thickness_override or {}).get(l)
        regs = W.build_one(l, fm, t)
        m = PN.surface(l); fa = m.area_faces; exp = fm[f"{l}__exposed"]; ko = fm[f"{l}__keepout"]
        stem = l.replace("_link", "").replace("left_", "").replace("right_", "").replace("_contour", "")
        side = "L" if l.startswith("left_") else ("R" if l.startswith("right_") else "C")
        for k, r in enumerate(regs):
            pid = f"{stem.upper().replace('_', '')}-{side}-{str(r['t']).replace('.', 'p')}-{k + 1:02d}"
            r["id"] = pid; r["side"] = side; pads.append(r)
        _, mask, _ = W.region(l, fm)
        cover[l] = dict(exposed_cm2=float(fa[~ko].sum() * 1e4), keepout_cm2=float(fa[ko].sum() * 1e4), wrap_region_cm2=float(fa[mask].sum() * 1e4),
                        padded_cm2=float(sum(r["area_cm2"] for r in regs)), by_t={str(c): float(sum(r["area_cm2"] for r in regs if r["t"] == c)) for c in (6.35, 3.175, 1.5875)}, n_pads=len(regs))
        print(f"{l:26s} pads {len(regs):2d} padded {cover[l]['padded_cm2']:7.1f} / region {cover[l]['wrap_region_cm2']:7.1f} cm²  " + " ".join(f"[{r['area_cm2']:.0f}cm² p98 {r['met']['strain_p98']*100:.0f}% rms {r['met']['edge_elong_rms']*100:.1f}% d{len(r['darts'])}]" for r in regs), flush=True)
    return pads, cover


def write(pads, cover):
    d = os.path.join(OUT, "meshes"); recs = []
    for p in pads:
        fn = f"foam_{p['id']}.stl"; p["solid"].export(os.path.join(d, fn)); p["patch"].export(os.path.join(d, f"patch_{p['id']}.stl")); np.savez_compressed(os.path.join(d, f"patch_{p['id']}_tv.npz"), V=p["patch"].vertices, t=p["tv"])
        recs.append(dict(id=p["id"], link=p["link"], side=p["side"], thickness_mm=p["t"], area_cm2=round(p["area_cm2"], 2), volume_cm3=round(p["volume_cm3"], 2), stl=fn,
                         flat_bbox_mm=[round(float(x), 1) for x in (p["uv"].max(0) - p["uv"].min(0)) * 1e3], seam=p["seam"], darts=len(p["darts"]), folds=len(p["folds"]), skived_cm2=round(p["skived_cm2"], 1),
                         strain_p98_pct=round(p["met"]["strain_p98"] * 100, 1), rms_strain_pct=round(p["met"]["edge_elong_rms"] * 100, 1), installable=bool(p["met"]["installable"]),
                         max_stretch_pct=round(p["met"]["max_stretch"] * 100, 2), max_compress_pct=round(p["met"]["max_compress"] * 100, 2), max_angular_deg=round(p["met"]["max_angular_deg"], 2), stretch_class=p["met"]["stretch_class"]))
    json.dump(dict(pads=recs, coverage=cover, policy="coverage-first wraps: every exposed non-keep-out, non-nested face; thickness by protection priority; validated by rom.py"), open(os.path.join(OUT, "pads.json"), "w"), indent=1)
    return recs


def fabrication(pads):
    pieces = {}
    for p in pads:
        uv = p["uv"] * 1e3
        skz = {}
        for cls, fsel in p["skive"].items():
            sub = trimesh.Trimesh(np.hstack([uv, np.zeros((len(uv), 1))]), p["cut"].faces[fsel], process=False)
            polys = []
            for comp in trimesh.graph.connected_components(sub.face_adjacency, nodes=np.arange(len(sub.faces)), min_len=1):
                q = sub.submesh([comp], append=True, repair=False)
                if q.area < 100: continue
                from shapely.geometry import Polygon as SP
                loops = FL.boundary_loops(q.faces)
                if loops: polys.append(list(map(list, q.vertices[loops[0]][:, :2])))
            if polys: skz[str(cls)] = polys
        piece = PT.Piece(p["id"], p["link"], p["side"], p["t"], uv, p["cut"].faces, dict(area_cm2=round(p["area_cm2"], 1), skive=skz, skived_cm2=round(p["skived_cm2"], 1)), folds=[(tuple(a), tuple(b)) for a, b in p["folds"]], darts=[])
        if not (np.isfinite(piece.w) and np.isfinite(piece.h)) or piece.w < 2 or piece.h < 2:
            print(f"  pattern skipped (degenerate outline): {p['id']}", flush=True); continue
        pieces.setdefault(p["t"], []).append(piece)
    summary = {}
    for t, ps in pieces.items():
        tagt = str(t).replace(".", "p") + "mm"; dd = os.path.join(A.OUT, "patterns", tagt); os.makedirs(dd, exist_ok=True)
        for f in os.listdir(dd): os.remove(os.path.join(dd, f))
        sheets, stats = PT.nest(ps)
        for b, items in sheets.items():
            sel = [ps[r] for r, _ in items]; pl = [pos for _, pos in items]
            PT.write_svg(os.path.join(dd, f"sheet{b + 1}.svg"), sel, pl, (304.8, 1498.6), f"G1 armor {tagt} sheet {b + 1}")
            PT.write_dxf(os.path.join(dd, f"sheet{b + 1}.dxf"), sel, pl)
            PT.write_pdf_full(os.path.join(dd, f"sheet{b + 1}_fullscale.pdf"), sel, pl, (304.8, 1498.6), f"G1 armor {tagt} sheet {b + 1}")
            for pg in ("letter", "a4"):
                PT.write_pdf_tiled(os.path.join(dd, f"sheet{b + 1}_tiled_{pg}.pdf"), sel, pl, (304.8, 1498.6), pg, f"G1 armor {tagt} sheet {b + 1}")
        for p in ps:
            PT.write_svg(os.path.join(dd, f"{p.id}.svg"), [p]); PT.write_dxf(os.path.join(dd, f"{p.id}.dxf"), [p])
            W_, H_ = p.w + 30, p.h + 90
            PT.write_pdf_tiled(os.path.join(dd, f"{p.id}_tiled_letter.pdf"), [p], [(15, 75, 0)], (W_, H_), "letter", p.id)
        json.dump(dict(stats=stats, sheets={str(b + 1): [ps[r].id for r, _ in items] for b, items in sheets.items()}, pieces=[p.to_json() for p in ps]), open(os.path.join(dd, "pieces.json"), "w"))
        summary[tagt] = dict(n_pieces=len(ps), **{k: (round(v, 4) if isinstance(v, float) else v) for k, v in stats.items()})
        open(os.path.join(dd, "PRINTING.md"), "w").write("Print at 100% / Actual Size. DO NOT use Fit to Page. Verify the 50 x 50 mm square and the 100 mm ticks before cutting.\nBlack = cut outline, red = holes / relief slits (darts), blue dashed = fold/score lines (crease the foam here, it will not wrap that radius).\n")
    json.dump(summary, open(os.path.join(A.OUT, "patterns", "summary.json"), "w"), indent=1)
    return summary


if __name__ == "__main__":
    pads, cover = run(); write(pads, cover); print(fabrication(pads))
