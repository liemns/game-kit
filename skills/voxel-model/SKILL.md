---
name: voxel-model
description: Author 0-bevel sharp Crossy/Pokemon-Quest voxel 3D models in Blender with OBB connectivity, NLA animations, and GLB QA.
---

Read ../../core/contract.md once per session. Before every invocation run `python "<plugin-root>/tools/gamekit.py" preflight --project "<game-root>" --skill voxel-model`; add `--task <id>` for task work. Plugin-root is two levels above this skill directory. Load only listed context. If preflight is BLOCKED or RELOAD_REQUIRED, do not continue dependent mutations.

Read references/style-spec.md and ../../profiles/art/sharp-voxel.json before modeling. Run Blender 5.x headless CLI (`blender -b --factory-startup --python-exit-code 1 -P <script.py>`) and import `scripts/voxel_kit.py`.

Author models using `SharpVoxelModel` (0-bevel 12-tri boxes, `#141618` black-only pixel eyes via `eyes()`). Use `build_and_export_voxel` to enforce grounding at `z = 0`, uniform physical scaling, `resolve_coplanar_overlaps` (no z-fighting), `check_obb_connectivity` (1 connected component), single `BYTE_COLOR` `CORNER` `Palette` + `Animal_VertexPalette` material, closed 24 fps `Idle` (1..49) and `Move` (1..41) NLA clips, and independent 9-phase GLB re-import QA (`<= 1000` tris). Render a 4-angle studio sheet (`render_four_angle_sheet`) for visual inspection. Do not claim Blender or engine verification unless executed.

Use ../../core/workflow.md for task creation and handoff only when needed. Return a short result, QA report, renders, checks, and remaining blockers.
