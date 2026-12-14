"""Shared IO and a deliberately small JSON Schema subset (Python standard library)."""
import hashlib
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path, PureWindowsPath

ROOT = Path(__file__).resolve().parents[1]
ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$")

def load(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("Duplicate JSON key: " + key)
            result[key] = value
        return result
    def invalid(value):
        raise ValueError("Non-finite JSON number: " + value)
    text = Path(path).read_text(encoding="utf-8-sig")
    return json.loads(text, object_pairs_hook=unique, parse_constant=invalid)

def save(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    name = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n",
                                         dir=path.parent, delete=False) as stream:
            name = stream.name
            json.dump(value, stream, ensure_ascii=False, indent=2, allow_nan=False)
            stream.write("\n")
        os.replace(name, path)
    finally:
        if name and Path(name).exists():
            Path(name).unlink()

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def contained(base, relative):
    if not isinstance(relative, str) or not relative:
        raise ValueError("Expected a nonempty relative path")
    win = PureWindowsPath(relative)
    if Path(relative).is_absolute() or win.drive or win.root or "\\" in relative:
        raise ValueError("Use a project-relative path with forward slashes")
    base = Path(base).resolve()
    target = (base / relative).resolve()
    if target == base or base not in target.parents:
        raise ValueError("Path escapes its root: " + relative)
    return target

def task_dir(project, task):
    if not ID.fullmatch(task):
        raise ValueError("Invalid task ID")
    return Path(project).resolve() / ".gamekit" / "tasks" / task

def git(project, *args):
    return subprocess.run(["git", "-C", str(project), *args],
                          capture_output=True, text=True, timeout=15)

def revision(project):
    try:
        result = git(project, "rev-parse", "--show-toplevel")
        if result.returncode or Path(result.stdout.strip()).resolve() != Path(project).resolve():
            return None
        result = git(project, "rev-parse", "HEAD")
        return result.stdout.strip() if result.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired):
        return None

def plugin_files(folder):
    ignored_dirs = {".git", ".gamekit", "__pycache__", "node_modules", ".library-cache"}
    local_config = ROOT / "skills" / "pro-team-3d-reskin" / "config.local.json"
    for current, dirs, files in os.walk(folder):
        dirs[:] = [name for name in dirs if name not in ignored_dirs]
        for name in files:
            path = Path(current) / name
            if path != local_config and path.suffix != ".pyc" and path.is_file():
                yield path


def source_digest():
    paths = [ROOT / "gamekit.json"]
    for folder in ("core", "skills", "tools", "profiles", "templates", "adapters"):
        paths.extend(plugin_files(ROOT / folder))
    result = hashlib.sha256()
    for path in sorted(paths):
        result.update(path.relative_to(ROOT).as_posix().encode())
        result.update(path.read_bytes())
    return result.hexdigest()

def config_digest(project):
    result = hashlib.sha256()
    for path in sorted((Path(project) / ".gamekit").glob("*.json")):
        result.update(path.name.encode())
        result.update(path.read_bytes())
    return result.hexdigest()

def schema_errors(value, schema, path="$"):
    """Only the keywords used in core/schemas; not a general JSON Schema engine."""
    errors = []
    kind = schema.get("type")
    valid = {
        "object": isinstance(value, dict),
        "array": isinstance(value, list),
        "string": isinstance(value, str),
        "integer": isinstance(value, int) and not isinstance(value, bool),
        "number": isinstance(value, (int, float)) and not isinstance(value, bool),
        "boolean": isinstance(value, bool),
        "null": value is None,
    }
    if kind and not any(valid.get(k, False) for k in ([kind] if isinstance(kind, str) else kind)):
        return [path + ": expected " + str(kind)]
    if "enum" in schema and value not in schema["enum"]:
        errors.append(path + ": invalid enum")
    if isinstance(value, dict):
        props = schema.get("properties", {})
        for key in schema.get("required", []):
            if key not in value:
                errors.append(path + "." + key + ": required")
        for key, child in value.items():
            if key in props:
                errors.extend(schema_errors(child, props[key], path + "." + key))
            elif schema.get("additionalProperties") is False:
                errors.append(path + "." + key + ": unknown field")
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            errors.append(path + ": too few items")
        for index, child in enumerate(value):
            errors.extend(schema_errors(child, schema.get("items", {}), path + "[" + str(index) + "]"))
    if isinstance(value, str):
        if len(value) < schema.get("minLength", 0):
            errors.append(path + ": too short")
        if "pattern" in schema and not re.fullmatch(schema["pattern"], value):
            errors.append(path + ": pattern mismatch")
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if "minimum" in schema and value < schema["minimum"]:
            errors.append(path + ": below minimum")
        if "maximum" in schema and value > schema["maximum"]:
            errors.append(path + ": above maximum")
    return errors

def validate(value, name):
    errors = schema_errors(value, load(ROOT / "core" / "schemas" / (name + ".json")))
    if errors:
        raise ValueError("; ".join(errors[:12]))
