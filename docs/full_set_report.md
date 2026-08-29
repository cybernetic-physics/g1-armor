# G1 armor — coverage-first wrap set (2026-08-29)

## Policy
Cover every exposed, non-keep-out surface that is not a mating seam (clearance < 4.2 mm at some recorded pose), as one
continuous wrap per link (split into two halves only when the sheet could not conform). Thickness by protection priority
(1/4" shins and thighs, 1/8" trunk/arms/hips, 1/16" shoulder caps and wrists), **skived** locally to the clearance the
recorded motion allows, so nothing is left bare for the sake of a stricter rule. Hands, wrists and the cosmetic logo
insert are soft contacts (guard-managed) and never block foam.

## Result
- **42 wraps, 8558 cm²** of foam = 95 % of the 0.90 m² wrappable surface (1/4" 2647 · 1/8" 4512 · 1/16" 1399 cm²); 4730 cm² carry skive zones (thinned toward joints).
- **Patterns:** every wrap flattened on the foam mid-surface (bend allowance) with an opening seam on the hidden side, relief darts where double curvature exceeds 15 / 10 / 8 % strain, fold lines where the shell creases tighter than 2 t. All 42 pieces are within hand-installable strain (RMS ≤ 10–25 %). Largest: TORSO-C-3p175-02 839 cm² (585×329 mm), TORSO-C-3p175-01 809 cm² (527×371 mm), HIPROLL-L-3p175-01 370 cm² (229×210 mm), KNEE-L-6p35-01 356 cm² (360×175 mm).
- **Motion:** recorded SONIC envelope 99.98 % clear of hard interference (>1 mm foam compression) with 12 soft contacts; canonical poses 100 %; vendor-limit pair grids 89.3 % (461 extreme poses interfere, max 14.57 mm).
- **Mass:** 411.5 g at 180 kg/m³ (274.3–571.5 g); L/R imbalance 2.0 g; COM shift [-0.07, 0.04, -2.05] mm.
- **Stock:** 3p175mm: 2 sheet(s), 6p35mm: 2 sheet(s), 1p5875mm: 1 sheet(s) of 304.8 × 1498.6 mm.

## ROM loss at vendor limits (single-joint sweeps)
| joint | stock-free | with foam | lost ° | cause |
|---|---|---|---|---|
| left_hip_pitch_joint | -129.5 … 165.0 | -114.0 … 134.0 | 46.5 | -129° HIPYAW-L-6p35-02 vs left_elbow_link (3.88 mm); 150° HIPPITCH-L-3p175-01 vs pelvis_contour_link (2.64 mm) |
| left_hip_roll_joint | -10.0 … 140.0 | -10.0 … 130.0 | 10.0 | 140° ELBOW-L-3p175-01 vs left_hip_yaw_link (10.88 mm) |
| left_knee_joint | -5.0 … 156.5 | 3.5 … 148.0 | 17.0 | -5° KNEE-L-6p35-03 vs left_hip_yaw_link (2.6 mm); 157° HIPYAW-L-6p35-01 vs left_knee_link (1.29 mm) |
| right_hip_pitch_joint | -145.0 … 165.0 | -114.0 … 118.5 | 77.5 | -145° HIPROLL-R-3p175-02 vs right_elbow_link (5.03 mm); -129° HIPROLL-R-3p175-01 vs right_elbow_link (3.99 mm) |
| right_knee_joint | -5.0 … 156.5 | -5.0 … 148.0 | 8.5 | 157° HIPYAW-R-6p35-02 vs right_knee_link (1.48 mm) |
| left_elbow_joint | -60.0 … 120.0 | -51.0 … 120.0 | 9.0 | -60° ELBOW-L-3p175-01 vs left_shoulder_yaw_link (4.55 mm) |
| right_elbow_joint | -60.0 … 120.0 | -51.0 … 120.0 | 9.0 | -60° SHOULDERYAW-R-3p175-01 vs right_elbow_link (3.73 mm) |

22 joints lose nothing. Losses are at vendor extremes outside the recorded envelope; each names the wrap and the link it meets so a local skive/notch can remove it.

## Coverage by link (cm²)
| link | wrappable | padded | 1/4" | 1/8" | 1/16" | wraps |
|---|---|---|---|---|---|---|
| pelvis_contour_link | 751 | 751 | 0 | 751 | 0 | 4 |
| left_hip_pitch_link | 244 | 232 | 0 | 232 | 0 | 1 |
| left_hip_roll_link | 389 | 370 | 0 | 370 | 0 | 1 |
| left_hip_yaw_link | 615 | 595 | 595 | 0 | 0 | 2 |
| left_knee_link | 752 | 735 | 735 | 0 | 0 | 3 |
| right_hip_pitch_link | 242 | 231 | 0 | 231 | 0 | 1 |
| right_hip_roll_link | 388 | 366 | 0 | 366 | 0 | 2 |
| right_hip_yaw_link | 613 | 593 | 593 | 0 | 0 | 2 |
| right_knee_link | 741 | 724 | 724 | 0 | 0 | 3 |
| torso_link | 1691 | 1648 | 0 | 1648 | 0 | 2 |
| left_shoulder_pitch_link | 97 | 82 | 0 | 0 | 82 | 1 |
| left_shoulder_roll_link | 195 | 178 | 0 | 0 | 178 | 1 |
| left_shoulder_yaw_link | 271 | 252 | 0 | 252 | 0 | 1 |
| left_elbow_link | 206 | 199 | 0 | 199 | 0 | 1 |
| left_wrist_roll_link | 144 | 117 | 0 | 0 | 117 | 2 |
| left_wrist_pitch_link | 201 | 201 | 0 | 0 | 201 | 2 |
| left_wrist_yaw_link | 149 | 121 | 0 | 0 | 121 | 2 |
| right_shoulder_pitch_link | 94 | 81 | 0 | 0 | 81 | 1 |
| right_shoulder_roll_link | 197 | 178 | 0 | 0 | 178 | 1 |
| right_shoulder_yaw_link | 285 | 267 | 0 | 267 | 0 | 2 |
| right_elbow_link | 202 | 195 | 0 | 195 | 0 | 1 |
| right_wrist_roll_link | 144 | 117 | 0 | 0 | 117 | 2 |
| right_wrist_pitch_link | 201 | 201 | 0 | 0 | 201 | 2 |
| right_wrist_yaw_link | 150 | 122 | 0 | 0 | 122 | 2 |

Bare on purpose: head (LiDAR/cameras), palms, feet, torso rear band (battery/ports — verify), and mating seams inside the wraps (cut-outs).

## Material behaviour built into the patterns
- Flattened on the mid-surface: pattern lengths are neutral-axis lengths (bend allowance for the sheet thickness).
- Darts: geodesic relief slits from the most strained interior region to the nearest edge, added until the 98th-percentile strain is within the allowance for the sheet.
- Fold lines (blue dashed): shell creases with radius < 2 t — crease the foam there rather than expecting it to wrap.
- Skive zones (green hatched): thin to the labelled thickness with a skiving knife/sander before wrapping; "CUT OUT" zones are mating seams.

## Files
`results/panels/` (pads.json, mass.json, meshes/foam_*.stl, patch_*.stl + *_tv.npz), `results/patterns/<t>/` (SVG/DXF/PDF, sheets, pieces.json with folds/darts/skive), `results/model/` (g1_foam.urdf, g1_foam.xml, renders), `results/rom/`, `results/g1-armor-report.html`.
