# G1 neoprene skin — first-task report (2026-08-28)

## 1. Inventory
`results/baseline/inventory.md|json`: 44 links / 43 joints (29 body revolute in q.csv order + 14 Dex3), meshes,
collision representation (mesh for most, cylinders for shoulder pitch/roll, 4 spheres per foot), masses,
areas, watertightness, role. Exterior bodywork = pelvis_contour, hip pitch/roll/yaw, knee (shin), torso,
shoulder pitch/roll/yaw, elbow (forearm). Renders (7 views, URDF zero and recorded stance):
`results/baseline/renders/`.

## 2. Keep-outs (Category D) — `config/keepouts.yaml`
head (Mid360 + D435 + speaker), torso top/neck, torso rear upper band (battery latch, button, ports —
ASSUMPTION), shoulder yokes, pelvis_contour top (waist gap), palms, feet, internal links (pelvis frame,
waist yaw/roll, ankle pitch blocks).

## 3. Swept clearance findings — `results/clearance/summary.md`
- The vendor joint-limit hypervolume is not self-collision-free for the **stock** robot: 93/609 single-joint
  sweep poses and 1332/5082 two-joint grid poses penetrate > 8 mm (e.g. hip roll limits ±170°,
  shoulder_roll −80° drives the elbow through the torso). These are excluded; list in `rejected_poses.json`.
  64/6066 recorded ticks also exceed 8 mm hull overlap (hull error + light contact the guard admits).
- Adjacent nested shells (knee cap inside thigh, upper arm inside shoulder yaw) have 0 mm clearance by
  design → those bands get no foam and define the edge setbacks.
- Rigid-link medians over the recorded envelope: torso 16.4 mm, thigh 14.4, shin 40 (cut-off), forearm 8.4,
  upper arm 5.9, hip roll 3.4.
- Hands come within 0–1 mm of the chest and thighs in the corpus (AVP teleop reaches). Treated separately.

## 4. Preliminary thickness map — `results/thickness/thickness_map.md`, renders `thickness_{op,all}_*.png`
Operating envelope (`t_op`, cm² of shell area at 1.59 / 3.18 / 6.35):
torso 223 / 290 / 307 (rear and flanks 6.35, chest 1.59–3.18 limited by arm swing), shin 25 / 45 / 580 each,
thigh (hip_yaw) 42 / 70 / 360 each, forearm 26–31 / 36–40 / 27–46, upper arm (shoulder_yaw) 74–81 / 33 / 20–25,
pelvis_contour 25 / 55 / 163, hip roll 18–26 / 33–38 / 60–66, shoulder pitch/roll ≈ 37 / 9 / 5 and 50 / 25 / 11.
Full vendor limits (`t_all`) shrink the torso to 213 / 183 / 95 and the thighs to ≈ 70 / 70 / 50.
Design basis proposed: `t_op` for panel extents, `t_all` reported as the theoretical-loss table.

## 5. Representative panels — `results/repr/report.json`, `results/repr/patterns/`, `results/repr/repr_*.png`
| part | region | pieces | max local stretch | class | refit dev max (mm) | foam vol |
|---|---|---|---|---|---|---|
| TF-01 torso front, 3.175 mm | 35 cm² (chest is mostly ≤ 1.59 mm under t_op) | 2 | 0.3 / 0.7 % | zero | 0.45 | 12 cm³ |
| LFA-01 forearm outer, 3.175 mm | 57 cm² | 2 (+2 slivers < 8 cm² dropped) | 1.3 / 5.2 % | minor / moderate | 2.7 | 9.3 cm³ |
| LKN-01 shin/knee outer, 6.35 mm | 538 cm² | 10 (+2 dropped) | 0.5–3.4 % | zero–moderate | 12.4 (one strip), else ≤ 5.2 | 354 cm³ |

Flattening is internally consistent: 2D/3D area ratio 1.000, boundary length ratio 0.999–1.007, ARAP
re-installation mean deviation 0.2–1 mm. Templates: per-piece and nested-sheet SVG/DXF/full-scale PDF/tiled
Letter+A4 PDF with calibration square; 6.35 mm parts use 484 mm of one 12"×59" sheet (9.9 % utilisation of a
full sheet — rectangle nesting, small part count).

## 6. Straightforward vs. segmentation-needed surfaces
- Straightforward (single-curved, one piece): torso rear/flank slabs, chest plate, shin front/outer,
  thigh outer, pelvis rear.
- Need segmentation: shin as a tube (currently split into strips by the normal-cluster bisection — replace
  with 2–3 seams along the shin axis), forearm (compound curvature around the elbow shroud), shoulder yaw
  cap, hip roll housings (doubly curved, 1.59 mm only), pelvis_contour (lattice, many openings).
- Not flattenable / no foam: head, palms, feet, shoulder pitch/roll rings (cylindrical bands ≤ 1.59 mm).

## 7. Next
1. Seam-aware segmentation (curvature-line seams, merge slivers) and full-robot panel set from `t_op`.
2. Per-panel edge-setback sweep {2,3,5,8,10} mm against the multi-joint pose sets.
3. Modified URDF + MJCF with foam (visual + convex collision), ROM/collision validation vs baseline,
   loss table, optimisation loop, mass/COM report, fabrication package.
