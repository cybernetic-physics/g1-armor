# G1 armor — full panel set report (2026-08-29)

## Result
- **55 pads, 2091 cm² of foam** (1/4" 1770 · 1/8" 109 · 1/16" 213 cm²) — 29 % of the 0.73 m² exposed shell surface, 47 % of what the operating-envelope map allows at all.
- **Acceptance:** recorded SONIC envelope 100.00 % clear (6004 stock-valid ticks), canonical poses 100 %, vendor-limit pair grids 94.5 % (208 of 3750 stock-valid extreme poses interfere, max 14.57 mm).
- **Mass:** 225.5 g at 180 kg/m³ (150.3–313.2 g over 120–250); L/R imbalance -4.5 g; whole-body COM shift [-0.07, 0.01, -2.03] mm.
- **Stock:** 6p35mm: 1 sheet, 32 % utilisation, 3p175mm: 1 sheet, 2 % utilisation, 1p5875mm: 1 sheet, 4 % utilisation of 304.8 × 1498.6 mm.

## ROM loss (single-joint sweeps, vendor limits, others at stance)
| joint | stock-free range | with foam | lost ° | cause |
|---|---|---|---|---|
| left_hip_roll_joint | -10.0 … 120.0 | -10.0 … 80.0 | 40.0 | 90° HIP_RO-L-6p35-01b vs left_wrist_yaw_link (0.45 mm); 100° HIP_RO-L-6p35-01b vs left_wrist_yaw_link (3.94 mm) |
| left_knee_joint | -5.0 … 156.5 | -5.0 … 148.0 | 8.5 | 157° KNEE-L-6p35-01b vs left_hip_yaw_link (0.37 mm) |
| right_hip_pitch_joint | -145.0 … 165.0 | -129.5 … 165.0 | 15.5 | -145° HIP_YA-R-6p35-01c vs torso_link (4.12 mm) |
| left_elbow_joint | -60.0 … 120.0 | -51.0 … 120.0 | 9.0 | -60° SHOULD-L-1p5875-01a vs left_elbow_link (2.52 mm) |

All other joints: no loss. Every loss sits at a vendor-limit extreme outside the recorded operating envelope; the pad and opposing link are named so a local notch can remove it if that motion is ever needed.

## Coverage by link (cm²)
| link | exposed | keep-out | map allows | padded | pads |
|---|---|---|---|---|---|
| pelvis_contour_link | 355 | 0 | 275 | 20 | 1 |
| left_hip_pitch_link | 223 | 0 | 117 | 48 | 2 |
| left_hip_roll_link | 359 | 0 | 199 | 59 | 2 |
| left_hip_yaw_link | 593 | 0 | 452 | 255 | 4 |
| left_knee_link | 706 | 0 | 634 | 446 | 9 |
| right_hip_pitch_link | 223 | 0 | 139 | 59 | 3 |
| right_hip_roll_link | 357 | 0 | 233 | 81 | 2 |
| right_hip_yaw_link | 593 | 0 | 451 | 265 | 4 |
| right_knee_link | 705 | 0 | 622 | 468 | 9 |
| torso_link | 1478 | 212 | 704 | 240 | 11 |
| left_shoulder_pitch_link | 65 | 0 | 42 | 16 | 1 |
| left_shoulder_roll_link | 171 | 0 | 65 | 0 | 0 |
| left_shoulder_yaw_link | 271 | 0 | 98 | 56 | 2 |
| left_elbow_link | 162 | 0 | 97 | 31 | 2 |
| left_wrist_roll_link | 52 | 0 | 3 | 0 | 0 |
| left_wrist_pitch_link | 74 | 0 | 8 | 0 | 0 |
| left_wrist_yaw_link | 74 | 0 | 21 | 0 | 0 |
| right_shoulder_pitch_link | 65 | 0 | 41 | 17 | 1 |
| right_shoulder_roll_link | 169 | 0 | 67 | 0 | 0 |
| right_shoulder_yaw_link | 270 | 0 | 110 | 11 | 1 |
| right_elbow_link | 160 | 0 | 77 | 20 | 1 |
| right_wrist_roll_link | 52 | 0 | 1 | 0 | 0 |
| right_wrist_pitch_link | 74 | 0 | 5 | 0 | 0 |
| right_wrist_yaw_link | 74 | 0 | 21 | 0 | 0 |

Uncovered on purpose: head (LiDAR/cameras), palms, feet, joint gaps, torso rear band (battery/ports — verify). The chest is limited by the recorded arm swing (map), not by fit.

## Iteration
`optimize.py` round 0 already met the acceptance set after the map radius was raised to the shell's 8 mm rolling-ball scale (the earlier 5 mm map let a pad sit on a seam bridged by the shell and interfere at every pose).

## Files
`results/panels/` (pads.json, mass.json, meshes/foam_*.stl + patch_*.stl), `results/patterns/<t>/` (SVG/DXF/PDF, sheets, pieces.json), `results/model/` (g1_stock.urdf, g1_foam.urdf, g1_foam.xml, renders), `results/rom/` (rom_summary.json, rom_table.md, round*/), `results/g1-armor-report.html`.
