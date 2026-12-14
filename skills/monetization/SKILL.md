---
name: monetization
description: Design, audit or integrate ads, IAP and economy flows with sandbox validation, including Gameflix presets for TikTok Mini Games and Android.
---

Read ../../core/contract.md once per session. Before every invocation run `python "<plugin-root>/tools/gamekit.py" preflight --project "<game-root>" --skill monetization`; add `--task <id>` for task work. Plugin-root is two levels above this skill directory. Load only listed context. If preflight is BLOCKED or RELOAD_REQUIRED, do not continue dependent mutations.

Read project monetization policy and existing integration. Cover success, failure, cancellation, timeout, duplicate callback, restore and offline behavior where relevant. Validate server/client responsibility and entitlement consistency. Default to sandbox; production prices, placements and release changes require task authorization.

When applying Gameflix presets to TikTok Mini Games or Android, use [workflow.md](workflow.md) and its preflight-listed resources for genre presets, platform policy and handoff. Follow approved project decisions and verify current platform policy before deployment. Use Interactive mode by default. Explicit `mode: auto` produces and exports the plan. Implement changes only within the user's authorized scope.

Use ../../core/workflow.md for task creation and handoff only when needed. Return a short result, findings, checks and remaining blockers.
