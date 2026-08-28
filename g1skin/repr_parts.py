"""First-task validation: 3 representative panels through the whole pipeline (region → setback → flatten → pattern → refit → MJCF)."""
from __future__ import annotations
import os, json, numpy as np, trimesh, mujoco
from . import assets as A, model as M, panels as PN, flatten as FL, patterns as PT, mjcf_edit as ME, thickness_map as TM

MIN_PIECE_CM2 = 8.0   # slivers below this are not worth cutting; reported as dropped

# ROI boxes in link frame (m); the region is  exposed ∧ allowed_thickness ≥ t ∧ inside ROI, largest connected component.
PARTS = [
    dict(id="TF-01", name="torso_front", link="torso_link", side="C", t=3.175, box=[0.0, -0.12, 0.08, 0.2, 0.12, 0.30], setback=0.005),
    dict(id="LFA-01", name="left_forearm_outer", link="left_elbow_link", side="L", t=3.175, box=[-0.05, -0.2, -0.2, 0.2, 0.2, 0.2], setback=0.005),
    dict(id="LKN-01", name="left_knee_outer", link="left_knee_link", side="L", t=6.35, box=[-0.2, -0.2, -0.4, 0.2, 0.2, 0.05], setback=0.005),
]


def run(out=os.path.join(A.OUT, "repr"), map_key="t_op"):
    os.makedirs(os.path.join(out, "meshes"), exist_ok=True)
    fm = np.load(os.path.join(A.OUT, "thickness", "face_maps.npz"))
    z = np.load(os.path.join(A.OUT, "clearance", "clearance.npz"))
    report, pieces, geoms = [], [], []
    for P in PARTS:
        l, t = P["link"], P["t"]; m = PN.surface(l); c = m.triangles_center; b = np.array(P["box"])
        tmap = fm[f"{l}__{map_key}"]
        mask = (tmap >= t) & (c >= b[:3]).all(1) & (c <= b[3:]).all(1)
        mask = PN.regularize_mask(m, mask)
        comps = PN.region_components(m, mask)
        if not comps:
            report.append(dict(P, status="no region satisfies thickness")); continue
        patch = PN.patch(l, comps[0])
        patch = PN.erode_patch(patch, P["setback"])
        patch = PN.smooth_boundary(patch, m)
        pieces_here = FL.flatten_recursive(patch)
        tiny = [pc for pc, _, _ in pieces_here if pc.area * 1e4 < MIN_PIECE_CM2]
        pieces_here = [x for x in pieces_here if x[0].area * 1e4 >= MIN_PIECE_CM2]
        rec = dict(P, status="ok", region_area_cm2=round(patch.area * 1e4, 1), n_pieces=len(pieces_here),
                   dropped_tiny_pieces=[round(pc.area * 1e4, 1) for pc in tiny], pieces=[])
        for k, (pc, uv, met) in enumerate(pieces_here):
            pid = f"{P['id']}{chr(97 + k) if len(pieces_here) > 1 else ''}"
            X, dev = FL.refit(pc, uv)
            solid = PN.foam_solid(pc, t * 1e-3)
            sf = os.path.join(out, "meshes", f"foam_{P['name']}_{pid}_{str(t).replace('.', 'p')}mm.stl"); solid.export(sf)
            pc.export(os.path.join(out, "meshes", f"patch_{pid}.stl"))
            flat = trimesh.Trimesh(np.hstack([uv, np.zeros((len(uv), 1))]), pc.faces, process=False)
            flat.export(os.path.join(out, "meshes", f"flat_{pid}.stl"))
            piece = PT.Piece(pid, l, P["side"], t, uv * 1e3, pc.faces, dict(part=P["name"]))
            pieces.append(piece)
            geoms.append(dict(name=f"foam_{pid}", link=l, file=sf, rgba=TM.COLORS[t], group=2))
            rec["pieces"].append(dict(id=pid, area3d_cm2=round(met["area3d_mm2"] / 100, 2), area2d_cm2=round(met["area2d_mm2"] / 100, 2),
                                      flat_bbox_mm=[round(piece.w, 1), round(piece.h, 1)],
                                      max_stretch_pct=round(met["max_stretch"] * 100, 2), max_compress_pct=round(met["max_compress"] * 100, 2),
                                      rms_log_stretch=round(met["rms_log_stretch"], 4), max_angular_deg=round(met["max_angular_deg"], 2),
                                      edge_elong_max_pct=round(met["edge_elong_max"] * 100, 2), edge_elong_min_pct=round(met["edge_elong_min"] * 100, 2),
                                      stretch_class=met["stretch_class"],
                                      refit_dev_max_mm=round(float(dev.max()) * 1e3, 2), refit_dev_mean_mm=round(float(dev.mean()) * 1e3, 2),
                                      refit_boundary_len_ratio=round(_boundary_len(flat) / _boundary_len(pc), 4),
                                      foam_volume_cm3=round(solid.volume * 1e6, 2), solid_watertight=bool(solid.is_watertight),
                                      mass_g_at_density={rho: round(solid.volume * rho * 1e3, 1) for rho in (120, 180, 250)}))
        report.append(rec)
    json.dump(report, open(os.path.join(out, "report.json"), "w"), indent=1)
    # patterns
    for t in sorted({p.t for p in pieces}):
        ps = [p for p in pieces if p.t == t]; tag = str(t).replace(".", "p") + "mm"
        d = os.path.join(out, "patterns", tag); os.makedirs(d, exist_ok=True)
        sheets, stats = PT.nest(ps)
        for b, items in sheets.items():
            sel = [ps[r] for r, _ in items]; pl = [pos for _, pos in items]
            PT.write_svg(os.path.join(d, f"sheet{b + 1}.svg"), sel, pl, (304.8, 1498.6), f"G1 neoprene {tag} sheet {b + 1}")
            PT.write_dxf(os.path.join(d, f"sheet{b + 1}.dxf"), sel, pl)
            PT.write_pdf_full(os.path.join(d, f"sheet{b + 1}_fullscale.pdf"), sel, pl, (304.8, 1498.6), f"G1 neoprene {tag} sheet {b + 1}")
            for pg in ("letter", "a4"):
                PT.write_pdf_tiled(os.path.join(d, f"sheet{b + 1}_tiled_{pg}.pdf"), sel, pl, (304.8, 1498.6), pg, f"G1 neoprene {tag} sheet {b + 1}")
        for p in ps:  # per-piece files too
            PT.write_svg(os.path.join(d, f"{p.id}.svg"), [p]); PT.write_dxf(os.path.join(d, f"{p.id}.dxf"), [p])
            W, H = p.w + 30, p.h + 90
            PT.write_pdf_tiled(os.path.join(d, f"{p.id}_tiled_letter.pdf"), [p], [(15, 75, 0)], (W, H), "letter", p.id)
        json.dump(dict(stats=stats, pieces=[p.to_json() for p in ps]), open(os.path.join(d, "pieces.json"), "w"))
    # installed foam in MJCF + renders
    stock = ME.stock_mjcf(os.path.join(out, "g1_stock.xml"))
    xml = ME.inject(stock, os.path.join(out, "g1_repr_foam.xml"), geoms, os.path.join(out, "meshes"))
    mm = mujoco.MjModel.from_xml_path(xml); fk = M.FK(mm); fk.set(body29=z["stance"])
    for v in ("front34", "left", "front"):
        M.render(mm, fk.d, os.path.join(out, f"repr_{v}.png"), v, geomgroups=(1, 2))
    M.render(mm, fk.d, os.path.join(out, "repr_knee_closeup.png"), (110, -15), lookat=(0, 0.1, -0.45), dist=0.8, geomgroups=(1, 2))
    M.render(mm, fk.d, os.path.join(out, "repr_arm_closeup.png"), (120, -20), lookat=(0.1, 0.2, 0.0), dist=0.8, geomgroups=(1, 2))
    from PIL import Image
    ims = [Image.open(os.path.join(out, f"{v}.png")) for v in ("repr_front34", "repr_knee_closeup", "repr_arm_closeup")]
    ims = [ims[0].crop((300, 100, 980, 1200)).resize((340, 550))] + [i.resize((550, 550)) for i in ims[1:]]
    im = Image.new("RGB", (sum(i.width for i in ims), 550)); x = 0
    for i in ims:
        im.paste(i, (x, 0)); x += i.width
    im.save(os.path.join(out, "repr_3up.png"))
    return report


def _boundary_len(m):
    e = m.edges_sorted[trimesh.grouping.group_rows(m.edges_sorted, require_count=1)]
    return float(np.linalg.norm(m.vertices[e[:, 0]] - m.vertices[e[:, 1]], axis=1).sum())


if __name__ == "__main__":
    r = run()
    print(json.dumps(r, indent=1))
