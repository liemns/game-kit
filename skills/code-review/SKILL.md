---
name: code-review
description: Review changed game code for actionable bugs and project-standard violations.
---

Read ../../core/contract.md once per session. Each invocation run python "<plugin-root>/tools/gamekit.py" preflight --project "<game-root>" --skill code-review --brief. Root is two levels up. Add --task <id> for tasks. Load only listed context. BLOCKED or RELOAD_REQUIRED stops dependent work.

Run/inspect deterministic checks first. Review the diff and necessary callers. Findings need rule, severity, file/line, consequence and evidence. Separate confirmed defects from hypotheses. Do not run multiple external review suites by default. Follow core/auditors.md only when an external auditor is selected.

Use ../../core/workflow.md for task creation and handoff only when needed. Return a short result, findings, checks and remaining blockers.
