"""Phase 10–11: foam mass/COM report and the padded robot model (URDF with fixed foam links, MJCF with visual + convex collision)."""
from __future__ import annotations
import os, json, shutil, numpy as np, trimesh, mujoco
import xml.etree.ElementTree as ET
from . import assets as A, model as M, mjcf_edit as ME, poses as P, thickness_map as TM

DENSITIES = (120.0, 180.0, 250.0)   # kg/m³ candidates for closed-cell neoprene sheet; 180 nominal
PANELS = os.path.join(A.OUT, "panels")


def mass_report(pads_json=None, rho=180.0):
    J = json.load(open(pads_json or os.path.join(PANELS, "pads.json"))); pads = J["pads"]
    fk = M.FK(); fk.set(body29=P.stance())
    rows = []; com = np.zeros(3); mtot = 0.0
    for p in pads:
        s = trimesh.load(os.path.join(PANELS, "meshes", p["stl"]), force="mesh"); v = abs(s.volume)
        m = v * rho; T = fk.pose(p["link"]); c = T[:3, :3] @ s.center_mass + T[:3, 3]
        com += m * c; mtot += m
        rows.append(dict(id=p["id"], link=p["link"], side=p["side"], t=p["thickness_mm"], area_cm2=p["area_cm2"], volume_cm3=v * 1e6, mass_g={str(int(r)): v * r * 1e3 for r in DENSITIES}))
    by = lambda key: {k: round(sum(r["mass_g"][str(int(rho))] for r in rows if r[key] == k), 1) for k in sorted({r[key] for r in rows}, key=str)}
    # robot COM (stock) for the shift
    mdl = M.load(); d = fk.d; mujoco.mj_forward(mdl, d)
    rc = np.sum([mdl.body_mass[i] * d.xipos[i] for i in range(mdl.nbody)], axis=0) / mdl.body_mass.sum(); Mr = float(mdl.body_mass.sum())
    left = sum(r["mass_g"][str(int(rho))] for r in rows if r["side"] == "L"); right = sum(r["mass_g"][str(int(rho))] for r in rows if r["side"] == "R")
    rep = dict(density_kg_m3=rho, total_g={str(int(r)): round(sum(x["mass_g"][str(int(r))] for x in rows), 1) for r in DENSITIES}, by_link=by("link"), by_thickness=by("t"), by_side=by("side"),
               left_right_imbalance_g=round(left - right, 1), foam_com_m=(com / max(mtot, 1e-9)).round(4).tolist(), robot_mass_kg=round(Mr, 2), robot_com_m=rc.round(4).tolist(),
               com_shift_mm=(((com + Mr * rc) / (mtot + Mr) - rc) * 1e3).round(2).tolist(), pads=rows)
    json.dump(rep, open(os.path.join(PANELS, "mass.json"), "w"), indent=1)
    return rep


def write_models(pads_json=None, out=os.path.join(A.OUT, "model")):
    os.makedirs(os.path.join(out, "meshes"), exist_ok=True)
    J = json.load(open(pads_json or os.path.join(PANELS, "pads.json"))); pads = J["pads"]
    # stock copies
    shutil.copy(A.URDF, os.path.join(out, "g1_stock.urdf"))
    stock = ME.stock_mjcf(os.path.join(out, "g1_stock.xml"))
    # URDF with foam as fixed child links (visual + collision = same STL; MuJoCo hulls it for collision)
    tree = ET.parse(A.URDF); root = tree.getroot()
    import igl
    for p in pads:
        fn = p["stl"]
        # simulation mesh: decimated patch surface offset to the layer's outer face (closed solids can exceed MuJoCo's decoder limits)
        pm = trimesh.load(os.path.join(PANELS, "meshes", f"patch_{p['id']}.stl"), force="mesh")
        if len(pm.faces) > 5000:
            V, F, _, _ = igl.qslim(np.asfortranarray(pm.vertices, dtype=np.float64), np.asfortranarray(pm.faces, dtype=np.int32), 5000)
            if len(F) > 50: pm = trimesh.Trimesh(V, F, process=True)
        off = (p.get("gap_mm", 0.0) + p["thickness_mm"]) * 1e-3
        pm.vertices = pm.vertices + pm.vertex_normals * off; pm.export(os.path.join(out, "meshes", fn))
        ln = f"foam_{p['id']}"; rgba = {6.35: "0.8 0.1 0.1 1", 3.175: "0.95 0.5 0.1 1", 1.5875: "0.95 0.85 0.2 1"}[p["thickness_mm"]]
        l = ET.SubElement(root, "link", name=ln)
        v = ET.SubElement(l, "visual"); ET.SubElement(ET.SubElement(v, "geometry"), "mesh", filename=f"meshes/{fn}"); ET.SubElement(ET.SubElement(v, "material", name=f"foam_{p['thickness_mm']}"), "color", rgba=rgba)
        c = ET.SubElement(l, "collision"); ET.SubElement(ET.SubElement(c, "geometry"), "mesh", filename=f"meshes/{fn}")
        i = ET.SubElement(l, "inertial"); ET.SubElement(i, "mass", value=f"{p['volume_cm3'] * 1e-6 * 180:.5f}"); ET.SubElement(i, "inertia", ixx="1e-6", iyy="1e-6", izz="1e-6", ixy="0", ixz="0", iyz="0")
        j = ET.SubElement(root, "joint", name=f"{ln}_joint", type="fixed"); ET.SubElement(j, "parent", link=p["link"]); ET.SubElement(j, "child", link=ln); ET.SubElement(j, "origin", xyz="0 0 0", rpy="0 0 0")
    tree.write(os.path.join(out, "g1_foam.urdf"))
    # MJCF: visual (group 2) + convex collision pieces (group 3, contype 1) per pad
    from scipy.spatial import ConvexHull
    geoms = []
    for p in pads:
        fn = os.path.join(out, "meshes", p["stl"]); col = {6.35: (0.8, 0.1, 0.1, 1), 3.175: (0.95, 0.5, 0.1, 1), 1.5875: (0.95, 0.85, 0.2, 1)}[p["thickness_mm"]]
        geoms.append(dict(name=f"foam_{p['id']}", link=p["link"], file=fn, rgba=col, group=2))
        geoms.append(dict(name=f"foamc_{p['id']}", link=p["link"], file=fn, rgba=(col[0], col[1], col[2], 0.3), group=3, collision=True))
    ME.inject(stock, os.path.join(out, "g1_foam.xml"), geoms, os.path.join(out, "meshes"))
    mujoco.MjModel.from_xml_path(os.path.join(out, "g1_foam.xml"))   # compile check
    return out


def render(out=os.path.join(A.OUT, "model")):
    m = mujoco.MjModel.from_xml_path(os.path.join(out, "g1_foam.xml")); fk = M.FK(m); fk.set(body29=P.stance())
    for v in M.VIEWS:
        M.render(m, fk.d, os.path.join(out, f"foam_{v}.png"), v, geomgroups=(1, 2))
    from PIL import Image
    ims = [Image.open(os.path.join(out, f"foam_{v}.png")).crop((300, 100, 980, 1200)) for v in ("front", "left", "rear", "right")]
    im = Image.new("RGB", (sum(i.width for i in ims), ims[0].height)); x = 0
    for i in ims: im.paste(i, (x, 0)); x += i.width
    im.save(os.path.join(out, "foam_4up.png"))


if __name__ == "__main__":
    r = mass_report(); print({k: v for k, v in r.items() if k != "pads"})
    write_models(); render()
