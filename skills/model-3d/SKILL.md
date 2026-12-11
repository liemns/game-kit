---
name: model-3d
description: Create or modify game meshes, UVs and materials against asset budgets and art direction.
---

Read ../../core/contract.md once per session. Before every invocation run `python "<plugin-root>/tools/gamekit.py" preflight --project "<game-root>" --skill model-3d`; add `--task <id>` for task work. Plugin-root is two levels above this skill directory. Load only listed context. If preflight is BLOCKED or RELOAD_REQUIRED, do not continue dependent mutations.

Read asset rules and selected art profile. Establish units, pivot, scale and target budgets before modeling. Check geometry, normals, UVs, materials, silhouettes and multi-angle previews. Validate actual engine import where required. Do not claim a Blender/engine connection unless available.

Use ../../core/workflow.md for task creation and handoff only when needed. Return a short result, findings, checks and remaining blockers.
