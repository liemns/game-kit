# Workflow and task handoff
Discover project and capabilities -> preflight -> bounded brief -> implement -> deterministic checks -> targeted review -> runtime/visual checks where applicable -> handoff.
Use `init-project` explicitly to create .gamekit, then fill and approve real decisions. Templates intentionally contain no invented engine, budgets or tool commands.
Use `init-task --task ID --skill NAME --goal TEXT --allow GLOB` after scope is known. Fill brief.json acceptance, then run seal-task to freeze the agreed brief before work; the task lock tracks plugin/config versions, while acceptance_revision tracks approved requirements.
Run `run-checks --task ID --check CHECK_ID` only after inspecting the project's checks.json and confirming its commands are authorized. Commands run without a shell, from project root, with timeout and bounded reported output. Captured logs remain local task evidence.
Fill handoff.json; use `verify-task --task ID` to check structure, evidence digests and Git revision. Use `python tools/gamekit.py hash PATH` for file SHA-256. For projects without Git, provide a repeatable source snapshot mechanism before calling a task complete; the initial scaffold blocks final verification without a Git baseline.
A task can remain BLOCKED while unrelated authorized tasks proceed. Do not add nominal tests just to report coverage.
