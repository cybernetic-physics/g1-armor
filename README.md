# G1 Armor

**A neoprene protective skin for the Unitree G1 humanoid, derived from the robot's own geometry and
motion — not drawn by hand.**

<p align="center"><img src="results/thickness/thickness_op_4up.png" width="900" alt="Max-allowable foam thickness over the G1 (operating envelope)"></p>
<p align="center"><sub>Maximum foam thickness the robot can wear without losing motion, per surface point:
yellow 1/16", orange 1/8", red 1/4", magenta keep-out (sensors, grips, joint gaps).</sub></p>

## Why

Humanoids fall. A G1 that trips during a teleop session lands on knees, elbows, hips and the corners of its
torso, and the plastic shells scratch, crack and — worse — the exposed joints take the hit. Closed-cell
neoprene sheet (1/16", 1/8", 1/4") is cheap, cuttable with a knife, and forgiving enough to wrap compound
curves. The hard part is not the material; it is knowing **where** foam of a given thickness fits without
the robot binding on itself, and turning a curved patch of robot into a flat shape you can cut.

Every millimetre of foam is a millimetre of joint clearance spent — twice, when both opposing surfaces are
padded. So this project starts from kinematics, not aesthetics:

```
URDF + STL  →  clean outer-envelope shells  →  swept clearance over the robot's motion
            →  max-allowable thickness map  →  panels (setbacks, keep-outs)  →  installed 3-D foam
            →  flattened 1:1 SVG / DXF / PDF templates  →  foam back into MuJoCo  →  range-of-motion check
```

It is also an experiment in **agentic mechanical design**: the whole pipeline was built and driven by an
LLM agent (Claude) working from the robot's files and 364 000 recorded control ticks, with simulation as
the arbiter. Nothing in the design is a guess; every thickness on the map traces back to a measured
clearance at a specific pose.

## What is here (2026-08-28)

| stage | status | output |
|---|---|---|
| Inventory: links, meshes, joints, limits, roles, reference renders | done | `results/baseline/` |
| Outer-envelope shells (rolling-ball voxel envelope per link) | done | `results/shells/` (cached, regenerated) |
| Swept clearance: recorded envelope + limit sweeps + 47 two-joint grids + whole-body poses | done | `results/clearance/` |
| Max-allowable thickness map, exposure, keep-outs; colour renders | done | `results/thickness/` |
| Coverage-first wraps (`wrap.py`): whole-link regions, priority thickness, local skive, seam, mid-surface ARAP, darts, fold lines | done | `results/panels/` |
| ROM validation (per-pose foam-vs-link / foam-vs-foam) + optimisation loop | done — envelope 100 % clear | `results/rom/` |
| Mass/COM, foam URDF + MJCF, renders | done | `results/panels/mass.json`, `results/model/` |
| Fabrication package: nested sheets, SVG/DXF/PDF, tiled Letter/A4 | done | `results/patterns/` |
| Interactive report (viewer, piece browser, sheets, ROM table) | done | `results/g1-armor-report.html` |

Details and numbers: [`docs/first_task_report.md`](docs/first_task_report.md). Method: [`docs/method.md`](docs/method.md).

## What the robot's geometry said

- **The vendor joint limits are not self-collision-free.** 93 / 609 single-joint and 1332 / 5082 two-joint
  limit poses put the *stock* G1 through itself (hip roll ±170°; shoulder roll −80° drives the elbow into
  the torso). "Zero motion loss over the whole limit hypervolume" is therefore undefined. The design targets
  the recorded operating envelope (`t_op`) and reports the theoretical one (`t_all`).
- **Hands are not a kinematic block.** The teleop corpus contains hand-to-chest and hand-to-thigh reaches at
  0–1 mm. Counted naively they erase the chest. Hand/finger proximity is measured separately as soft
  contact; rigid links drive the map.
- **The STLs are not a skin.** They are hollow, sometimes open half-shells, and the chest is four triangles.
  The surface foam actually conforms to is an 8 mm rolling-ball envelope of each link (p95 deviation from
  the STL: 3 mm).
- **Nested joints set their own setbacks.** Knee cap inside thigh, upper arm inside shoulder yaw: 0 mm by
  design; those bands drop out of the map and become the edge setbacks.

Operating-envelope result (cm² of shell surface per class, per side where applicable): shins 25 / 45 / 580,
thighs 42 / 70 / 360, torso 223 / 290 / 307 (rear and flanks 1/4", chest 1/16"–1/8" because of arm swing),
pelvis 25 / 55 / 163, forearms ≈30 / 40 / 30–46, upper arms ≈80 / 33 / 20–25.

## Representative panels

<p align="center"><img src="results/repr/repr_3up.png" width="900" alt="Installed foam on torso, shin and forearm"></p>

| piece | link | t | area | flat bbox | max stretch / compress | class | re-install dev max / mean |
|---|---|---|---|---|---|---|---|
| TF-01a/b | torso front | 3.175 mm | 17 + 17 cm² | 63×46, 61×40 mm | 0.3 / 0.2 %, 0.7 / 0.5 % | zero | 0.45 / 0.2 mm |
| LFA-01a/b | left forearm outer | 3.175 mm | 21 + 9 cm² | 75×48, 34×32 mm | 1.3 %, 5.2 % | minor / moderate | 2.7 / 0.4 mm |
| LKN-01a–j | left shin / knee outer | 6.35 mm | 538 cm² in 10 pieces | up to 291×88 mm | 0.5–3.4 % | zero–moderate | ≤ 5.2 mm (one strip 12.4) |

Flattening is internally consistent: 2D/3D area ratio 1.000, boundary length within 0.7 %, and the flat
piece re-installed on the target surface with 3-D ARAP lands 0.2–1 mm mean from it. The shin is
over-fragmented by the current normal-cluster splitter; seam-aware segmentation is the next step.

Templates for these parts are in `results/repr/patterns/<thickness>/`: per-piece and nested-sheet SVG
(mm), DXF (`$INSUNITS=4`), full-scale PDF, and tiled Letter/A4 PDFs with a cover page and calibration marks.

## Reproduce

```bash
git clone https://github.com/cybernetic-physics/g1-armor && cd g1-armor
make venv                      # uv; python 3.12; mujoco, libigl, trimesh, shapely, ezdxf, reportlab …
make all                       # ≈ 8 min on 16 cores: inventory → clearance → thickness → repr
make full                      # ≈ 15 min: wrap_all → rom → mass + foam models → report
```
`MUJOCO_GL=egl` is used for headless renders. Individual stages: `make clearance`, `make thickness`,
`make repr`. Changing an STL, a thickness, a keep-out box (`config/keepouts.yaml`) or the corpus
(`data/corpus/*.csv`, 29 `q_*` columns in URDF joint order) regenerates everything downstream.

Point `G1ARMOR_CORPUS` at your own recorded joint logs to design for your robot's actual motion.

## Printing templates at 1:1

Print at **100 % / Actual Size** — never "Fit to page". Measure the 50 × 50 mm square on the cover /
full-scale sheet and the 100 mm ticks in the margin of every tiled page. Overlap bands are 12 mm on the
right and bottom; trim to the inner cross line, align the crosses, tape, place on foam, trace, cut.

## Layout

```
g1skin/            pipeline (assets, model/FK, shell, poses, clearance, panels, flatten, patterns, mjcf_edit,
                   thickness_map, repr_parts, inventory)
config/keepouts.yaml   Category-D keep-out boxes in link frames
assets/g1/         Unitree G1 description (URDF + STL)          assets/g1_collision_hulls.json
data/corpus/       recorded joint angles (subsample shipped)
results/           generated: baseline, clearance, thickness, repr (patterns, meshes, renders)
docs/              method, first-task report
```

## License

MIT for the pipeline. Robot description © Unitree Robotics (BSD-3-Clause); see `NOTICE.md`.
