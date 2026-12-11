"""Automatic updates through native plugin managers; never overwrite a live package."""
import os
import re
import shutil
import subprocess
import time
from pathlib import Path

from common import ROOT, load, save

SAFE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]*$")

def detect_host(root=ROOT):
    parts = Path(root).as_posix().replace("\\", "/").split("/")
    for marker, host in ((".codex", "codex"), (".claude", "claude")):
        for index, part in enumerate(parts):
            if part == marker and parts[index + 1:index + 3] == ["plugins", "cache"]:
                rest = parts[index + 3:]
                if len(rest) == 3 and rest[1] == "gamekit" and SAFE.fullmatch(rest[0]):
                    return host, rest[0]
    if len(parts) >= 3 and parts[-3:] == [".gemini", "extensions", "gamekit"]:
        return "gemini", None
    return None, None

def active_tasks(project):
    active = []
    for lock in (Path(project) / ".gamekit" / "tasks").glob("*/lock.json"):
        try:
            completion = load(lock.parent / "completion.json")
            if completion.get("status") == "CANCELLED" and completion.get("reason"):
                continue
            if (completion.get("status") == "VERIFIED"
                    and completion.get("brief_digest")
                    and completion["brief_digest"] == load(lock).get("brief_digest")):
                continue
        except (OSError, ValueError, AttributeError):
            pass
        active.append(lock.parent.name)
    return sorted(active)

def executable(name):
    path = shutil.which(name)
    if not path:
        raise OSError(name + " CLI is unavailable")
    if Path(path).suffix.lower() in (".cmd", ".bat"):
        # Execute Gemini's official Node entry directly, never through cmd.exe.
        if name != "gemini":
            raise OSError("A native executable is required for " + name)
        entry = Path(path).parent / "node_modules/@google/gemini-cli/dist/index.js"
        node = shutil.which("node")
        if not node or not entry.is_file():
            raise OSError("Cannot resolve Gemini's Node entry")
        return [node, str(entry)]
    return [path]

def commands(host, marketplace):
    if host in ("codex", "claude") and (not marketplace or not SAFE.fullmatch(marketplace)):
        raise ValueError("Invalid native marketplace name")
    binary = executable(host)
    if host == "codex":
        return [binary + ["plugin", "marketplace", "upgrade", marketplace, "--json"],
                binary + ["plugin", "add", "gamekit@" + marketplace, "--json"]]
    if host == "claude":
        return [binary + ["plugin", "marketplace", "update", marketplace],
                binary + ["plugin", "update", "gamekit@" + marketplace]]
    if host == "gemini":
        return [binary + ["extensions", "update", "gamekit"]]
    raise ValueError("Unsupported host")

def run(argv, project):
    env = dict(os.environ)
    env.update(GAMEKIT_UPDATE_IN_PROGRESS="1", GIT_TERMINAL_PROMPT="0", GCM_INTERACTIVE="never")
    # Discard manager output: no giant transcripts, credentials, or model context.
    return subprocess.run(argv, cwd=project, env=env, stdin=subprocess.DEVNULL,
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                          shell=False, timeout=45).returncode

def installed_version(host, latest):
    candidate = ROOT if host == "gemini" else ROOT.parent / latest.removeprefix("v")
    try:
        package = load(candidate / "gamekit.json")
        return package.get("name") == "gamekit" and package.get("version") == latest.removeprefix("v")
    except (OSError, ValueError, AttributeError):
        return False


def apply(metadata, result, project, cache_dir, task=None, now=None, runner=None):
    result = dict(result)
    if (result["status"] != "UPDATE_AVAILABLE" or not metadata["update"]["auto_install"]
            or os.environ.get("GAMEKIT_AUTO_UPDATE") == "0"
            or os.environ.get("GAMEKIT_UPDATE_IN_PROGRESS") == "1"):
        return result
    pending = active_tasks(project)
    if task or pending:
        result.update(install_status="DEFERRED_ACTIVE_TASK", pending_tasks=pending[:5])
        return result
    host, marketplace = detect_host(ROOT)
    if not host:
        result["install_status"] = "SKIPPED_DEVELOPMENT_COPY"
        return result
    now = time.time() if now is None else now
    attempt_path = cache_dir / "auto-install.json"
    key = [metadata["repository"], result["latest"], str(ROOT)]
    try:
        previous = load(attempt_path)
        age = now - previous["attempted_at"]
        if previous["key"] == key and 0 <= age < 86400:
            result["install_status"] = previous["install_status"]
            result["install_cached"] = True
            return result
    except (OSError, ValueError, KeyError, TypeError):
        pass
    lock = cache_dir / "auto-install.lock"
    acquired = False
    try:
        cache_dir.mkdir(parents=True, exist_ok=True)
        # An interrupted updater must not leave an immortal lock. Native commands
        # each time out at 45s, so a 5-minute empty lock is safely stale.
        if lock.exists() and not lock.is_symlink() and time.time() - lock.stat().st_mtime > 300:
            lock.rmdir()
        lock.mkdir()
        acquired = True
        # Persist before spawning: process interruption does not cause retry storms.
        state = {"key": key, "attempted_at": now, "install_status": "UPDATE_RETRY_LATER"}
        save(attempt_path, state)
        for argv in commands(host, marketplace):
            if (runner or run)(argv, project) != 0:
                break
        else:
            # Host must reload the new package before dependent mutations.
            if installed_version(host, result["latest"]):
                state["install_status"] = "UPDATED_RELOAD_REQUIRED"
        save(attempt_path, state)
        result["install_status"] = state["install_status"]
    except FileExistsError:
        result["install_status"] = "UPDATE_IN_PROGRESS"
    except (OSError, ValueError, subprocess.SubprocessError):
        result["install_status"] = "UPDATE_RETRY_LATER"
    finally:
        if acquired:
            try:
                lock.rmdir()
            except OSError:
                pass
    return result

