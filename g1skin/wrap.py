"""Coverage-first panels: one continuous wrap per link region (everything exposed and not nested/keep-out), thickness by
protection priority, flattened on the foam mid-surface with automatic darts where double curvature exceeds what the
material stretches to, fold lines where the shell creases within the foam's bend capability."""
from __future__ import annotations
import os, json, numpy as np, trimesh, igl
from scipy.spatial import cKDTree
from scipy.sparse.csgraph import dijkstra
from scipy.sparse import coo_matrix
from . import assets as A, panels as PN, flatten as FL, clearance as CL, thickness_map as TM

# material behaviour (closed-cell neoprene sheet, conservative)
ALLOW_STRETCH = {1.5875: 0.15, 3.175: 0.10, 6.35: 0.08}     # p98 strain that triggers darts
INSTALL_RMS = {1.5875: 0.25, 3.175: 0.15, 6.35: 0.10}       # RMS edge strain still installable by hand (neoprene elongation ≫ this)
SPLIT_FACTOR = 2.5                                           # if p98 > SPLIT_FACTOR × allowance after darts, split the wrap in two halves
MIN_BEND_R = {t: 2.0 * t for t in ALLOW_STRETCH}             # mm; tighter creases are scored fold lines, not wraps
NESTED_CLEAR = 0.001                                         # m: surfaces closer than this to a neighbour at every pose are mating → bare
PRIORITY = [  # (substring, thickness): first match wins; protection priority per Phase 2 hypothesis, validated by ROM afterwards
    ("knee", 6.35), ("hip_yaw", 6.35), ("torso", 3.175), ("pelvis_contour", 3.175), ("hip_roll", 3.175), ("hip_pitch", 3.175),
    ("elbow", 3.175), ("shoulder_yaw", 3.175), ("shoulder_roll", 1.5875), ("shoulder_pitch", 1.5875), ("wrist", 1.5875), ("", 1.5875)]
MAX_DARTS = 10
OUT = os.path.join(A.OUT, "wrap")


def link_thickness(link):
    return next(t for k, t in PRIORITY if k in link)


SOFT_SKIN_CLEAR = 0.0042    # m: 1/16" skin fits with ≤1 mm compression contact (2×1.59 + 2 tol − 1)


def region(link, fm):
    """Faces to wrap: self-exposed (not inner walls), not keep-out, and clearance over the operating envelope allows at
    least the compressible 1/16" skin. Returns (shell, mask, per-face allowed thickness mm)."""
    m = PN.surface(link); d_op = fm[f"{link}__d_op"]; ko = fm[f"{link}__keepout"]; t_op = fm[f"{link}__t_op"]
    # self-occlusion only (inner walls): ray along the normal hits the same shell within 60 mm
    c = m.triangles_center + m.face_normals * 0.0005
    loc, ridx, _ = m.ray.intersects_location(c, m.face_normals, multiple_hits=False)
    selfocc = np.zeros(len(c), bool)
    if len(ridx): selfocc[ridx] = np.linalg.norm(loc - c[ridx], axis=1) < 0.06
    allowed = np.where(t_op >= 1.5875, t_op, np.where(d_op >= SOFT_SKIN_CLEAR, 1.5875, 0.0))
    # raw-STL probes are finer than the decimated shell near seams: a face inherits the minimum probe allowance within 5 mm
    pr, ta = probe_allowed(link); pt = cKDTree(pr); c0 = m.triangles_center
    for i, nb in enumerate(pt.query_ball_point(c0, 0.005)):
        if nb: allowed[i] = min(allowed[i], float(ta[nb].min()))
    mask = ~selfocc & ~ko & (allowed > 0)
    mask = PN.regularize_mask(m, mask, r_open=0.003, r_close=0.010, min_hole_cm2=30.0, min_area_cm2=6.0) & ~ko
    allowed = np.where(mask & (allowed == 0) & (d_op >= SOFT_SKIN_CLEAR), 1.5875, allowed)   # bridged pinholes → skin only where the skin fits; nested gaps stay 0 = cut-out
    return m, mask, allowed


def edge_graph(V, F):
    e = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); w = np.linalg.norm(V[e[:, 0]] - V[e[:, 1]], axis=1)
    n = len(V); g = coo_matrix((np.r_[w, w], (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(n, n)).tocsr()
    return g


def cut_path(V, F, path):
    """Cut the mesh along a vertex path using libigl cut_mesh (edges marked per face corner: C[f, k] cuts edge (F[f,k], F[f,(k+1)%3]))."""
    F = np.asarray(F, np.int64); pe = {tuple(sorted((path[k], path[k + 1]))) for k in range(len(path) - 1)}
    C = np.zeros(F.shape, bool)
    for k in range(3):
        a, b = F[:, k], F[:, (k + 1) % 3]
        C[:, k] = [tuple(sorted((int(x), int(y)))) in pe for x, y in zip(a, b)]
    if not C.any(): return V, F
    Vn, Fn, _ = igl.cut_mesh(np.ascontiguousarray(V, np.float64), np.ascontiguousarray(F), C)
    return np.asarray(Vn), np.asarray(Fn)


def seam_dir(link):
    """Direction (link frame) on which the opening seam should lie: toward the body midline for limbs, front for trunk."""
    if link.startswith("left_"): return np.array([0, 1.0, 0])
    if link.startswith("right_"): return np.array([0, -1.0, 0])
    return np.array([1.0, 0, 0])


def _wgraph(V, F, d, c):
    e = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); mid = 0.5 * (V[e[:, 0]] + V[e[:, 1]])
    side = np.clip(((mid - c) @ d) / (np.abs((V - c) @ d).max() + 1e-9), -1, 1)
    w = np.linalg.norm(V[e[:, 0]] - V[e[:, 1]], axis=1) * (1 + 3 * (1 - side))
    n = len(V); return coo_matrix((np.r_[w, w], (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(n, n)).tocsr()


def open_seam(V, F, link, min_depth=0.06):
    """Make the wrap developable-ish: cut a seam from the boundary to the point geodesically farthest from any boundary
    (a capped sock/tube opens into a strip). The seam is pulled toward seam_dir (hidden side). Returns V, F, seam paths."""
    seams = []
    diag = np.linalg.norm(V.max(0) - V.min(0)); min_depth = min(min_depth, 0.25 * diag)
    for _ in range(2):
        loops = [np.array(l) for l in FL.boundary_loops(F)]
        g0 = edge_graph(V, F)
        if not loops:                                   # closed surface: open it along the long axis on the hidden side
            axis = int(np.argmax(V.max(0) - V.min(0))); d = seam_dir(link); c = V.mean(0)
            sc = (V - c) @ d; lo = int(np.argmin(V[:, axis] - 0.5 * sc)); hi = int(np.argmax(V[:, axis] + 0.5 * sc))
            dd, pred = dijkstra(_wgraph(V, F, d, c), indices=hi, return_predecessors=True)
            if not np.isfinite(dd[lo]): break
            path = [lo]
            while path[-1] != hi: path.append(int(pred[path[-1]]))
            V2, F2 = cut_path(V, F, path)
            from scipy.sparse.csgraph import connected_components
            if connected_components(edge_graph(V2, F2), directed=False)[0] > 1: break
            V, F = V2, F2; seams.append([int(x) for x in path]); continue
        bl = np.concatenate(loops)
        dist = dijkstra(g0, indices=bl, min_only=True); dist[~np.isfinite(dist)] = -1
        if len(dist) == 0: break
        far = int(np.argmax(dist))
        if dist[far] < min_depth: break
        d = seam_dir(link); c = V.mean(0); g = _wgraph(V, F, d, c)
        dd, pred = dijkstra(g, indices=far, return_predecessors=True)
        cand = bl[np.isfinite(dd[bl])]
        if len(cand) == 0: break
        tgt = int(cand[np.argmin(dd[cand] - 0.02 * ((V[cand] - c) @ d))])
        path = [tgt]
        while path[-1] != far: path.append(pred[path[-1]])
        if len(path) < 3: break
        V2, F2 = cut_path(V, F, path)
        from scipy.sparse.csgraph import connected_components
        if connected_components(edge_graph(V2, F2), directed=False)[0] > 1: break
        V, F = V2, F2; seams.append([int(x) for x in path])
    return V, F, seams or None


def strain_p98(V, F, uv):
    s1, s2 = FL.jacobian_sv(V, F, uv); strain = np.maximum(np.abs(s1 - 1), np.abs(s2 - 1))
    a = 0.5 * np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1)
    o = np.argsort(strain); c = np.cumsum(a[o]) / a.sum()
    return float(strain[o][np.searchsorted(c, 0.98)]), strain


def flatten_with_darts(patch: trimesh.Trimesh, t_mm: float, min_dart_depth=0.015):
    """ARAP flatten; while the area-weighted 98th-percentile strain exceeds the material allowance, cut a dart (slit) from
    the most strained interior region to the nearest boundary and re-flatten."""
    V, F = patch.vertices.copy(), patch.faces.copy(); darts = []; uv = met = None
    for k in range(MAX_DARTS + 1):
        uv, met = FL.flatten(V, F); p98, strain = strain_p98(V, F, uv); met["strain_p98"] = p98
        if p98 <= ALLOW_STRETCH[t_mm] or k == MAX_DARTS: break
        bl = np.unique(np.concatenate(FL.boundary_loops(F))); g = edge_graph(V, F)
        dist_b = dijkstra(g, indices=bl, min_only=True)               # geodesic distance to boundary per vertex
        order = np.argsort(strain)[::-1]; src = None
        for fi in order[:400]:
            v = F[fi][np.argmax(dist_b[F[fi]])]
            if dist_b[v] >= min_dart_depth: src = int(v); break
        if src is None: break
        dist, pred = dijkstra(g, indices=src, return_predecessors=True)
        fin = bl[np.isfinite(dist[bl])]
        if len(fin) == 0: break
        tgt = int(fin[np.argmin(dist[fin])]); path = [tgt]
        while path[-1] != src: path.append(int(pred[path[-1]]))
        V2, F2 = cut_path(V, F, path)
        from scipy.sparse.csgraph import connected_components
        ncomp = connected_components(edge_graph(V2, F2), directed=False)[0]
        if ncomp > 1 or len(FL.boundary_loops(F2)) == 0:
            break                                                   # this dart would sever the piece; keep the previous state
        V, F = V2, F2; darts.append(dict(length_mm=float(dist[tgt] * 1e3), path3=V[path].copy()))
    return trimesh.Trimesh(V, F, process=False), uv, met, darts


def fold_lines(patch, uv, t_mm):
    """Edges where adjacent faces bend more than the foam can wrap (radius < MIN_BEND_R) → score/fold lines in the pattern."""
    fa = patch.face_adjacency; ang = patch.face_adjacency_angles; e = patch.face_adjacency_edges
    L = np.linalg.norm(patch.vertices[e[:, 0]] - patch.vertices[e[:, 1]], axis=1)
    # local bend radius ≈ (mean face size across the edge) / angle
    size = np.sqrt(patch.area_faces[fa].mean(1)); R = size / np.maximum(ang, 1e-6) * 1e3
    sel = (ang > np.radians(45)) & (R < MIN_BEND_R[t_mm]) & (L > 0.002)
    return [(uv[a] * 1e3, uv[b] * 1e3) for a, b in e[sel]]


def halves(p: trimesh.Trimesh, link):
    """Split a wrap into two pieces by the plane through the patch centroid containing the link's long axis and seam_dir."""
    c = p.vertices.mean(0); d = seam_dir(link)
    ext = p.bounds[1] - p.bounds[0]; axis = np.eye(3)[int(np.argmax(ext))]
    n = np.cross(axis, d); n = n / (np.linalg.norm(n) + 1e-12) if np.linalg.norm(n) > 1e-6 else np.cross(axis, [0, 0, 1.0])
    side = (p.triangles_center - c) @ n
    out = []
    for sel in (side >= 0, side < 0):
        idx = np.nonzero(sel)[0]
        if len(idx) < 10: continue
        q = PN.clean_patch(p.submesh([idx], append=True, repair=False))
        if not q.is_empty and q.area * 1e4 >= 6: out.append(q)
    return out


_PROBE_CACHE = {}


def probe_allowed(link):
    """Per raw-STL probe: allowed thickness (mm) over the operating envelope (same rule as region())."""
    if link not in _PROBE_CACHE:
        z = np.load(os.path.join(A.OUT, "clearance", "clearance.npz"))
        d = np.minimum(z[f"corpus__{link}__d"], z[f"canon__{link}__d"]); pr = z[f"probe__{link}"]
        t = CL.quantize(CL.allowed_thickness(d)); t = np.where(t >= 1.5875, t, np.where(d >= SOFT_SKIN_CLEAR, 1.5875, 0.0))
        _PROBE_CACHE[link] = (pr, t)
    return _PROBE_CACHE[link]


def notch_holes(p: trimesh.Trimesh):
    """Open every interior hole to the nearest point of the outer boundary with a slit, so the outline is one clean loop.
    Returns (mesh, list of notch paths as 3-D polylines)."""
    V, F = p.vertices.copy(), p.faces.copy(); paths3 = []
    for _ in range(12):
        loops = [np.array(l) for l in FL.boundary_loops(F)]
        if len(loops) < 2: break
        L = [np.linalg.norm(np.diff(V[np.r_[l, l[0]]], axis=0), axis=1).sum() for l in loops]
        outer = loops[int(np.argmax(L))]; holes = [l for k, l in enumerate(loops) if k != int(np.argmax(L))]
        h = max(holes, key=len); g = edge_graph(V, F)
        dist, pred, _ = dijkstra(g, indices=h, min_only=True, return_predecessors=True)
        fin = outer[np.isfinite(dist[outer])]
        if len(fin) == 0: break
        tgt = int(fin[np.argmin(dist[fin])]); path = [tgt]
        while pred[path[-1]] >= 0: path.append(int(pred[path[-1]]))
        if len(path) < 2: break
        V2, F2 = cut_path(V, F, path)
        from scipy.sparse.csgraph import connected_components
        if connected_components(edge_graph(V2, F2), directed=False)[0] > 1: break
        paths3.append(V[path].copy()); V, F = V2, F2
    return trimesh.Trimesh(V, F, process=False), paths3


def layer_regions(m, mask, allowed, link):
    """Base = whole wrap region at 1/16". Top = one clean region per link where the stack fits:
    +1/8" where the map allows 1/4" (total 4.76 mm), else +1/16" where it allows 1/8" (total 3.175 mm)."""
    fa = m.area_faces
    top6 = PN.regularize_mask(m, mask & (allowed >= 6.35), r_open=0.010, r_close=0.008, min_hole_cm2=60.0, min_area_cm2=40.0) & mask
    top3 = PN.regularize_mask(m, mask & (allowed >= 3.175) & ~top6, r_open=0.010, r_close=0.008, min_hole_cm2=60.0, min_area_cm2=40.0) & mask & ~top6
    return [("base", 1.5875, mask & (allowed > 0)), ("top", 3.175, top6 & (allowed > 0)), ("top", 1.5875, top3 & (allowed > 0))]


def variable_solid(p: trimesh.Trimesh, tv_mm):
    n = p.vertex_normals; inner = p.vertices; outer = p.vertices + n * (tv_mm[:, None] * 1e-3)
    nv = len(p.vertices); V = np.vstack([inner, outer]); Fs = [p.faces[:, ::-1], p.faces + nv]
    for a, b in p.edges[trimesh.grouping.group_rows(p.edges_sorted, require_count=1)]:
        Fs.append(np.array([[a, b, b + nv], [a, b + nv, a + nv]]))
    s = trimesh.Trimesh(V, np.vstack(Fs), process=False); s.fix_normals(); return s


def _flatten_piece(p, m, t, link, ci, depth, seen, out, layer, gap_mm, region_faces=None):
    if len(p.faces) > 12000:
        import fast_simplification as fs
        Vd, Fd = fs.simplify(np.ascontiguousarray(p.vertices, np.float64), np.ascontiguousarray(p.faces, np.int64), target_count=12000, agg=7)
        if len(Fd) > 100: p = PN.clean_patch(trimesh.Trimesh(Vd, Fd, process=True))
    if p.is_empty or len(p.faces) < 20: return
    p, notches3 = notch_holes(p)                                          # no interior cut-outs
    mid = p.copy(); mid.vertices = mid.vertices + mid.vertex_normals * ((gap_mm + t / 2) * 1e-3)   # this layer's mid-surface
    trimesh.smoothing.filter_taubin(mid, lamb=0.5, nu=-0.53, iterations=6)
    V2, F2, seam = open_seam(mid.vertices.copy(), mid.faces.copy(), link)
    mid = trimesh.Trimesh(V2, F2, process=False)
    try:
        cut, uv, met, darts = flatten_with_darts(mid, t)
    except Exception as e:
        print(f"  {link} {layer} region {ci} depth {depth}: flatten failed ({e}); skipped {p.area*1e4:.0f} cm²", flush=True); return
    if met["strain_p98"] > SPLIT_FACTOR * ALLOW_STRETCH[t] and depth < 2 and p.area * 1e4 > 60:
        hs = halves(p, link)
        if len(hs) == 2:
            for h in hs: _flatten_piece(h, m, t, link, ci, depth + 1, seen, out, layer, gap_mm, region_faces)
            return
    sig = (layer, round(p.area * 1e6), len(p.faces))
    if sig in seen: return
    seen.add(sig)
    folds = fold_lines(cut, uv, t)
    # cut lines (darts + notches) in pattern space: map 3-D path points to the nearest cut-mesh vertex → uv
    from scipy.spatial import cKDTree as _KD
    kd = _KD(cut.vertices); cutlines = []
    for pth in [d["path3"] for d in darts] + notches3:
        _, j = kd.query(pth); cutlines.append(uv[j] * 1e3)
    solid = PN.foam_solid(p, t * 1e-3, gap_mm * 1e-3)
    met["installable"] = met["edge_elong_rms"] <= INSTALL_RMS[t]
    out.append(dict(link=link, region=ci, depth=depth, layer=layer, gap_mm=gap_mm, t=t, patch=p, cut=cut, uv=uv, met=met, darts=darts, folds=folds, cutlines=cutlines, seam=seam is not None, solid=solid, region_faces=region_faces,
                    area_cm2=p.area * 1e4, volume_cm3=abs(solid.volume) * 1e6))


def build_one(link, fm, t=None):
    """Layered wraps: base 1/16" over the whole region (2 mm setback, holes notched to the edge), then stacked top layers."""
    m, mask, allowed = region(link, fm)
    out = []; seen = set()
    for layer, t_l, lmask in layer_regions(m, mask, allowed, link):
        gap = 0.0 if layer == "base" else 1.5875
        for ci, faces in enumerate(PN.region_components(m, lmask, 6.0 if layer == "base" else 40.0)):
            p = PN.clean_patch(m.submesh([faces], append=True, repair=False))
            p = PN.erode_patch(p, 0.002, min_loop_len_m=0.12)
            if p.is_empty or p.area * 1e4 < (6 if layer == "base" else 40): continue
            p = PN.smooth_boundary(p, m)
            _flatten_piece(p, m, t_l, link, ci, 0, seen, out, layer, gap, faces)
    return out


if __name__ == "__main__":
    import sys
    fm = np.load(os.path.join(A.OUT, "thickness", "face_maps.npz"))
    for link in sys.argv[1:] or ["left_knee_link"]:
        for r in build_one(link, fm):
            print(link, r["layer"], r["region"], r["depth"], f"t {r['t']} gap {r['gap_mm']} area {r['area_cm2']:.0f} cm² seam {r['seam']} strain p98 {r['met']['strain_p98']*100:.1f}% rms {r['met']['edge_elong_rms']*100:.1f}% darts {len(r['darts'])} folds {len(r['folds'])} loops {len(FL.boundary_loops(r['cut'].faces))} bbox {((r['uv'].max(0)-r['uv'].min(0))*1e3).round(0)}")
