# G1 armor — layered wrap set (2026-08-29)

## Construction
- **Base layer**: one 1/16" wrap per link (halves only where the sheet cannot conform), covering every exposed, non-keep-out surface that is not a mating seam. Any spot that cannot take foam is opened to the nearest edge as a short notch — outlines are single clean loops, no interior cut-outs.
- **Top layer**: separate pieces that stack on the base where clearance allows: 1/8" where the map permits 1/4" (total 4.8 mm), 1/16" where it permits 1/8" (total 3.2 mm). No sanding/skiving anywhere.
- Every piece is flattened on its own mid-surface (bend allowance), with an opening seam on the hidden side, relief darts (red cut lines) where the 98th-percentile strain exceeds 15 / 10 / 8 %, dashed fold lines where the shell creases tighter than 2 t, and outlines smoothed (1 mm simplify + 3 mm morphological open/close) so mesh jaggies vanish while deliberate corners survive.

## Result
- **35 base wraps (0.70 m²) + 17 top pieces (0.35 m²)** = 84 % of the 0.82 m² wrappable surface; all 52 pieces within hand-installable strain.
- Largest pieces: TORSO-C-BASE01-1p5875 1345 cm² (767×356 mm, rms 5.7 %), KNEE-L-BASE01-1p5875 702 cm² (347×330 mm, rms 4.1 %), KNEE-R-BASE01-1p5875 673 cm² (408×266 mm, rms 4.7 %), KNEE-L-TOP01-3p175 527 cm² (283×326 mm, rms 3.1 %), KNEE-R-TOP01-3p175 522 cm² (288×290 mm, rms 4.2 %).
- **Motion:** recorded SONIC envelope 99.98 % free of hard interference (>1 mm compression; 41 soft contacts), canonical 93 %, vendor-limit grids 84.2 % (max 11.4 mm at extremes).
- **Mass:** 402.2 g at 180 kg/m³ (268.2–558.7 g); L/R imbalance 4.8 g; COM shift [-0.07, 0.05, -1.27] mm.
- **Stock:** 1p5875mm: 3 sheet(s), 3p175mm: 2 sheet(s).

## ROM loss at vendor limits
| joint | stock-free | with foam | lost ° | cause |
|---|---|---|---|---|
| left_hip_pitch_joint | -129.5 … 165.0 | -98.5 … 118.5 | 77.5 | -129° HIPROLL-L-BASE01-1p5875 vs left_elbow_link (3.49 mm); -114° HIPROLL-L-BASE01-1p5875 vs pelvis_contour_link (1.17 mm) |
| left_hip_roll_joint | -10.0 … 140.0 | -10.0 … 120.0 | 20.0 | 130° HIPPITCH-L-BASE02-1p5875 vs left_hip_roll_link (2.24 mm); 140° ELBOW-L-BASE01-1p5875 vs left_hip_yaw_link (10.88 mm) |
| left_knee_joint | -5.0 … 156.5 | 3.5 … 156.5 | 8.5 | -5° KNEE-L-BASE01-1p5875 vs left_hip_yaw_link (2.6 mm) |
| right_hip_pitch_joint | -145.0 … 165.0 | -114.0 … 118.5 | 77.5 | -145° HIPYAW-R-BASE01-1p5875 vs right_shoulder_yaw_link (5.93 mm); -129° HIPROLL-R-BASE01-1p5875 vs right_elbow_link (3.99 mm) |
| right_knee_joint | -5.0 … 156.5 | 3.5 … 148.0 | 17.0 | -5° KNEE-R-BASE01-1p5875 vs right_hip_yaw_link (2.23 mm); 157° HIPYAW-R-BASE01-1p5875 vs right_knee_link (1.48 mm) |
| left_elbow_joint | -60.0 … 120.0 | -51.0 … 120.0 | 9.0 | -60° ELBOW-L-BASE01-1p5875 vs left_shoulder_yaw_link (4.55 mm) |
| right_elbow_joint | -60.0 … 120.0 | -51.0 … 120.0 | 9.0 | -60° SHOULDERYAW-R-BASE01-1p5875 vs right_elbow_link (3.73 mm) |

22 joints lose nothing inside the stock-collision-free range.

## Per link (cm²)
| link | wrappable | base | top 1/8" | top 1/16" | pieces |
|---|---|---|---|---|---|
| pelvis_contour_link | 751 | 561 | 439 | 0 | 8 |
| left_hip_pitch_link | 241 | 223 | 132 | 0 | 3 |
| left_hip_roll_link | 378 | 343 | 203 | 0 | 2 |
| left_hip_yaw_link | 582 | 520 | 315 | 0 | 2 |
| left_knee_link | 733 | 702 | 527 | 0 | 2 |
| right_hip_pitch_link | 239 | 221 | 126 | 0 | 2 |
| right_hip_roll_link | 382 | 341 | 186 | 0 | 2 |
| right_hip_yaw_link | 577 | 516 | 321 | 0 | 2 |
| right_knee_link | 727 | 673 | 522 | 0 | 2 |
| torso_link | 1519 | 1382 | 518 | 50 | 5 |
| left_shoulder_pitch_link | 93 | 74 | 0 | 0 | 1 |
| left_shoulder_roll_link | 185 | 125 | 0 | 0 | 3 |
| left_shoulder_yaw_link | 195 | 160 | 0 | 0 | 1 |
| left_elbow_link | 203 | 158 | 59 | 0 | 2 |
| left_wrist_roll_link | 106 | 51 | 0 | 0 | 1 |
| left_wrist_pitch_link | 119 | 97 | 0 | 0 | 1 |
| left_wrist_yaw_link | 115 | 67 | 0 | 0 | 1 |
| right_shoulder_pitch_link | 91 | 100 | 0 | 0 | 1 |
| right_shoulder_roll_link | 178 | 125 | 0 | 0 | 3 |
| right_shoulder_yaw_link | 243 | 170 | 0 | 0 | 1 |
| right_elbow_link | 198 | 142 | 0 | 64 | 2 |
| right_wrist_roll_link | 105 | 34 | 0 | 0 | 1 |
| right_wrist_pitch_link | 166 | 89 | 0 | 0 | 1 |
| right_wrist_yaw_link | 119 | 77 | 0 | 0 | 3 |

Bare on purpose: head (LiDAR/cameras), palms, feet, torso rear band (battery/ports — verify), joint mating seams (notched).

## Fold visualisation
The interactive report shows each piece as its flat pattern in front of the robot and folds it onto its place (vertex-matched flat ↔ installed geometry, seams and darts opening as it wraps).
