---
name: voxel-model
description: Author 0-bevel sharp Crossy/Pokemon-Quest voxel 3D models in Blender with OBB connectivity, NLA animations, and GLB QA.
---

Read ../../core/contract.md once per session. Before every invocation run `python "<plugin-root>/tools/gamekit.py" preflight --project "<game-root>" --skill voxel-model`; add `--task <id>` for task work. Plugin-root is two levels above this skill directory. Load only listed context. If preflight is BLOCKED or RELOAD_REQUIRED, do not continue dependent mutations.

Before modeling, read references/style-spec.md and ../../profiles/art/sharp-voxel.json, inspect the visual reference boards in references/images/ (`ref-voxel-cute-sheet.png`, `ref-voxel-boss-sheet.png`), and read the closest gold-standard example in references/examples/.

Run Blender 5.x headless CLI (`blender -b --factory-startup --python-exit-code 1 -P <script.py>`) importing `scripts/voxel_kit.py`. Author models with `SharpVoxelModel` (0-bevel 12-tri boxes, `#141618` black-only pixel eyes via `eyes()`). Use `build_and_export_voxel` to enforce `z = 0`, uniform scaling, `resolve_coplanar_overlaps`, `check_obb_connectivity`, single `Palette` + `Animal_VertexPalette` material, closed `Idle`/`Move` NLA clips, and 9-phase GLB QA (`<= 1000` tris). Render `render_four_angle_sheet` and visually compare against `references/images/` — iterate until proportions, color-blocking, and detail density match. Do not claim Blender/engine verification unless executed.

Use ../../core/workflow.md for task creation and handoff only when needed. Return a short result, QA report, renders, checks, and remaining blockers.
