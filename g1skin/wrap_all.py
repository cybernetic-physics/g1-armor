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
        nb = 0; nt = 0
        for r in regs:
            if r["layer"] == "base": nb += 1; k = nb
            else: nt += 1; k = nt
            pid = f"{stem.upper().replace('_', '')}-{side}-{r['layer'].upper()}{k:02d}-{str(r['t']).replace('.', 'p')}"
            r["id"] = pid; r["side"] = side; pads.append(r)
        _, mask, _ = W.region(l, fm)
        cover[l] = dict(exposed_cm2=float(fa[~ko].sum() * 1e4), keepout_cm2=float(fa[ko].sum() * 1e4), wrap_region_cm2=float(fa[mask].sum() * 1e4),
                        padded_cm2=0.0, by_t={"6.35": float(sum(r["area_cm2"] for r in regs if r["layer"] == "top" and r["t"] == 3.175)), "3.175": float(sum(r["area_cm2"] for r in regs if r["layer"] == "top" and r["t"] == 1.5875)), "1.5875": float(sum(r["area_cm2"] for r in regs if r["layer"] == "base"))}, n_pads=len(regs))
        cover[l]["padded_cm2"] = float(sum(r["area_cm2"] for r in regs if r["layer"] == "base")); cover[l]["top_cm2"] = float(sum(r["area_cm2"] for r in regs if r["layer"] == "top"))
        print(f"{l:26s} pieces {len(regs):2d} base {cover[l]['padded_cm2']:6.0f} top {cover[l]['top_cm2']:6.0f} / region {cover[l]['wrap_region_cm2']:6.0f} cm²  " + " ".join(f"[{r['layer'][0]}{r['t']:.2g} {r['area_cm2']:.0f}cm² rms {r['met']['edge_elong_rms']*100:.1f}% d{len(r['darts'])}]" for r in regs), flush=True)
    return pads, cover


def write(pads, cover):
    d = os.path.join(OUT, "meshes"); recs = []
    for p in pads:
        fn = f"foam_{p['id']}.stl"; p["solid"].export(os.path.join(d, fn)); p["patch"].export(os.path.join(d, f"patch_{p['id']}.stl"))
        p["cut"].export(os.path.join(d, f"cut_{p['id']}.stl")); np.savez_compressed(os.path.join(d, f"cut_{p['id']}_uv.npz"), V=p["cut"].vertices, F=p["cut"].faces, uv=p["uv"])
        # shell faces this piece covers (exact membership for ROM tagging): centroid within 3 mm of the patch and inside the layer mask
        from scipy.spatial import cKDTree
        m = PN.surface(p["link"]); pts, _ = __import__("trimesh").sample.sample_surface_even(p["patch"], max(500, int(p["patch"].area * 1e4 * 15)))
        dd, _ = cKDTree(np.vstack([pts, p["patch"].vertices])).query(m.triangles_center)
        cov = dd < 0.003
        if p.get("region_faces") is not None:
            keep = np.zeros(len(m.faces), bool); keep[p["region_faces"]] = True; cov &= keep
        np.save(os.path.join(d, f"patch_{p['id']}_faces.npy"), np.nonzero(cov)[0])
        if p["layer"] == "base":   # stacked thickness at each base vertex = base + any top layer above it (for ROM / mass)
            tv = np.full(len(p["patch"].vertices), p["t"])
            for q in pads:
                if q["link"] == p["link"] and q["layer"] == "top":
                    from scipy.spatial import cKDTree
                    dd, _ = cKDTree(q["patch"].vertices).query(p["patch"].vertices); tv[dd < 0.004] = p["t"] + q["t"]
            np.savez_compressed(os.path.join(d, f"patch_{p['id']}_tv.npz"), V=p["patch"].vertices, t=tv)
        recs.append(dict(id=p["id"], link=p["link"], side=p["side"], thickness_mm=p["t"], area_cm2=round(p["area_cm2"], 2), volume_cm3=round(p["volume_cm3"], 2), stl=fn,
                         flat_bbox_mm=[round(float(x), 1) for x in (p["uv"].max(0) - p["uv"].min(0)) * 1e3], seam=p["seam"], darts=len(p["darts"]), folds=len(p["folds"]), layer=p["layer"], gap_mm=p["gap_mm"],
                         strain_p98_pct=round(p["met"]["strain_p98"] * 100, 1), rms_strain_pct=round(p["met"]["edge_elong_rms"] * 100, 1), installable=bool(p["met"]["installable"]),
                         max_stretch_pct=round(p["met"]["max_stretch"] * 100, 2), max_compress_pct=round(p["met"]["max_compress"] * 100, 2), max_angular_deg=round(p["met"]["max_angular_deg"], 2), stretch_class=p["met"]["stretch_class"]))
    json.dump(dict(pads=recs, coverage=cover, policy="coverage-first wraps: every exposed non-keep-out, non-nested face; thickness by protection priority; validated by rom.py"), open(os.path.join(OUT, "pads.json"), "w"), indent=1)
    return recs


PRINTING = """Print at 100% / Actual Size. DO NOT use Fit to Page. Verify the 50 x 50 mm square and the 100 mm ticks before cutting.
Black = cut outline; red = relief slits (darts / notches), cut from the edge inward; blue dashed = fold/score lines (crease the foam there, it will not wrap that radius).
Layers: BASE pieces (1/16") go on first; TOP pieces stack on the base over the same area (contact adhesive or hook-and-loop) to build thickness - no sanding.
"""


def fabrication(pads):
    pieces = {}
    for p in pads:
        uv = p["uv"] * 1e3
        piece = PT.Piece(p["id"], p["link"], p["side"], p["t"], uv, p["cut"].faces, dict(area_cm2=round(p["area_cm2"], 1), layer=p["layer"], gap_mm=p["gap_mm"]), folds=[(tuple(a), tuple(b)) for a, b in p["folds"]], darts=[[tuple(q) for q in c] for c in p["cutlines"]])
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
        open(os.path.join(dd, "PRINTING.md"), "w").write(PRINTING)
    json.dump(summary, open(os.path.join(A.OUT, "patterns", "summary.json"), "w"), indent=1)
    return summary


if __name__ == "__main__":
    pads, cover = run(); write(pads, cover); print(fabrication(pads))
