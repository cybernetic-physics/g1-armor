# Third-party content

- `assets/g1/` — Unitree G1 robot description (URDF + STL meshes), © Unitree Robotics, BSD-3-Clause,
  taken from [unitreerobotics/xr_teleoperate](https://github.com/unitreerobotics/xr_teleoperate) `assets/g1`
  (identical to `unitree_ros/robots/g1_description`). Meshes not referenced by `g1_body29_hand14.urdf` were removed.
- `assets/g1_collision_hulls.json` — convex-piece decomposition of the G1 links produced by the `dredd-guard`
  self-collision guard (Cybernetic Physics, MIT). Used only to reject sample poses in which the stock robot
  self-penetrates.
- `data/corpus/sonic_q_subsample.csv` — 6 066 joint-angle samples (1-in-60) recorded from a G1 running NVIDIA
  GR00T SONIC whole-body control under Apple Vision Pro teleoperation, 2026-08-25/27. Joint angles only.
