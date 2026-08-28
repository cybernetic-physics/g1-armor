"""Write the stock model as MJCF and inject extra visual/collision mesh geoms per URDF link."""
from __future__ import annotations
import os, numpy as np, mujoco
import xml.etree.ElementTree as ET
from scipy.spatial.transform import Rotation as R
from . import assets as A, model as M


def stock_mjcf(path):
    m = M.load()
    mujoco.mj_saveLastXML(path, m)
    return path


def body_of(link):
    """(mujoco body name, fixed transform link→body) for any URDF link."""
    T = np.eye(4); l = link
    m = M.load(); names = {mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_BODY, i) for i in range(m.nbody)}
    while l not in names:
        j = A.parent_of(l)
        if j is None:
            return "world", T
        T = j["T"] @ T; l = j["parent"]
    return l, T


def inject(mjcf_in, mjcf_out, geoms, meshdir):
    """geoms: list of dict(name, link, file(abs stl), rgba, group, collision:bool, T(4x4 in link frame, optional))."""
    tree = ET.parse(mjcf_in); root = tree.getroot()
    asset = root.find("asset")
    bodies = {b.get("name"): b for b in root.iter("body")}
    bodies["world"] = root.find("worldbody")
    for g in geoms:
        ET.SubElement(asset, "mesh", name=g["name"], file=os.path.abspath(g["file"]))
        body, Tb = body_of(g["link"])
        T = Tb @ g.get("T", np.eye(4))
        q = R.from_matrix(T[:3, :3]).as_quat()  # xyzw
        attrs = dict(name=g["name"], type="mesh", mesh=g["name"], pos=" ".join(f"{v:.6f}" for v in T[:3, 3]),
                     quat=f"{q[3]:.6f} {q[0]:.6f} {q[1]:.6f} {q[2]:.6f}", group=str(g.get("group", 2)),
                     rgba=" ".join(str(v) for v in g.get("rgba", (1, 0, 0, 1))))
        if not g.get("collision", False):
            attrs.update(contype="0", conaffinity="0", density="0")
        else:
            attrs.update(density="0", contype="1", conaffinity="1")
        ET.SubElement(bodies[body], "geom", **attrs)
    tree.write(mjcf_out)
    return mjcf_out
