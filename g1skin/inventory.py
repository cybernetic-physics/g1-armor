"""Phase 1: link/mesh inventory + baseline renders."""
from __future__ import annotations
import os, json, numpy as np
from . import assets as A, model as M

FINGER = ("hand_thumb", "hand_index", "hand_middle")
SENSOR_LINKS = {"imu_in_torso", "imu_in_pelvis", "d435_link", "mid360_link"}


def classify(link, mesh):
    if link in SENSOR_LINKS:
        return "sensor-frame"
    if any(f in link for f in FINGER):
        return "finger (no foam: contact surface)"
    if mesh is None:
        return "no visual"
    if link == "logo_link":
        return "cosmetic insert on torso (part of torso shell)"
    if link in ("waist_yaw_link", "waist_roll_link"):
        return "internal (inside pelvis/torso gap)"
    if link.endswith("ankle_pitch_link"):
        return "internal (ankle gimbal block)"
    if link.endswith("wrist_roll_link") or link.endswith("wrist_yaw_link"):
        return "wrist gimbal (tight; abrasion skin at most)"
    if link.endswith("hand_palm_link"):
        return "Dex3 palm (no foam: gripping/contact)"
    if link.endswith("ankle_roll_link"):
        return "foot (no foam: sole friction; toe/heel bumper later)"
    if link == "pelvis":
        return "mostly covered by pelvis_contour_link shell"
    return "exterior bodywork"


def build(out=os.path.join(A.OUT, "baseline")):
    os.makedirs(out, exist_ok=True)
    u = A.urdf()
    rows = []
    for name, l in u["links"].items():
        mesh = A.link_mesh(name)
        pj = A.parent_of(name)
        rows.append(dict(
            link=name, parent_joint=pj["name"] if pj else None, joint_type=pj["type"] if pj else "root",
            visual=[os.path.basename(f) for f, _ in l["visual"]],
            collision=[(t, a.get("filename", "").split("/")[-1] if t == "mesh" else a) for t, a, _ in l["collision"]],
            mass_kg=l["mass"],
            faces=int(len(mesh.faces)) if mesh is not None else 0,
            area_cm2=round(float(mesh.area) * 1e4, 1) if mesh is not None else 0,
            watertight=bool(mesh.is_watertight) if mesh is not None else None,
            bodies=int(mesh.body_count) if mesh is not None else 0,
            extents_mm=[round(float(e) * 1e3, 1) for e in mesh.extents] if mesh is not None else None,
            role=classify(name, mesh)))
    joints = [dict(name=j["name"], type=j["type"], parent=j["parent"], child=j["child"],
                   axis=None if j["axis"] is None else j["axis"].tolist(),
                   lower_deg=None if j["lower"] is None else round(np.degrees(j["lower"]), 2),
                   upper_deg=None if j["upper"] is None else round(np.degrees(j["upper"]), 2))
              for j in u["joints"].values()]
    json.dump(dict(urdf=A.URDF, meshdir=A.MESHDIR, q_order=A.body_joints(), hand_order=A.hand_joints(),
                   links=rows, joints=joints), open(os.path.join(out, "inventory.json"), "w"), indent=1)
    with open(os.path.join(out, "inventory.md"), "w") as f:
        f.write(f"# G1 link/mesh inventory\n\nURDF: `{A.URDF}`\nmeshes: `{A.MESHDIR}` \n\n")
        f.write("| link | joint | visual mesh | collision | mass kg | faces | area cm² | wt | extents mm | role |\n|---|---|---|---|---|---|---|---|---|---|\n")
        for r in rows:
            f.write(f"| {r['link']} | {r['parent_joint']} ({r['joint_type']}) | {','.join(r['visual'])} | {'; '.join(c[0] if c[0]!='mesh' else 'mesh' for c in r['collision']) or '-'} | {r['mass_kg']} | {r['faces']} | {r['area_cm2']} | {r['watertight']} | {r['extents_mm']} | {r['role']} |\n")
        f.write("\n## Joints\n\n| joint | type | parent → child | axis | lower° | upper° |\n|---|---|---|---|---|---|\n")
        for j in joints:
            f.write(f"| {j['name']} | {j['type']} | {j['parent']} → {j['child']} | {j['axis']} | {j['lower_deg']} | {j['upper_deg']} |\n")
    return rows


def renders(out=os.path.join(A.OUT, "baseline", "renders"), model_path=None, prefix="stock"):
    os.makedirs(out, exist_ok=True)
    m = M.load(model_path)
    fk = M.FK(m); fk.set()
    for v in M.VIEWS:
        M.render(m, fk.d, os.path.join(out, f"{prefix}_{v}.png"), v)


if __name__ == "__main__":
    build(); renders()
