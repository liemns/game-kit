---
name: ui-reskin
description: Reskin scoped UI in an existing VGAMES game from Artist references, maintain its design system, verify source and runtime behavior, and prepare real game UI for Artist approval in the UI Preview Gallery. Use when the user asks to reskin or restyle game UI (HUD, popups, buttons, icons, frames, panels, fonts), apply Artist reference images or a UI design system to a game, build or update the UI Preview Gallery, or mentions ui-reskin.
---

Read ../../core/contract.md once per session. Before every invocation run `python "<plugin-root>/tools/gamekit.py" preflight --project "<game-root>" --skill ui-reskin`; add `--task <id>` for task work. Plugin-root is two levels above this skill directory. Load only listed context. If preflight is BLOCKED or RELOAD_REQUIRED, do not continue dependent mutations.

Follow the 8-step process in [workflow.md](workflow.md) and its preflight-listed resources. Its concept gate overrides every step: edit nothing until the user picks one of three concepts, then says "bắt đầu reskin". Keep gameplay, save data, prices, unlocks, rewards, callbacks and interaction flows. Only the Artist's Approve button in the Gallery records durable approval. Report missing source, build, runtime or visual evidence.

Map screen states and design tokens before edits. Preserve purchase logic, analytics and navigation within the approved scope. Check target sizes, text overflow, input, disabled/loading/error states and engine interaction. Record mockup and running-game evidence separately.

Return a short result, findings, checks and remaining blockers.
