"""Phase 5/6: flatten curved patches (LSCM init → ARAP), distortion metrics, recursive splitting, 3D refit check."""
from __future__ import annotations
import numpy as np, igl, trimesh
from scipy.spatial import cKDTree

STRETCH_CLASSES = [(0.01, "zero"), (0.04, "minor"), (0.10, "moderate"), (np.inf, "excessive")]
MAX_STRETCH = 0.06      # max local |σ−1| allowed before a panel is split (conservative for closed-cell neoprene)


def boundary_loops(F):
    """All boundary loops (lists of vertex ids), longest first."""
    m = trimesh.Trimesh(np.zeros((F.max() + 1, 3)), F, process=False)
    e = m.edges_sorted[trimesh.grouping.group_rows(m.edges_sorted, require_count=1)]
    nxt = {}
    for a, b in e:
        nxt.setdefault(a, []).append(b); nxt.setdefault(b, []).append(a)
    seen, loops = set(), []
    for s in nxt:
        if s in seen:
            continue
        loop, cur, prev = [s], s, None
        seen.add(s)
        while True:
            cand = [v for v in nxt[cur] if v != prev and v not in seen]
            if not cand:
                break
            prev, cur = cur, cand[0]; loop.append(cur); seen.add(cur)
        loops.append(loop)
    return sorted(loops, key=len, reverse=True)


def tutte(V, F):
    """Harmonic (Tutte) disk embedding with the longest boundary loop on a circle — always valid for a disk."""
    F = np.ascontiguousarray(F, np.int64); V = np.ascontiguousarray(V, np.float64); bl = igl.boundary_loop(F)
    bc = igl.map_vertices_to_circle(V, np.ascontiguousarray(bl, np.int32)) * np.sqrt(0.5 * np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1).sum() / np.pi)
    return np.asarray(igl.harmonic(V, F, bl.astype(np.int64), bc, 1))


def lscm(V, F):
    bl = igl.boundary_loop(F.astype(np.int64))
    P = V[bl]
    d = np.linalg.norm(P[:, None] - P[None], axis=-1)
    i, j = np.unravel_index(np.argmax(d), d.shape)
    b = np.array([bl[i], bl[j]], dtype=np.int64)
    bc = np.array([[0.0, 0.0], [d[i, j], 0.0]])
    uv, _ = igl.lscm(V, F.astype(np.int64), b, bc)
    return np.asarray(uv)


def arap_refine(V, F, uv0, iters=30):
    F = F.astype(np.int64)
    b = np.array([int(np.argmin(np.linalg.norm(uv0 - uv0.mean(0), axis=1)))], dtype=np.int32)
    data = igl.ARAPData()
    igl.arap_precomputation(V, F, 2, b, data)
    uv = uv0
    for _ in range(iters):
        uv = igl.arap_solve(uv0[b], data, uv)
    return np.asarray(uv)


def jacobian_sv(V, F, uv):
    """Per-face singular values (σ1 ≥ σ2) of the 3D→2D map."""
    p0, p1, p2 = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    e1, e2 = p1 - p0, p2 - p0
    x = e1 / np.linalg.norm(e1, axis=1, keepdims=True)
    n = np.cross(e1, e2); n /= np.linalg.norm(n, axis=1, keepdims=True)
    y = np.cross(n, x)
    A = np.stack([np.stack([(e1 * x).sum(1), (e2 * x).sum(1)], 1), np.stack([(e1 * y).sum(1), (e2 * y).sum(1)], 1)], 1)
    q0, q1, q2 = uv[F[:, 0]], uv[F[:, 1]], uv[F[:, 2]]
    B = np.stack([q1 - q0, q2 - q0], 2)
    J = B @ np.linalg.inv(A)
    s = np.linalg.svd(J, compute_uv=False)
    return s[:, 0], s[:, 1]


def metrics(V, F, uv):
    s1, s2 = jacobian_sv(V, F, uv)
    a3 = 0.5 * np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1)
    d1, d2 = uv[F[:, 1]] - uv[F[:, 0]], uv[F[:, 2]] - uv[F[:, 0]]
    a2 = 0.5 * np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0])
    w = a3 / a3.sum()
    stretch = np.maximum(np.abs(s1 - 1), np.abs(s2 - 1))
    ang = np.degrees(np.arctan2(s1 - s2, s1 + s2) * 2)  # max angular distortion per face
    e3 = np.linalg.norm(V[F[:, [1, 2, 0]]] - V[F], axis=2).ravel()
    e2 = np.linalg.norm(uv[F[:, [1, 2, 0]]] - uv[F], axis=2).ravel()
    er = e2 / e3 - 1
    mx = float(stretch.max())
    cls = next(name for lim, name in STRETCH_CLASSES if mx <= lim)
    return dict(area3d_mm2=float(a3.sum() * 1e6), area2d_mm2=float(a2.sum() * 1e6),
                area_ratio=float(a2.sum() / a3.sum()),
                max_stretch=float((s1 - 1).max()), max_compress=float((1 - s2).max()),
                max_local_stretch=mx, rms_log_stretch=float(np.sqrt((w * (np.log(s1) ** 2 + np.log(s2) ** 2) / 2).sum())),
                max_angular_deg=float(ang.max()), p95_angular_deg=float(np.percentile(ang, 95)),
                edge_elong_max=float(er.max()), edge_elong_min=float(er.min()), edge_elong_rms=float(np.sqrt((er ** 2).mean())),
                stretch_class=cls, conformable=mx <= 0.10)


def flatten(V, F):
    try:
        uv = lscm(V, F)
        if not np.isfinite(uv).all():
            raise RuntimeError("lscm nan")
    except RuntimeError:
        uv = tutte(V, F)
    uv = arap_refine(V, F, uv)
    # ARAP is scale-free; rescale so total area matches (removes any global drift, leaves local distortion)
    m = metrics(V, F, uv)
    uv = uv / np.sqrt(m["area_ratio"])
    uv -= uv.min(0)
    return uv, metrics(V, F, uv)


def split_patch(p: trimesh.Trimesh):
    """Bisect a patch into two connected pieces by 2-means on face normals (seam along the normal-cluster boundary)."""
    n = p.face_normals; c = n[[0, -1]].copy()
    for _ in range(20):
        lab = np.argmax(n @ c.T, 1)
        c = np.array([n[lab == k].mean(0) if (lab == k).any() else c[k] for k in range(2)])
        c /= np.linalg.norm(c, axis=1, keepdims=True)
    pieces = []
    for k in range(2):
        idx = np.nonzero(lab == k)[0]
        if len(idx) == 0:
            continue
        sub = p.submesh([idx], append=True, repair=False)
        for comp in trimesh.graph.connected_components(sub.face_adjacency, nodes=np.arange(len(sub.faces)), min_len=1):
            q = sub.submesh([comp], append=True, repair=False); q.merge_vertices(); q.remove_unreferenced_vertices()
            pieces.append(q)
    return pieces


def flatten_recursive(p: trimesh.Trimesh, max_stretch=MAX_STRETCH, depth=0, max_depth=4, min_area_cm2=6.0):
    """Returns list of (patch, uv, metrics). Splits until every piece satisfies max_stretch."""
    V, F = p.vertices, p.faces
    closed = len(boundary_loops(F)) == 0
    try:
        uv, m = (None, None) if closed else flatten(V, F)
    except RuntimeError:
        uv, m = None, None
    if uv is not None and (m["max_local_stretch"] <= max_stretch or depth >= max_depth or p.area * 1e4 < 2 * min_area_cm2):
        return [(p, uv, m)]
    if uv is None and depth >= max_depth:
        return []
    out = []
    for q in split_patch(p):
        if q.area * 1e4 < min_area_cm2:
            continue
        out += flatten_recursive(q, max_stretch, depth + 1, max_depth, min_area_cm2)
    return out


def refit(p: trimesh.Trimesh, uv, n_pins=12, iters=40):
    """Re-install the flat pattern onto the 3D target: ARAP with the flat piece as rest shape, a few pinned points.
    Returns per-vertex deviation (m) from the target surface."""
    F = p.faces.astype(np.int64)
    rest = np.hstack([uv, np.zeros((len(uv), 1))])
    n_pins = max(3, min(n_pins, len(p.vertices) // 6))
    if len(p.vertices) < 12:
        return p.vertices.copy(), np.zeros(len(p.vertices))
    idx = farthest(p.vertices, n_pins)
    data = igl.ARAPData()
    igl.arap_precomputation(rest, F, 3, idx.astype(np.int32), data)
    X = p.vertices.copy()
    for _ in range(iters):
        X = igl.arap_solve(p.vertices[idx], data, X)
    X = np.asarray(X)
    d = np.linalg.norm(X - p.vertices, axis=1)
    return X, d


def farthest(P, k):
    idx = [0]; d = np.linalg.norm(P - P[0], axis=1)
    for _ in range(k - 1):
        i = int(np.argmax(d)); idx.append(i); d = np.minimum(d, np.linalg.norm(P - P[i], axis=1))
    return np.array(idx)
