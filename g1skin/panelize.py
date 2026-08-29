"""Phase 4–9 for the whole robot: per link × thickness class regions from the operating-envelope map → setback → seam-aware
segmentation → installed foam solids + flat pieces → nested fabrication package. Output: results/panels/."""
from __future__ import annotations
import os, json, numpy as np, trimesh
from . import assets as A, panels as PN, flatten as FL, patterns as PT, clearance as CL

OUT = os.path.join(A.OUT, "panels")
CLASSES = [6.35, 3.175, 1.5875]
MIN_REGION_CM2 = 8.0
MIN_PIECE_CM2 = 8.0
SKIN_SETBACK = 0.002     # m: the 1/16" contact skin stops 2 mm short of seams; thicker classes use SETBACK
DEFAULT_SETBACK = {"": 0.005}          # m; per-link overrides by name prefix below
SETBACK = {"knee": 0.006, "hip_yaw": 0.006, "elbow": 0.005, "shoulder": 0.005, "torso": 0.004, "pelvis": 0.005, "hip_roll": 0.005, "hip_pitch": 0.005, "wrist": 0.004}
SHORT = {"pelvis_contour_link": "pelvis", "torso_link": "torso"}


def short(link):
    if link in SHORT: return SHORT[link]
    s = link.replace("_link", ""); side = "L" if s.startswith("left_") else ("R" if s.startswith("right_") else "C")
    return s.replace("left_", "").replace("right_", ""), side


def setback_for(link, extra=None):
    sb = 0.005
    for k, v in SETBACK.items():
        if k in link: sb = v
    return sb + (extra or 0.0)


def merge_slivers(pieces, min_cm2):
    """pieces: list of (patch, uv, met). Drop pieces below min area (their faces are lost → counted as uncovered)."""
    return [p for p in pieces if p[0].area * 1e4 >= min_cm2], sum(p[0].area * 1e4 for p in pieces if p[0].area * 1e4 < min_cm2)


def panelize_link(link, tmap, extra_setback=None, exclude_faces=None, allowed=None):
    """Macro panels (12 mm closing of everything paddable). Inside each, thick sub-regions (≥ 30 cm² after 8 mm closing /
    6 mm opening) become 1/4" then 1/8" panels; the remainder takes the thickest class allowed on 85 % of it, with faces
    allowing less notched out (3 mm dilated). Returns pad dicts and the used-face mask."""
    m = PN.surface(link); pads = []; used = np.zeros(len(m.faces), bool); fa = m.area_faces
    if exclude_faces is not None:
        used |= exclude_faces
    name, side = short(link) if isinstance(short(link), tuple) else (short(link), "C")
    from scipy.spatial import cKDTree
    tree = cKDTree(m.triangles_center); counter = [0]
    ok = np.ones(len(m.faces), bool) if allowed is None else allowed      # exposed ∧ ¬keep-out: panels may bridge map pinholes but never these

    def emit(faces, t, tagc):
        hotmask = np.zeros(len(m.faces), bool); hotmask[faces[tmap[faces] < t]] = True
        hot = np.concatenate([c for c in PN.region_components(m, hotmask, 10.0)] or [np.array([], int)])  # pinholes < 10 cm² are bridged
        keep = np.ones(len(faces), bool)
        if len(hot):
            near = set(); [near.update(n) for n in tree.query_ball_point(m.triangles_center[hot], 0.003)]
            keep = ~np.isin(faces, list(near))
        faces_k = faces[keep]
        if fa[faces_k].sum() * 1e4 < MIN_REGION_CM2: return
        patch = PN.clean_patch(m.submesh([faces_k], append=True, repair=False))
        patch = PN.erode_patch(patch, SKIN_SETBACK + (extra_setback or 0.0) if t < 2 else setback_for(link, extra_setback), min_loop_len_m=0.12)
        if patch.is_empty or patch.area * 1e4 < MIN_REGION_CM2: return
        patch = PN.smooth_boundary(patch, m)
        pieces, lost = merge_slivers(FL.flatten_recursive(patch, min_area_cm2=MIN_PIECE_CM2), MIN_PIECE_CM2)
        counter[0] += 1
        for k, (pc, uv, met) in enumerate(pieces):
            pid = f"{name.upper()[:6]}-{side}-{str(t).replace('.', 'p')}-{counter[0]:02d}{chr(97 + k) if len(pieces) > 1 else ''}"
            solid = PN.foam_solid(pc, t * 1e-3)
            pads.append(dict(id=pid, link=link, side=side, t=t, region=counter[0], patch=pc, uv=uv, met=met, solid=solid, area_cm2=pc.area * 1e4, volume_cm3=abs(solid.volume) * 1e6))

    macro = PN.regularize_mask(m, (tmap >= 1.5875) & ~used & ok, r_open=0.004, r_close=0.012, min_hole_cm2=40.0, min_area_cm2=MIN_REGION_CM2) & ok & ~used
    for ci, faces in enumerate(PN.region_components(m, macro, MIN_REGION_CM2)):
        rest = np.zeros(len(m.faces), bool); rest[faces] = True
        for t_hi in (6.35, 3.175):
            hi = PN.regularize_mask(m, (tmap >= t_hi) & rest, r_open=0.006, r_close=0.008, min_hole_cm2=25.0, min_area_cm2=30.0) & rest & ok
            for sub in PN.region_components(m, hi, 30.0):
                A_tot = fa[sub].sum()
                if fa[sub][tmap[sub] >= t_hi].sum() / A_tot >= 0.85:
                    emit(sub, t_hi, ci); rest[sub] = False
        for sub in PN.region_components(m, rest, MIN_REGION_CM2):
            A_tot = fa[sub].sum()
            t = next((c for c in CLASSES if fa[sub][tmap[sub] >= c].sum() / A_tot >= 0.85), 1.5875)
            emit(sub, t, ci)
        used[faces] = True
    return pads, used


def run(map_key="t_op", extra_setback=None, tag="", links=None):
    os.makedirs(os.path.join(OUT, "meshes"), exist_ok=True)
    fm = np.load(os.path.join(A.OUT, "thickness", "face_maps.npz"))
    all_pads = []; cover = {}
    cand = [l for l in CL.candidates() if f"{l}__{map_key}" in fm.files and (links is None or l in links)]
    for l in cand:
        tmap = fm[f"{l}__{map_key}"]
        es = extra_setback.get(l) if isinstance(extra_setback, dict) else extra_setback
        m = PN.surface(l); fa = m.area_faces; exp = fm[f"{l}__exposed"]; ko = fm[f"{l}__keepout"]
        ok = PN.regularize_mask(m, exp & ~ko, r_open=0.003, r_close=0.008, min_hole_cm2=40.0, min_area_cm2=MIN_REGION_CM2) & ~ko
        pads, used = panelize_link(l, tmap, es, allowed=ok)
        cover[l] = dict(exposed_cm2=float(fa[exp & ~ko].sum() * 1e4), keepout_cm2=float(fa[exp & ko].sum() * 1e4), map_paddable_cm2=float(fa[tmap >= 1.5875].sum() * 1e4), padded_cm2=float(sum(p["area_cm2"] for p in pads)),
                        by_t={str(t): float(sum(p["area_cm2"] for p in pads if p["t"] == t)) for t in CLASSES}, n_pads=len(pads))
        all_pads += pads
        print(f"{l:26s} pads {len(pads):3d} padded {cover[l]['padded_cm2']:7.1f} / exposed {cover[l]['exposed_cm2']:7.1f} cm²", flush=True)
    return all_pads, cover


def write(all_pads, cover, tag=""):
    d = os.path.join(OUT, "meshes"); os.makedirs(d, exist_ok=True)
    recs = []
    for p in all_pads:
        fn = f"foam_{p['id']}.stl"; p["solid"].export(os.path.join(d, fn)); p["patch"].export(os.path.join(d, f"patch_{p['id']}.stl"))
        recs.append(dict(id=p["id"], link=p["link"], side=p["side"], thickness_mm=p["t"], area_cm2=round(p["area_cm2"], 2), volume_cm3=round(p["volume_cm3"], 2),
                         stl=fn, flat_bbox_mm=[round(float(x), 1) for x in (p["uv"].max(0) - p["uv"].min(0)) * 1e3],
                         max_stretch_pct=round(p["met"]["max_stretch"] * 100, 2), max_compress_pct=round(p["met"]["max_compress"] * 100, 2),
                         max_angular_deg=round(p["met"]["max_angular_deg"], 2), stretch_class=p["met"]["stretch_class"]))
    json.dump(dict(pads=recs, coverage=cover), open(os.path.join(OUT, f"pads{tag}.json"), "w"), indent=1)
    return recs


def fabrication(all_pads):
    """Per-thickness nested sheets + per-piece templates + part map."""
    pieces = {t: [] for t in CLASSES}
    for p in all_pads:
        pieces[p["t"]].append(PT.Piece(p["id"], p["link"], p["side"], p["t"], p["uv"] * 1e3, p["patch"].faces, dict(area_cm2=round(p["area_cm2"], 1))))
    summary = {}
    for t, ps in pieces.items():
        if not ps: continue
        tagt = str(t).replace(".", "p") + "mm"; dd = os.path.join(A.OUT, "patterns", tagt); os.makedirs(dd, exist_ok=True)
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
        json.dump(dict(stats=stats, sheets={str(b + 1): [ps[r].id for r, _ in items] for b, items in sheets.items()}, pieces=[p.to_json() for p in ps]),
                  open(os.path.join(dd, "pieces.json"), "w"))
        summary[tagt] = dict(n_pieces=len(ps), **{k: (round(v, 4) if isinstance(v, float) else v) for k, v in stats.items()})
        with open(os.path.join(dd, "PRINTING.md"), "w") as f:
            f.write("Print at 100% / Actual Size. DO NOT use 'Fit to Page' or 'Scale to Fit'. Verify the 50 x 50 mm square and the 100 mm margin ticks before cutting.\n"
                    "Pages overlap 12 mm on the right/bottom bands; trim to the inner cross, align crosses, tape. Trace onto foam, cut, label with the part ID.\n")
    json.dump(summary, open(os.path.join(A.OUT, "patterns", "summary.json"), "w"), indent=1)
    return summary


if __name__ == "__main__":
    pads, cover = run()
    write(pads, cover); print(fabrication(pads))
