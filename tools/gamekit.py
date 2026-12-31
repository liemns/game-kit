#!/usr/bin/env python3
"""GameKit scaffold CLI. Python 3.10+, no third-party dependencies."""
import argparse
import fnmatch
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from common import (ROOT, config_digest, contained, digest, git, load, plugin_files, revision,
                    save, source_digest, task_dir, validate)
from update import check, version
from auto_update import apply as apply_update
import context_ui

def metadata():
    data = load(ROOT / "gamekit.json")
    validate(data, "metadata")
    return data

def init_project(args):
    project = args.project.resolve()
    project.mkdir(parents=True, exist_ok=True)
    created = []
    for template in sorted((ROOT / "templates" / "project").glob("*.json")):
        target = project / ".gamekit" / template.name
        if not target.exists():
            save(target, load(template))
            created.append(template.name)
    ignore = project / ".gamekit" / ".gitignore"
    if not ignore.exists():
        ignore.write_text("cache/\ntasks/\n", encoding="utf-8")
    return {"status": "CREATED" if created else "UNCHANGED", "files": created,
            "next": "Fill real project facts, approval decisions and authorized check argv. Commit config before task baseline."}

def project_errors(project):
    errors = []
    for template in sorted((ROOT / "templates" / "project").glob("*.json")):
        try:
            validate(load(project / ".gamekit" / template.name), template.stem)
        except (OSError, ValueError) as exc:
            errors.append(template.name + ": " + str(exc))
    return errors

def init_task(args):
    project = args.project.resolve()
    errors = project_errors(project)
    if errors:
        raise ValueError("; ".join(errors))
    routes = load(ROOT / "core" / "skills.json")
    if args.skill not in routes:
        raise ValueError("Unknown skill")
    folder = task_dir(project, args.task)
    if folder.exists():
        raise ValueError("Task exists; create a new ID or explicitly design a migration")
    for pattern in args.allow:
        if pattern.startswith("/") or "\\" in pattern or ":" in pattern or ".." in pattern.split("/"):
            raise ValueError("Allowed globs must be relative, forward slash paths without '..'")
    brief = load(ROOT / "templates" / "task" / "brief.json")
    brief.update(id=args.task, skill=args.skill, goal=args.goal)
    brief["scope"]["allowed"] = args.allow
    handoff = load(ROOT / "templates" / "task" / "handoff.json")
    handoff["task_id"] = args.task
    lock = {"plugin_version": metadata()["version"], "plugin_digest": source_digest(),
            "config_digest": config_digest(project), "baseline_revision": revision(project)}
    save(folder / "brief.json", brief)
    save(folder / "handoff.json", handoff)
    save(folder / "lock.json", lock)
    (folder / "evidence").mkdir()
    return {"status": "CREATED", "task": args.task,
            "next": "Define acceptance criteria with unique IDs before implementation; initial handoff is NOT complete."}

def lock_errors(project, task, require_sealed=True):
    lock = load(task_dir(project, task) / "lock.json")
    errors = []
    if require_sealed and lock.get("brief_digest") != digest(task_dir(project, task) / "brief.json"):
        errors.append("Task brief is unsealed or changed; seal the agreed brief before work, or start a new task")
    if lock.get("plugin_version") != metadata()["version"] or lock.get("plugin_digest") != source_digest():
        errors.append("GameKit source changed during task; restore pinned source or explicitly migrate into a new task")
    if lock.get("config_digest") != config_digest(project):
        errors.append("Project configuration changed; review and start a new task baseline")
    return errors

def seal_task(args):
    project = args.project.resolve()
    folder = task_dir(project, args.task)
    errors = lock_errors(project, args.task, require_sealed=False)
    if errors:
        raise ValueError("; ".join(errors))
    lock = load(folder / "lock.json")
    if lock.get("brief_digest"):
        raise ValueError("Task already sealed; do not change accepted requirements in place")
    brief = load(folder / "brief.json")
    validate(brief, "brief")
    ids = [item["id"] for item in brief["acceptance"]]
    if brief["id"] != args.task or len(ids) != len(set(ids)):
        raise ValueError("Task ID mismatch or duplicate acceptance IDs")
    lock["brief_digest"] = digest(folder / "brief.json")
    save(folder / "lock.json", lock)
    return {"status": "SEALED", "task": args.task,
            "note": "Records agreed requirements, not independent proof of human approval."}

def preflight(args):
    data = metadata()
    routes = load(ROOT / "core" / "skills.json")
    if args.skill not in routes:
        raise ValueError("Unknown skill")
    project = args.project.resolve()
    errors = project_errors(project)
    if args.task:
        errors.extend(lock_errors(project, args.task))
        brief = load(task_dir(project, args.task) / "brief.json")
        validate(brief, "brief")
    project_files = []
    resources = []
    for name in routes[args.skill]:
        if name.startswith("profiles/"):
            profile = contained(ROOT / "profiles", name.removeprefix("profiles/"))
            if profile.is_file():
                resources.append(profile)
            else:
                errors.append("Missing bundled skill profile: " + name)
        else:
            project_files.append(name)
    context = [".gamekit/" + name for name in project_files]
    proposal = []
    for name in project_files:
        path = project / ".gamekit" / name
        if path.exists():
            value = load(path)
            if value.get("approval") == "proposal":
                proposal.append(name)
    if args.task:
        context.extend([".gamekit/tasks/" + args.task + "/brief.json",
                        ".gamekit/tasks/" + args.task + "/handoff.json"])
    update = check(data, project / ".gamekit" / "cache", offline=args.offline)
    if not errors and not args.offline:
        update = apply_update(data, update, project, project / ".gamekit" / "cache", task=args.task)
    reload_needed = update.get("install_status") == "UPDATED_RELOAD_REQUIRED"
    result = {"status": "BLOCKED" if errors else ("RELOAD_REQUIRED" if reload_needed else "READY"), "skill": args.skill,
              "version": data["version"], "context": context,
              "unapproved_profiles": proposal,
              "update": update,
              "errors": errors, "note": "READY means structurally valid; resolve relevant unapproved decisions before dependent edits."}
    skill_root = ROOT / "skills" / args.skill
    for name in ("workflow.md", "package.json", "package-lock.json", "requirements.txt"):
        file = skill_root / name
        if file.is_file():
            resources.append(file)
    for folder in ("assets", "references", "scripts"):
        resources.extend(plugin_files(skill_root / folder))
    if resources:
        result["skill_resources"] = sorted(path.relative_to(ROOT).as_posix() for path in resources)
    return context_ui.focus(args, result, project)

def run_checks(args):
    project = args.project.resolve()
    errors = lock_errors(project, args.task)
    if errors:
        raise ValueError("; ".join(errors))
    config = load(project / ".gamekit" / "checks.json")
    validate(config, "checks")
    ids = [entry["id"] for entry in config["checks"]]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate configured check IDs")
    selected = [entry for entry in config["checks"] if entry["id"] in args.check]
    if set(args.check) - {entry["id"] for entry in selected}:
        raise ValueError("Unknown check ID")
    result = []
    folder = task_dir(project, args.task)
    for item in selected:
        argv = item["argv"]
        # .bat/.cmd can implicitly invoke a shell on Windows; do not allow them.
        if Path(argv[0]).suffix.lower() in (".cmd", ".bat") or Path(argv[0]).stem.lower() in (
                "cmd", "powershell", "pwsh", "bash", "sh", "zsh"):
            raise ValueError("Configure a direct executable, not a shell or batch command")
        logfile = folder / "evidence" / (item["id"] + ".log")
        logfile.parent.mkdir(exist_ok=True)
        try:
            with tempfile.TemporaryFile() as output:
                process = subprocess.Popen(argv, cwd=project, stdout=output, stderr=subprocess.STDOUT,
                                           shell=False)
                try:
                    returncode = process.wait(timeout=item["timeout_seconds"])
                    status = "PASS" if returncode == 0 else "FAIL"
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
                    status, returncode = "BLOCKED", None
                output.seek(0, 2)
                size = output.tell()
                output.seek(max(0, size - 262144))
                raw = output.read(262144)
            logfile.write_bytes(raw)
            entry = {"id": item["id"], "status": status, "exit_code": returncode,
                     "log": logfile.relative_to(folder).as_posix(),
                     "sha256": digest(logfile), "truncated": size > len(raw)}
            if status != "PASS":
                entry["tail"] = raw[-1000:].decode("utf-8", errors="replace")
        except OSError as exc:
            entry = {"id": item["id"], "status": "BLOCKED", "reason": str(exc)}
        result.append(entry)
    head = revision(project)
    merged = {}
    try:
        previous = load(folder / "checks-result.json")
        if previous.get("revision") == head:
            merged.update({item["id"]: item for item in previous["checks"]})
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        pass
    merged.update({item["id"]: item for item in result})
    save(folder / "checks-result.json", {"revision": head, "checks": list(merged.values())})
    return {"status": "PASS" if all(x["status"] == "PASS" for x in result) else "FAIL", "checks": result}

def verify_task(args):
    project = args.project.resolve()
    folder = task_dir(project, args.task)
    errors = lock_errors(project, args.task)
    brief, handoff = load(folder / "brief.json"), load(folder / "handoff.json")
    validate(brief, "brief")
    validate(handoff, "handoff")
    if brief["id"] != args.task or handoff["task_id"] != args.task:
        errors.append("Task ID mismatch")
    if brief["acceptance_revision"] != handoff["acceptance_revision"]:
        errors.append("Acceptance revision mismatch")
    expected = [item["id"] for item in brief["acceptance"]]
    actual = [item["id"] for item in handoff["criteria"]]
    if not expected or len(expected) != len(set(expected)):
        errors.append("Define unique acceptance IDs")
    if len(actual) != len(set(actual)) or set(expected) != set(actual):
        errors.append("Handoff must cover exactly the acceptance IDs")
    by_id = {item["id"]: item for item in brief["acceptance"]}
    for item in handoff["criteria"]:
        required = by_id.get(item["id"], {}).get("required", True)
        if required and item["status"] not in ("PASS", "WAIVED", "NOT_APPLICABLE"):
            errors.append(item["id"] + ": required criterion is " + item["status"])
        if item["status"] in ("WAIVED", "NOT_APPLICABLE") and (
                not item.get("reason") or not item.get("approval_ref")):
            errors.append(item["id"] + ": exception needs reason and owner approval reference")
        if item["status"] == "PASS" and not item["evidence"]:
            errors.append(item["id"] + ": PASS requires evidence")
        for evidence in item["evidence"]:
            try:
                path = contained(folder / "evidence", evidence["path"])
                if digest(path) != evidence["sha256"]:
                    errors.append(item["id"] + ": evidence digest mismatch")
            except (OSError, ValueError) as exc:
                errors.append(item["id"] + ": " + str(exc))
    head = revision(project)
    baseline = load(folder / "lock.json").get("baseline_revision")
    if not head or not baseline:
        errors.append("Completion requires a Git project-root baseline and committed revision")
    elif handoff["revision"] != head:
        errors.append("Stale handoff revision")
    else:
        if git(project, "status", "--porcelain", "--untracked-files=normal").stdout.strip():
            errors.append("Working tree changed; commit reviewed work and refresh evidence/revision")
        ancestor = git(project, "merge-base", "--is-ancestor", baseline, head)
        if ancestor.returncode:
            errors.append("Task baseline is not an ancestor of current revision")
        changed = git(project, "diff", "--name-only", baseline, head)
        if changed.returncode:
            errors.append("Cannot compute task diff")
        elif set(changed.stdout.splitlines()) != set(handoff["changed_files"]):
            errors.append("changed_files must match the committed task diff")
    for name in handoff["changed_files"]:
        contained(project, name)
        if (not any(fnmatch.fnmatchcase(name, pat) for pat in brief["scope"]["allowed"])
                or any(fnmatch.fnmatchcase(name, pat) for pat in brief["scope"]["excluded"])):
            errors.append("Out of scope: " + name)
    validation = load(project / ".gamekit" / "validation.json")
    validate(validation, "validation")
    if validation["runtime_required"] and not any(
            by_id.get(item["id"], {}).get("kind") == "runtime" and item["status"] == "PASS"
            for item in handoff["criteria"]):
        errors.append("Project requires a passing runtime criterion")
    required_checks = validation["required_checks"]
    if required_checks:
        try:
            check_result = load(folder / "checks-result.json")
            if check_result["revision"] != head:
                errors.append("Configured checks are stale")
            checks = {entry["id"]: entry for entry in check_result["checks"]}
            for name in required_checks:
                entry = checks.get(name)
                if not entry or entry["status"] != "PASS":
                    errors.append("Required check missing/failed: " + name)
                elif digest(contained(folder, entry["log"])) != entry["sha256"]:
                    errors.append("Check log digest mismatch: " + name)
        except (OSError, ValueError, KeyError, TypeError) as exc:
            errors.append("Required check evidence unavailable: " + str(exc))
    if not errors:
        save(folder / "completion.json", {"status": "VERIFIED", "revision": head,
                                          "brief_digest": digest(folder / "brief.json")})
    return {"status": "FAIL" if errors else "PASS", "task": args.task, "errors": errors,
            "note": "Structural verification only; approval authenticity and evidence quality require owner review."}

def validate_plugin(args):
    errors = []
    data = metadata()
    version(data["version"])
    routes = load(ROOT / "core" / "skills.json")
    found = {path.parent.name for path in (ROOT / "skills").glob("*/SKILL.md")}
    if found != set(routes):
        errors.append("Skill routing does not match skill folders")
    for name in routes:
        for entry in routes[name]:
            if entry.startswith("profiles/") and not contained(
                    ROOT / "profiles", entry.removeprefix("profiles/")).is_file():
                errors.append(name + ": missing bundled profile " + entry)
        path = ROOT / "skills" / name / "SKILL.md"
        text = path.read_text(encoding="utf-8")
        if not text.startswith("---\nname: " + name + "\ndescription: "):
            errors.append(name + ": invalid skill frontmatter")
        if "preflight" not in text:
            errors.append(name + ": missing per-invocation preflight")
        if len(text.split()) > 230:
            errors.append(name + ": exceeds compact entrypoint budget (230 words)")
    for name in (".codex-plugin/plugin.json", ".claude-plugin/plugin.json", "gemini-extension.json"):
        value = load(ROOT / name)
        if value.get("name") != data["name"] or value.get("version") != data["version"]:
            errors.append(name + ": name/version drift")
    for path in (ROOT / "templates" / "project").glob("*.json"):
        try:
            validate(load(path), path.stem)
        except ValueError as exc:
            errors.append(path.name + ": " + str(exc))
    for path in plugin_files(ROOT):
        if path.suffix == ".json":
            load(path)
    return {"status": "FAIL" if errors else "PASS", "skills": len(routes), "errors": errors,
            "host_validation": "separate native validation/smoke tests required"}


def close_task(args):
    folder = task_dir(args.project, args.task)
    if not (folder / "lock.json").is_file() or not args.reason.strip():
        raise ValueError("Existing task and nonempty cancellation reason required")
    save(folder / "completion.json", {"status": "CANCELLED", "reason": args.reason.strip()})
    return {"status": "CANCELLED", "task": args.task}

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("init-project", "init-task", "seal-task", "preflight", "run-checks", "verify-task", "close-task"):
        command = commands.add_parser(name)
        command.add_argument("--project", type=Path, default=Path.cwd())
        if name in ("init-task", "seal-task", "run-checks", "verify-task", "close-task"):
            command.add_argument("--task", required=True)
        elif name == "preflight":
            command.add_argument("--task")
        if name in ("init-task", "preflight"):
            command.add_argument("--skill", required=True)
        if name == "init-task":
            command.add_argument("--goal", required=True)
            command.add_argument("--allow", action="append", required=True)
        if name == "close-task":
            command.add_argument("--reason", required=True)
        if name == "run-checks":
            command.add_argument("--check", action="append", required=True)
        if name == "preflight":
            command.add_argument("--offline", action="store_true")
            command.add_argument("--phase", choices=context_ui.PHASES, action="append")
            command.add_argument("--guide", action="store_true")
            command.add_argument("--brief", action="store_true")
            command.add_argument("--seen")
            command.add_argument("--master", help="Project-relative resolved master, for reading only")
            command.add_argument("--component", action="append")
    commands.add_parser("validate-plugin")
    command = commands.add_parser("update-check")
    command.add_argument("--project", type=Path, default=Path.cwd())
    command.add_argument("--offline", action="store_true")
    command.add_argument("--force", action="store_true")
    command = commands.add_parser("hash")
    command.add_argument("path", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.command == "update-check":
            result = check(metadata(), args.project.resolve() / ".gamekit" / "cache",
                           force=args.force, offline=args.offline)
        elif args.command == "hash":
            result = {"sha256": digest(args.path)}
        else:
            result = globals()[args.command.replace("-", "_")](args)
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as exc:
        result = {"status": "BLOCKED", "error": str(exc)}
    if getattr(args,"brief",False) and result.get("status")=="READY":
        print(context_ui.brief(result))
        return 0
    print(json.dumps(result, ensure_ascii=False, separators=(",", ":"), allow_nan=False))
    return 1 if result.get("status") in ("FAIL", "BLOCKED") else 0

if __name__ == "__main__":
    # Guidance is Vietnamese; the default Windows code page cannot encode it.
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
