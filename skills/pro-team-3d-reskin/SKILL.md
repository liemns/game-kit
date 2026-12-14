---
name: pro-team-3d-reskin
description: Reskin the 3D characters and environment of a single-file three.js game (HTML build) for the US market (playable ads and TikTok Mini Games) by recolouring them to a new theme that fits the game's title, keeping the models and gameplay. Picks library skins, generates concept art by editing real screenshots and renders for approval, then recolours characters and environment, builds reskin_vN_<file>.html and QA-checks it. Use when the user asks to reskin a game, change its characters/environment/theme/colours ("reskin game", "đổi nhân vật và môi trường", "reskin nhân vật 3D", "đổi màu theo thị trường US"). Also use it to create or edit game meshes, UVs and materials.
---

Read ../../core/contract.md once per session. Before every invocation run `python "<plugin-root>/tools/gamekit.py" preflight --project "<game-root>" --skill pro-team-3d-reskin`; add `--task <id>` for task work. Plugin-root is two levels above this skill directory. Load only listed context. If preflight is BLOCKED or RELOAD_REQUIRED, do not continue dependent mutations.

For a single-file Three.js HTML reskin, follow [workflow.md](workflow.md) and its approval gates. Helpers need Node.js 20+; run `npm ci` in this skill folder once.

For meshes, read asset rules and the art profile; delegate origami or voxel assets to `origami-model` or `voxel-model`. Set units, pivot and budgets first; check normals, UVs and multi-angle previews. Never claim an unavailable Blender/engine connection.

Return a short result, findings, checks and remaining blockers.
