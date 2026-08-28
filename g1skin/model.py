"""MuJoCo model built from the URDF; forward kinematics; offscreen renders."""
from __future__ import annotations
import os, numpy as np
os.environ.setdefault("MUJOCO_GL", "egl")
import mujoco
from . import assets as A

_cache = {}


def mujoco_urdf_text(path: str | None = None, meshdir: str | None = None) -> str:
    """URDF text with an absolute mesh dir so MuJoCo can compile it from anywhere."""
    import re
    s = open(path or A.URDF).read()
    meshdir = meshdir or A.MESHDIR
    s = s.replace('filename="meshes/', 'filename="')
    if "<mujoco>" in s:
        s = re.sub(r"<compiler[^>]*/>", f'<compiler meshdir="{meshdir}" balanceinertia="true" discardvisual="false"/>', s)
    else:
        s = s.replace("<robot", f'<robot><mujoco><compiler meshdir="{meshdir}" balanceinertia="true" discardvisual="false"/></mujoco', 1) if False else s
    return s


def load(path: str | None = None) -> mujoco.MjModel:
    path = path or A.URDF
    if path not in _cache:
        if path.endswith(".urdf"):
            _cache[path] = mujoco.MjModel.from_xml_string(mujoco_urdf_text(path))
        else:
            _cache[path] = mujoco.MjModel.from_xml_path(path)
    return _cache[path]


class FK:
    def __init__(self, model=None):
        self.m = model or load()
        self.d = mujoco.MjData(self.m)
        self.qadr = {mujoco.mj_id2name(self.m, mujoco.mjtObj.mjOBJ_JOINT, i): self.m.jnt_qposadr[i]
                     for i in range(self.m.njnt)}
        self.body_id = {mujoco.mj_id2name(self.m, mujoco.mjtObj.mjOBJ_BODY, i): i for i in range(self.m.nbody)}

    def set(self, q: dict[str, float] | None = None, body29=None, hand14=None):
        self.d.qpos[:] = 0
        if body29 is not None:
            for n, v in zip(A.body_joints(), body29):
                self.d.qpos[self.qadr[n]] = v
        if hand14 is not None:
            for n, v in zip(A.hand_joints(), hand14):
                self.d.qpos[self.qadr[n]] = v
        for n, v in (q or {}).items():
            self.d.qpos[self.qadr[n]] = v
        mujoco.mj_kinematics(self.m, self.d)

    def pose(self, link: str):
        """World pose of a URDF link; fixed-joint links (merged by the URDF loader) are resolved via URDF origins."""
        if link in self.body_id:
            i = self.body_id[link]
            T = np.eye(4)
            T[:3, :3] = self.d.xmat[i].reshape(3, 3)
            T[:3, 3] = self.d.xpos[i]
            return T
        j = A.parent_of(link)
        if j is None:
            return np.eye(4)
        assert j["type"] == "fixed", link
        return self.pose(j["parent"]) @ j["T"]


VIEWS = {  # azimuth, elevation (deg)
    "front": (180, -10), "rear": (0, -10), "left": (90, -10), "right": (-90, -10),
    "top": (180, -89), "front34": (135, -20), "rear34": (-45, -20),
}


def render(model, data, out_png, view="front34", w=1280, h=1280, lookat=(0, 0, -0.15), dist=2.3,
           geomgroups=(1,), scene_cb=None):
    model.vis.global_.offwidth = max(model.vis.global_.offwidth, w)
    model.vis.global_.offheight = max(model.vis.global_.offheight, h)
    model.vis.headlight.ambient[:] = 0.45
    model.vis.headlight.diffuse[:] = 0.7
    model.vis.headlight.specular[:] = 0.2
    r = mujoco.Renderer(model, h, w)
    cam = mujoco.MjvCamera()
    cam.type = mujoco.mjtCamera.mjCAMERA_FREE
    cam.lookat[:] = lookat
    cam.distance = dist
    cam.azimuth, cam.elevation = VIEWS[view] if isinstance(view, str) else view
    opt = mujoco.MjvOption()
    opt.geomgroup[:] = 0
    for g in geomgroups:
        opt.geomgroup[g] = 1
    r.update_scene(data, cam, opt)
    if scene_cb:
        scene_cb(r.scene)
    img = r.render()
    from PIL import Image
    Image.fromarray(img).save(out_png)
    r.close()
    return img
