# GameKit

Use only the GameKit skill relevant to the user's task. Before each skill invocation run its preflight command. Load `core/contract.md` once per session, then only files listed by preflight. All agent hosts share these sources. Do not load the entire skill library or change the project's policies implicitly. Tool availability and host permissions take precedence; missing capabilities must be reported.

For maintaining GameKit: Python 3.10+, standard library only. Run `python -m unittest discover -s tests -v` and `python tools/gamekit.py validate-plugin`. Do not install external auditors, publish, or modify user-global agent configuration as part of scaffold maintenance.
