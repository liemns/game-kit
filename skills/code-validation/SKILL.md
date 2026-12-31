---
name: code-validation
description: Run configured deterministic code checks and report actual results without invented success.
---

Read ../../core/contract.md once per session. Each invocation run python "<plugin-root>/tools/gamekit.py" preflight --project "<game-root>" --skill code-validation --brief. Root is two levels up. Add --task <id> for tasks. Load only listed context. BLOCKED or RELOAD_REQUIRED stops dependent work.

Inspect checks.json before executing commands. Use run-checks for selected authorized check IDs. No shell command strings, silent check suppression or threshold changes. Log failures and distinguish compile, analysis, tests and runtime. Passing configured checks is not complete game QA.

Use ../../core/workflow.md for task creation and handoff only when needed. Return a short result, findings, checks and remaining blockers.
