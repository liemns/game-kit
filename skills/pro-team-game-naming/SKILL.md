---
name: pro-team-game-naming
description: Generate English game titles from theme and mechanics, or check proposed titles for App Store and Google Play clashes. Use for đặt tên game or check tên game có trùng không.
---

Before every invocation run `python "<plugin-root>/tools/gamekit.py" preflight --project "<game-root>" --skill pro-team-game-naming`; add `--task <id>` when applicable. The plugin root is two levels above this skill. Read `../../core/contract.md` once per session and use only the context and skill resources listed by preflight. Respect BLOCKED and RELOAD_REQUIRED for dependent work.

Use [workflow.md](workflow.md) for generation and check-only modes. Reply in Vietnamese. For store checks, use the bundled checker and its web fallback. The Google Play helper is optional and declared in `requirements.txt`. Report unchecked stores and distinguish store search from trademark clearance.
