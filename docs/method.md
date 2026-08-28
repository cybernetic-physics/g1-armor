# Method
1. **Geometry extraction** (`assets.py`, `model.py`): URDF parsed for links/joints/limits/visual origins;
   MuJoCo compiles the URDF (absolute meshdir injected) and provides FK; fixed-joint links merged by the
   loader are resolved through their URDF origins.
2. **Outer envelope shells** (`shell.py`): each visual STL is rasterised at 2 mm, pin-holes closed, the
   exterior is flood-filled and then opened with an 8 mm rolling ball (openings < 16 mm are bridged — what a
   foam sheet does anyway), marching cubes, Taubin smoothing, vertices snapped back onto the STL where within
   4 mm, qslim to ~12 faces/cm². Result: watertight genus≈0 surfaces (torso p95 deviation 3 mm, p50 0.1 mm).
   All panel work happens on these shells; distances are still measured on the raw STLs.
3. **Swept clearance** (`clearance.py`, `poses.py`): probe points (2/cm²) on every candidate link, dense
   target clouds (8/cm²) + kd-trees on every link. Pose sets: `corpus` (6066 ticks subsampled from 364k),
   `sweep` (each joint over its vendor limit, 21 steps, others at the recorded stance = corpus median),
   `grid` (11×11 over 47 joint pairs: chain-adjacent, waist, cross-chain), `canon` (20 whole-body poses).
   A pose is rejected if the **stock** robot self-penetrates > 8 mm (guard hull pieces, pairs ≥3 joints apart,
   fingers excluded). Per probe: min distance over poses to rigid links (`d`) and, separately, to the
   hands/fingers (`dh`). Cut-off 40 mm.
4. **Thickness map** (`thickness_map.py`, `panels.py`): per shell face, local minimum clearance within a 5 mm
   ball; allowed thickness = (d − 2 mm alignment − 2 mm sampling)/2 (both opposing surfaces padded),
   quantised to {0, 1.5875, 3.175, 6.35}; zeroed on non-exposed faces (self-ray hit < 60 mm or another rigid
   link inside a 20 mm/60° cone) and inside keep-out boxes (`config/keepouts.yaml`). Two maps: `t_all`
   (vendor limits incl. pair grids) and `t_op` (recorded envelope + canonical poses).
5. **Panels** (`panels.py`): mask = t_map ≥ t ∧ ROI, regularised by metric morphology (close 6 mm, open 4 mm,
   fill holes < 12 cm², drop < 6 cm²), largest component, edge setback (erode by `setback`), outline
   Laplacian-smoothed on the shell. Installed foam solid = patch offset along vertex normals by t.
6. **Flattening** (`flatten.py`): LSCM (Tutte fallback) → 2-D ARAP (30 it). Per-face singular values of the
   3D→2D Jacobian give max stretch/compression, RMS log-stretch, angular distortion, edge elongation.
   Classes: zero < 1 %, minor < 4 %, moderate < 10 %, excessive. Pieces above `MAX_STRETCH = 6 %` are
   bisected by 2-means on face normals and re-flattened (≤ 4 levels). Consistency check: the flat piece is
   re-installed with 3-D ARAP (rest = flat, ≤ 12 pinned points) and the deviation from the target surface is
   reported (`refit_dev_*`), plus boundary-length ratio 2D/3D.
7. **Templates** (`patterns.py`): outlines de-spiked (±2 mm buffer), simplified 0.15 mm. SVG width/height in
   mm with a mm viewBox; DXF `$INSUNITS=4` with one CUT layer per thickness, HOLES, LABELS, CALIBRATION;
   full-scale PDF; tiled Letter/A4 PDFs with a cover page (instructions + 50 mm square), 12 mm overlap,
   corner/overlap crosses, row/col index and 100 mm margin ticks on every page. Rectangle nesting (rectpack,
   rotation, 6 mm gap, 8 mm sheet edge) into 304.8 × 1498.6 mm sheets, per thickness.
8. **Simulation model** (`mjcf_edit.py`): stock MJCF written by MuJoCo from the URDF; foam solids injected as
   named mesh geoms on their link's body (fixed-link transforms folded in); visual group 2/3, collision
   optional.

