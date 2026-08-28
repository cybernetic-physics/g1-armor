"""Clean outer-envelope shell per link: voxelize → morphological close → exterior flood fill → marching cubes →
Taubin smooth → project back onto the STL. Removes bolt holes, seams, inner walls; this is the surface foam conforms to."""
from __future__ import annotations
import os, functools, numpy as np, trimesh
from scipy import ndimage
from skimage import measure
from . import assets as A
import igl

PITCH = 0.002
CLOSE_R = 1          # voxels; seals pinholes in the rasterised surface
BALL_R = 4           # voxels; rolling-ball radius (8 mm) of the exterior: openings narrower than 2*BALL_R*PITCH are bridged
SHELL_DIR = os.path.join(A.OUT, "shells")


def ball(r):
    g = np.arange(-r, r + 1); x, y, z = np.meshgrid(g, g, g, indexing="ij")
    return (x * x + y * y + z * z) <= r * r


def build(link, pitch=PITCH, close_r=CLOSE_R, ball_r=BALL_R, target_faces_per_cm2=12.0):
    m = A.link_mesh(link)
    pad = (close_r + ball_r + 3) * pitch
    lo = m.bounds[0] - pad; hi = m.bounds[1] + pad
    shape = np.ceil((hi - lo) / pitch).astype(int) + 1
    occ = np.zeros(shape, bool)
    # rasterise triangles by dense surface sampling (robust to non-watertight input)
    n = int(max(20000, m.area / (pitch * pitch) * 3))
    pts, _ = trimesh.sample.sample_surface(m, n)
    pts = np.vstack([pts, m.vertices])
    ijk = np.round((pts - lo) / pitch).astype(int)
    occ[ijk[:, 0], ijk[:, 1], ijk[:, 2]] = True
    if close_r:
        occ = ndimage.binary_closing(occ, structure=ndimage.generate_binary_structure(3, 1), iterations=close_r)
    ext = ndimage.label(~occ, structure=ndimage.generate_binary_structure(3, 1))[0]
    border = set(np.unique(np.concatenate([ext[0].ravel(), ext[-1].ravel(), ext[:, 0].ravel(), ext[:, -1].ravel(), ext[:, :, 0].ravel(), ext[:, :, -1].ravel()])))
    border.discard(0)
    extm = np.isin(ext, list(border))
    # rolling ball: erode the exterior, keep what is still connected to the outside, dilate back
    er = ndimage.binary_erosion(extm, structure=ball(ball_r), border_value=1)
    lab = ndimage.label(er)[0]
    keep = set(np.unique(np.concatenate([lab[0].ravel(), lab[-1].ravel(), lab[:, 0].ravel(), lab[:, -1].ravel(), lab[:, :, 0].ravel(), lab[:, :, -1].ravel()]))); keep.discard(0)
    er = np.isin(lab, list(keep))
    extm = ndimage.binary_dilation(er, structure=ball(ball_r), border_value=1)
    solid = ~extm
    verts, faces, _, _ = measure.marching_cubes(solid.astype(np.float32), level=0.5, spacing=(pitch,) * 3)
    s = trimesh.Trimesh(verts + lo, faces[:, ::-1], process=True)
    comps = s.split(only_watertight=False)
    s = max(comps, key=lambda c: c.area)
    trimesh.smoothing.filter_taubin(s, lamb=0.5, nu=-0.53, iterations=12)
    # snap back onto the real surface where close (marching cubes sits ~half a voxel outside)
    closest, dist, _ = trimesh.proximity.closest_point(m, s.vertices)
    move = dist < pitch * 2.0
    s.vertices[move] = closest[move]
    trimesh.smoothing.filter_taubin(s, lamb=0.5, nu=-0.53, iterations=3)
    target = int(max(4000, s.area * 1e4 * target_faces_per_cm2))
    if len(s.faces) > target:
        V, F, _, _ = igl.qslim(np.asfortranarray(s.vertices, dtype=np.float64), np.asfortranarray(s.faces, dtype=np.int32), target)
        s = trimesh.Trimesh(V, F, process=True)
        s = max(s.split(only_watertight=False), key=lambda c: c.area)
    s.fix_normals()
    return s


@functools.lru_cache(None)
def link_shell(link) -> trimesh.Trimesh:
    os.makedirs(SHELL_DIR, exist_ok=True)
    f = os.path.join(SHELL_DIR, f"{link}.stl")
    if os.path.exists(f) and os.path.getmtime(f) > os.path.getmtime(__file__):
        return trimesh.load(f, force="mesh")
    s = build(link); s.export(f)
    return s
