---
name: model-3d
description: Create or edit game meshes, UVs and materials. Reskin 3D characters and environments in single-file Three.js playables, including US-market ads and TikTok Mini Games. Review concepts against real screenshots and renders, then update materials, build the reskin HTML and validate gameplay.
---

Read ../../core/contract.md once per session. Before every invocation run `python "<plugin-root>/tools/gamekit.py" preflight --project "<game-root>" --skill model-3d`; add `--task <id>` for task work. Plugin-root is two levels above this skill directory. Load only listed context. If preflight is BLOCKED or RELOAD_REQUIRED, do not continue dependent mutations.

For a single-file Three.js HTML reskin, follow [workflow.md](workflow.md) and its approval gates. Preserve the source HTML and gameplay, and use approved budgets. Helpers require Node.js 20+, locked dependencies and a Playwright-compatible browser. Run `npm ci` when authorized. Use external image providers only with authorization for the provider and references.

For meshes, read asset rules and the art profile. Use `origami-model` or `voxel-model` for those styles. Set units, pivot, scale and budgets first. Check geometry, normals, UVs, materials, silhouettes and multi-angle previews. Verify engine import where required and report unavailable connections.

Return a short result, findings, checks and remaining blockers.
