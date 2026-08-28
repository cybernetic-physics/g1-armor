"""G1 asset locations, URDF parsing, per-link mesh loading (link frame, metres)."""
from __future__ import annotations
import os, functools, math
import xml.etree.ElementTree as ET
import numpy as np
import trimesh, logging
trimesh.util.log.setLevel(logging.ERROR)

SKIN = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))   # repo root
XR = os.environ.get("G1ARMOR_G1_ASSETS", os.path.join(SKIN, "assets", "g1"))   # Unitree G1 description (URDF + STL)
URDF = os.path.join(XR, "g1_body29_hand14.urdf")
MESHDIR = os.path.join(XR, "meshes")
OUT = os.environ.get("G1ARMOR_OUT", os.path.join(SKIN, "results"))
CORPUS = os.environ.get("G1ARMOR_CORPUS", os.path.join(SKIN, "data", "corpus"))   # recorded joint-angle CSVs (29 cols)
HULLS = os.path.join(SKIN, "assets", "g1_collision_hulls.json")

IN = 25.4
THICK = {"1p5875mm": 1.5875, "3p175mm": 3.175, "6p35mm": 6.35}


def rpy_to_R(r, p, y):
    cr, sr, cp, sp, cy, sy = math.cos(r), math.sin(r), math.cos(p), math.sin(p), math.cos(y), math.sin(y)
    return np.array([[cy*cp, cy*sp*sr - sy*cr, cy*sp*cr + sy*sr],
                     [sy*cp, sy*sp*sr + cy*cr, sy*sp*cr - cy*sr],
                     [-sp, cp*sr, cp*cr]])


def origin_T(el):
    T = np.eye(4)
    if el is None:
        return T
    xyz = [float(v) for v in el.get("xyz", "0 0 0").split()]
    rpy = [float(v) for v in el.get("rpy", "0 0 0").split()]
    T[:3, :3] = rpy_to_R(*rpy)
    T[:3, 3] = xyz
    return T


@functools.lru_cache(None)
def urdf():
    root = ET.parse(URDF).getroot()
    links, joints = {}, {}
    for l in root.findall("link"):
        vis = [(m.get("filename"), origin_T(v.find("origin"))) for v in l.findall("visual") for m in v.findall("geometry/mesh")]
        col = []
        for c in l.findall("collision"):
            g = c.find("geometry")[0]
            col.append((g.tag, dict(g.attrib), origin_T(c.find("origin"))))
        m = l.find("inertial/mass")
        links[l.get("name")] = dict(name=l.get("name"), visual=vis, collision=col,
                                    mass=float(m.get("value")) if m is not None else 0.0)
    order = []
    for j in root.findall("joint"):
        lim = j.find("limit"); ax = j.find("axis")
        d = dict(name=j.get("name"), type=j.get("type"), parent=j.find("parent").get("link"),
                 child=j.find("child").get("link"), T=origin_T(j.find("origin")),
                 axis=np.array([float(v) for v in ax.get("xyz").split()]) if ax is not None else None,
                 lower=float(lim.get("lower")) if lim is not None else None,
                 upper=float(lim.get("upper")) if lim is not None else None)
        joints[d["name"]] = d
        if d["type"] == "revolute":
            order.append(d["name"])
    return dict(links=links, joints=joints, order=order)


def body_joints():
    """29 body joints in SONIC/q.csv order (URDF file order, hands excluded)."""
    return [j for j in urdf()["order"] if "hand_" not in j]


def hand_joints():
    return [j for j in urdf()["order"] if "hand_" in j]


def parent_of(link):
    for j in urdf()["joints"].values():
        if j["child"] == link:
            return j
    return None


@functools.lru_cache(None)
def link_mesh(link: str) -> trimesh.Trimesh | None:
    """Visual mesh of a link in the link frame (metres). None if no visual."""
    parts = []
    for fn, T in urdf()["links"][link]["visual"]:
        m = trimesh.load(os.path.join(XR, fn), force="mesh")
        m.apply_transform(T)
        parts.append(m)
    if not parts:
        return None
    m = trimesh.util.concatenate(parts) if len(parts) > 1 else parts[0]
    m.merge_vertices()
    m.remove_unreferenced_vertices()
    return m


def joint_distance():
    """Number of joints (revolute or fixed) separating link pairs along the tree."""
    import networkx as nx
    g = nx.Graph()
    for j in urdf()["joints"].values():
        g.add_edge(j["parent"], j["child"], fixed=j["type"] == "fixed")
    # collapse fixed joints: distance counted in revolute joints only
    rev = nx.Graph()
    for a, b, d in g.edges(data=True):
        rev.add_edge(a, b, weight=0 if d["fixed"] else 1)
    return dict(nx.all_pairs_dijkstra_path_length(rev))
