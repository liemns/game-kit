---
name: model-3d
description: Create or modify game meshes, UVs and materials against asset budgets and art direction, or reskin characters and environments in a single-file Three.js playable.
---

Read ../../core/contract.md once per session. Before every invocation run `python "<plugin-root>/tools/gamekit.py" preflight --project "<game-root>" --skill model-3d`; add `--task <id>` for task work. Plugin-root is two levels above this skill directory. Load only listed context. If preflight is BLOCKED or RELOAD_REQUIRED, do not continue dependent mutations.

For a single-file Three.js HTML reskin, use [workflow.md](workflow.md) and its preflight-listed resources for concept review, material and texture changes, HTML build and runtime QA. Preserve the source HTML and gameplay. Use the project's approved budgets. The helpers require Node.js 20+, the dependencies locked in `package-lock.json` and a Playwright-compatible browser. When authorized, run `npm ci` from the skill directory. Use external image providers only with authorization for the provider and references.

For mesh creation or editing, read asset rules and the selected art profile. For origami papercraft or sharp voxel assets, delegate to `origami-model` or `voxel-model` instead. Establish units, pivot, scale and target budgets before modeling. Check geometry, normals, UVs, materials, silhouettes and multi-angle previews. Validate actual engine import where required. Do not claim a Blender/engine connection unless available.

Use ../../core/workflow.md for task creation and handoff only when needed. Return a short result, findings, checks and remaining blockers.
