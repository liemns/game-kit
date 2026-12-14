---
name: origami-model
description: Author flat-shaded origami papercraft 3D models in Blender with cardstock textures, disjoint hero UVs, and GLB QA.
---

Read ../../core/contract.md once per session. Before every invocation run `python "<plugin-root>/tools/gamekit.py" preflight --project "<game-root>" --skill origami-model`; add `--task <id>` for task work. Plugin-root is two levels above this skill directory. Load only listed context. If preflight is BLOCKED or RELOAD_REQUIRED, do not continue dependent mutations.

Before modeling, read references/style-spec.md and ../../profiles/art/origami-papercraft.json, inspect the matching visual references in references/images/ (`ref-origami-cute-rabbit.png`, `ref-origami-cute-crab.png`, `ref-origami-boss-dragon.png`, `ref-origami-uv-texture.png`), and read the closest gold-standard example in references/examples/.

Run Blender 5.x headless CLI (`blender -b --factory-startup --python-exit-code 1 -P <script.py>`) importing `scripts/origami_kit.py`. Build watertight, flat-shaded shells via `add_lofted_rings` and `add_faceted_shell` (never Subdivision Surface or smooth spheres). Paint details with `PaperTextureCanvas` and disjoint hero UVs (`project_hero_and_pack_rest`). Verify the GLB with `export_and_verify_glb`, render a 4-angle sheet plus wireframe, and visually compare your rendered sheet against `references/images/` — iterate until silhouette, facets, and proportions match. Do not claim Blender/engine verification unless executed.

Use ../../core/workflow.md for task creation and handoff only when needed. Return a short result, metrics, renders, checks, and remaining blockers.
