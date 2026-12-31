---
name: codebase-audit
description: Audit existing game code conventions, dependencies and architectural drift without broad edits.
---

Read ../../core/contract.md once per session. Each invocation run python "<plugin-root>/tools/gamekit.py" preflight --project "<game-root>" --skill codebase-audit --brief. Root is two levels up. Add --task <id> for tasks. Load only listed context. BLOCKED or RELOAD_REQUIRED stops dependent work.

Sample representative modules and inspect related call sites. Distinguish baseline issues from new violations. Report file/line, governing rule and concrete consequence. Do not infer whole-repository safety from a sample. Propose bounded remediation tasks.

Use ../../core/workflow.md for task creation and handoff only when needed. Return a short result, findings, checks and remaining blockers.
