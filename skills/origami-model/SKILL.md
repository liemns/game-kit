---
name: origami-model
description: Author flat-shaded origami papercraft 3D models in Blender with cardstock textures, disjoint hero UVs, and GLB QA.
---

Read ../../core/contract.md once per session. Before every invocation run `python "<plugin-root>/tools/gamekit.py" preflight --project "<game-root>" --skill origami-model`; add `--task <id>` for task work. Plugin-root is two levels above this skill directory. Load only listed context. If preflight is BLOCKED or RELOAD_REQUIRED, do not continue dependent mutations.

Read references/style-spec.md and ../../profiles/art/origami-papercraft.json before modeling. Run Blender 5.x headless CLI (`blender -b --factory-startup --python-exit-code 1 -P <script.py>`) and import `scripts/origami_kit.py`.

Build watertight, flat-shaded origami shells via `add_lofted_rings` and `add_faceted_shell` (never Subdivision Surface or smooth spheres). Paint details with `PaperTextureCanvas` and disjoint hero UVs (`project_hero_and_pack_rest`), or vertex colors when textureless. Verify the exported GLB with `export_and_verify_glb` (single mesh, single material, nonmanifold=0, grounded `min_z = 0`, within triangle budget) and render a 4-angle studio sheet plus wireframe (`render_four_angle_sheet`, `render_wireframe`) for visual review. Do not claim Blender or engine verification unless executed.

Use ../../core/workflow.md for task creation and handoff only when needed. Return a short result, metrics, renders, checks, and remaining blockers.
