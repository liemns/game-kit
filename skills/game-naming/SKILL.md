---
name: game-naming
description: Generate English game titles from theme and mechanics, or check proposed titles for App Store and Google Play clashes. Use for đặt tên game or check tên game có trùng không.
---

Read ../../core/contract.md once per session. Each invocation run python "<plugin-root>/tools/gamekit.py" preflight --project "<game-root>" --skill game-naming --brief. Root is two levels up. Add --task <id> for tasks. Load only listed context. BLOCKED or RELOAD_REQUIRED stops dependent work.

Use [workflow.md](workflow.md) for generation and check-only modes. Reply in Vietnamese. For store checks, use the bundled checker and its web fallback. The Google Play helper is optional and declared in `requirements.txt`. Report unchecked stores and distinguish store search from trademark clearance.
