"""Phase 2/4: exposure (ambient occlusion of the assembled robot), per-face thickness map, region extraction, foam solids."""
from __future__ import annotations
import os, json, numpy as np, trimesh, igl
from scipy.spatial import cKDTree
from . import assets as A, model as M, clearance as CL, shell as SH

surface = SH.link_shell   # all panel work happens on the clean outer-envelope shell

AO_BURIED = 0.55     # AO above this = not an exposed exterior surface


def assembled(fk: M.FK, links=None):
    """All link meshes in world frame at the FK's current pose, concatenated."""
    parts = []
    for l in links or CL.links_with_mesh():
        m = A.link_mesh(l).copy(); m.apply_transform(fk.pose(l)); parts.append(m)
    return trimesh.util.concatenate(parts)


def exposure(link, fk: M.FK, clouds: CL.Clouds, self_ray_m=0.06, cone_r_m=0.020, cone_cos=0.5):
    """Per-face exposure at the FK's pose. A face is buried if (a) a ray along its normal hits its own link within
    self_ray_m (inner walls, pockets) or (b) another link has surface points inside a cone along the normal
    (radius cone_r_m, half-angle acos(cone_cos)) — a mating/nested surface. Returns bool array (True = exposed)."""
    m = surface(link); T = fk.pose(link)
    c = m.triangles_center + m.face_normals * 0.0005
    hit = m.ray.intersects_first(c, m.face_normals)
    loc, ridx, _ = m.ray.intersects_location(c, m.face_normals, multiple_hits=False)
    selfocc = np.zeros(len(c), bool)
    if len(ridx):
        selfocc[ridx] = np.linalg.norm(loc - c[ridx], axis=1) < self_ray_m
    cw = c @ T[:3, :3].T + T[:3, 3]; nw = m.face_normals @ T[:3, :3].T
    nearocc = np.zeros(len(c), bool)
    for l in clouds.links:
        if l == link or any(h in l for h in CL.HAND):
            continue
        Tl = fk.pose(l); P = clouds.target[l] @ Tl[:3, :3].T + Tl[:3, 3]
        tree = cKDTree(P)
        for i, nb in enumerate(tree.query_ball_point(cw, cone_r_m)):
            if nb and not nearocc[i]:
                v = P[nb] - cw[i]; v /= np.linalg.norm(v, axis=1, keepdims=True)
                nearocc[i] = (v @ nw[i] > cone_cos).any()
    return ~(selfocc | nearocc)


def face_values_from_probes(link, probes, values, radius=0.008):
    """Per-face value = min of probe values within `radius` of the face centroid (nearest probe if none):
    the local minimum clearance at the shell rolling-ball scale (8 mm), so seams bridged by the shell inherit the recessed clearance."""
    m = surface(link); c = m.triangles_center
    tree = cKDTree(probes)
    _, j = tree.query(c)
    out = values[j].copy()
    for i, nb in enumerate(tree.query_ball_point(c, radius)):
        if nb:
            out[i] = min(out[i], values[nb].min())
    return out


def load_face_maps(link, cldir=os.path.join(A.OUT, "clearance"), sets=("corpus", "sweep", "grid", "canon")):
    z = np.load(os.path.join(cldir, "clearance.npz"))
    pr = z[f"probe__{link}"]
    return {s: face_values_from_probes(link, pr, z[f"{s}__{link}__d"]) for s in sets}


def smooth_face_field(m: trimesh.Trimesh, f, iters=3, reduce=np.min):
    """Erode/expand a per-face scalar over face adjacency (min-filter = conservative)."""
    adj = m.face_adjacency
    for _ in range(iters):
        g = f.copy()
        np.minimum.at(g, adj[:, 0], f[adj[:, 1]]) if reduce is np.min else np.maximum.at(g, adj[:, 0], f[adj[:, 1]])
        np.minimum.at(g, adj[:, 1], f[adj[:, 0]]) if reduce is np.min else np.maximum.at(g, adj[:, 1], f[adj[:, 0]])
        f = g
    return f


def _ball_op(c, tree, mask, r, op):
    """Metric dilation (op=any) / erosion (op=all) of a face mask over centroid balls of radius r."""
    out = mask.copy()
    nb = tree.query_ball_point(c, r)
    for i, n in enumerate(nb):
        out[i] = op(mask[n]) if n else mask[i]
    return out


def regularize_mask(m: trimesh.Trimesh, mask, r_open=0.004, r_close=0.006, min_hole_cm2=12.0, min_area_cm2=6.0):
    """Metric morphology on a face mask: close (bridge < 2*r_close gaps), open (drop < 2*r_open slivers),
    fill enclosed holes smaller than min_hole_cm2, drop components smaller than min_area_cm2."""
    c = m.triangles_center; tree = cKDTree(c); fa = m.area_faces
    x = _ball_op(c, tree, mask, r_close, np.any); x = _ball_op(c, tree, x, r_close, np.all)
    x = _ball_op(c, tree, x, r_open, np.all); x = _ball_op(c, tree, x, r_open, np.any)
    x &= mask | _ball_op(c, tree, mask, r_close, np.any)     # never grow past one closing radius of the original
    # fill small enclosed holes: complement components not touching the mesh boundary / big free regions
    comp = np.nonzero(~x)[0]
    if len(comp):
        sub = m.submesh([comp], append=True, repair=False)
        for cc in trimesh.graph.connected_components(sub.face_adjacency, nodes=np.arange(len(sub.faces)), min_len=1):
            faces = comp[cc]
            if fa[faces].sum() * 1e4 < min_hole_cm2:
                x[faces] = True
    keep = np.zeros_like(x)
    for faces in region_components(m, x, min_area_cm2):
        keep[faces] = True
    return keep


def region_components(m: trimesh.Trimesh, mask, min_area_cm2=4.0):
    """Connected face components of a mask, largest first, tiny fragments dropped."""
    idx = np.nonzero(mask)[0]
    if len(idx) == 0:
        return []
    sub = m.submesh([idx], append=True, repair=False)
    comps = trimesh.graph.connected_components(sub.face_adjacency, nodes=np.arange(len(sub.faces)), min_len=1)
    out = []
    for c in comps:
        faces = idx[c]
        if m.area_faces[faces].sum() * 1e4 >= min_area_cm2:
            out.append(faces)
    return sorted(out, key=lambda f: -m.area_faces[f].sum())


def patch(link, faces) -> trimesh.Trimesh:
    m = surface(link)
    p = m.submesh([faces], append=True, repair=False)
    return clean_patch(p)


def clean_patch(p: trimesh.Trimesh) -> trimesh.Trimesh:
    """Manifold disk-like patch: drop degenerate faces, split bow-tie (non-manifold) vertices by dropping their faces, keep largest component."""
    p = p.copy(); p.merge_vertices(); p.remove_unreferenced_vertices()
    p.update_faces(p.nondegenerate_faces(height=1e-7))
    for _ in range(3):
        e = p.edges_sorted
        ue, cnt = np.unique(e, axis=0, return_counts=True)
        over = ue[cnt > 2]
        if len(over) == 0:
            break
        badv = np.unique(over)
        keep = ~np.isin(p.faces, badv).any(1)
        p.update_faces(keep); p.remove_unreferenced_vertices()
    comps = trimesh.graph.connected_components(p.face_adjacency, nodes=np.arange(len(p.faces)), min_len=1)
    if len(comps) > 1:
        big = max(comps, key=lambda cc: p.area_faces[cc].sum())
        p.update_faces(big); p.remove_unreferenced_vertices()
    return p


def erode_patch(p: trimesh.Trimesh, setback_m: float, min_loop_len_m: float = 0.08, max_edge_m: float = 0.003) -> trimesh.Trimesh:
    """Edge setback: subdivide so faces are ≤ max_edge, then drop faces whose centroid lies within `setback` of an
    outer boundary loop (loops shorter than min_loop_len — pinholes/notches — are not eroded around)."""
    from .flatten import boundary_loops
    if setback_m <= 0 or p.is_empty:
        return p
    V, F = trimesh.remesh.subdivide_to_size(p.vertices, p.faces, max_edge=max_edge_m, max_iter=4)
    q = trimesh.Trimesh(V, F, process=True)
    loops = boundary_loops(q.faces)
    bp = []
    for l in loops:
        L = np.linalg.norm(np.diff(q.vertices[l + [l[0]]], axis=0), axis=1).sum()
        if L >= min_loop_len_m:
            bp.append(q.vertices[l])
    if not bp:
        return q
    d, _ = cKDTree(np.vstack(bp)).query(q.triangles_center)
    keep = d > setback_m
    if keep.sum() < 3:
        return trimesh.Trimesh()
    return clean_patch(q.submesh([np.nonzero(keep)[0]], append=True, repair=False))


def smooth_boundary(p: trimesh.Trimesh, surface_mesh: trimesh.Trimesh, iters=12, lam=0.5) -> trimesh.Trimesh:
    """Tangential Laplacian smoothing of the patch outline (boundary loops), re-projected onto the shell surface.
    Removes mesh-edge jaggies from the cut line so 3D solid and 2D pattern share one smooth outline."""
    from .flatten import boundary_loops
    p = p.copy(); V = p.vertices.copy()
    loops = [np.array(l) for l in boundary_loops(p.faces) if len(l) >= 6]
    for _ in range(iters):
        for l in loops:
            prev, nxt = np.roll(l, 1), np.roll(l, -1)
            V[l] = (1 - lam) * V[l] + lam * 0.5 * (V[prev] + V[nxt])
        allb = np.concatenate(loops) if loops else np.array([], int)
        if len(allb):
            closest, _, _ = trimesh.proximity.closest_point(surface_mesh, V[allb])
            V[allb] = closest
    p.vertices = V
    p.update_faces(p.nondegenerate_faces(height=1e-7)); p.remove_unreferenced_vertices()
    return p


def foam_solid(p: trimesh.Trimesh, t_m: float, gap_m: float = 0.0) -> trimesh.Trimesh:
    """Thin solid between offsets gap and gap+t along smoothed vertex normals (installed-form foam)."""
    n = p.vertex_normals
    inner = p.vertices + n * gap_m
    outer = p.vertices + n * (gap_m + t_m)
    nv = len(p.vertices)
    V = np.vstack([inner, outer])
    F = [p.faces[:, ::-1], p.faces + nv]
    for e in p.edges[trimesh.grouping.group_rows(p.edges_sorted, require_count=1)]:
        a, b = e
        F.append(np.array([[a, b, b + nv], [a, b + nv, a + nv]]))
    s = trimesh.Trimesh(V, np.vstack(F), process=False)
    s.fix_normals()
    return s
