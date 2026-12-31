# Changelog

All notable changes to GameKit are documented in this file.

## [0.2.0] - 2026-12-31

### Added
- `ui-reskin` V4.1: Auto Layout engine (`assets/layout.js`) for DOM and Canvas, with shared button and tab controls.
- Layout Contract and Component Master templates with guard scripts, sprite9 (9-slice) tooling, delta UI review and Standard/Deep quality gates.
- `references/lean-ui.md` and `references/deep-qa.md`, plus unit tests and browser smoke scripts for the new tooling. Component Master checks need the optional `jsonschema` and Pillow packages.

- V4.2 phased context for `ui-reskin`: `preflight --phase ... --guide --brief` returns only the reference sections the current phase needs, `--seen` skips guidance still in context, and `--master`/`--component` preview component families read-only (`tools/context_ui.py`, `core/context-ui.md`). Plain `preflight` still returns the same JSON.

### Changed
- All 17 skills use a shorter preflight preamble with `--brief`.
- GameKit commands always print UTF-8, so Vietnamese guidance no longer fails on default Windows code pages.
- `ui-reskin` workflow steps 5-8 now use the new layout, control and QA tooling. Steps 1-4, including the concept gate, are unchanged.

## [0.1.6]

### Changed
- `ui-reskin` now has a concept gate before any UI change that sets or changes the visual direction: it shows three numbered concepts edited from real screenshots, the user picks one, then confirms "bắt đầu reskin". New references void earlier picks and restart the gate with three variations. The workflow is now 8 steps; chat opens only the concept gate, while Gallery Approve remains the sole durable approval of implemented UI.

## [0.1.5]

### Changed
- Updated the `model-3d` and `ui-reskin` instructions for playable reskin workflows.
- Updated the `model-3d` image generator to support Windows Codex CLI shims and reference paths with spaces.

## [0.1.4] - 2026-12-14

### Added
- Bundled visual reference sheets (`references/images/*.png`) for `origami-model` (minimal cute rabbit, minimal cute crab, predatory boss dragon, cardstock UV texture) and `voxel-model` (4x2 cute animals board, 4x2 heroic bosses board).
- Added runnable gold-standard Blender 5.x example scripts (`references/examples/*.py`) for `origami-model` (`origami_rabbit_cute.py`, `origami_dragon_boss.py`) and `voxel-model` (`voxel_cute_animals.py`, `voxel_heroic_boss.py`).

### Changed
- Updated `origami-model` and `voxel-model` `SKILL.md` and `references/style-spec.md` to require inspecting bundled visual references before modeling and visually comparing rendered 4-angle studio sheets against them.
- Extended `tests/test_gamekit.py` to verify bundled PNG headers, example script syntax/dependencies, and `preflight` `skill_resources`.

## [0.1.3]

### Added
- Added `origami-model` and `voxel-model` skills with reusable Blender 5.x toolkits (`origami_kit.py`, `voxel_kit.py`) and art profiles (`origami-papercraft.json`, `sharp-voxel.json`).
- Improved `model-3d` and GameKit 3D modeling workflows.

## [0.1.2]

### Added
- Added task-aware automatic plugin updates (`tools/auto_update.py`) with 24-hour metadata caching and host CLI adapters.

## [0.1.1]

### Changed
- Branded GameKit with display name and enlarged 3D icon.

## [0.1.0]

### Added
- Initial GameKit scaffold with shared skills, JSON schemas, task/evidence validator, and cached update checks.
