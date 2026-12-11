"""Metadata-only version checks. Installation is delegated to auto_update.py."""
import json
import re
import time
import urllib.error
import urllib.request

from common import load, save

SEMVER = re.compile(r"^v?(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")
REPO = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")

def version(value):
    found = SEMVER.fullmatch(value) if isinstance(value, str) else None
    if not found:
        raise ValueError("Expected stable semantic version")
    return tuple(map(int, found.groups()))

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError("Release API redirects are not accepted; configure the canonical repository")

def fetch(url, timeout):
    request = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json", "User-Agent": "GameKit-update-check/0.1"})
    with urllib.request.build_opener(NoRedirect).open(request, timeout=timeout) as response:
        raw = response.read(65537)
        if len(raw) > 65536:
            raise ValueError("Release response exceeds 64 KiB")
        return json.loads(raw)

def check(metadata, cache_dir, force=False, offline=False, now=None, fetcher=None):
    settings = metadata["update"]
    current = metadata["version"]
    repo = metadata.get("repository")
    version(current)
    if not settings["enabled"]:
        return {"status": "DISABLED", "current": current}
    if not repo:
        return {"status": "UNCONFIGURED", "current": current}
    if not isinstance(repo, str) or not REPO.fullmatch(repo):
        raise ValueError("repository must be a canonical GitHub owner/repository slug")
    source = settings.get("source", "release")
    cache_path = cache_dir / "update.json"
    now = time.time() if now is None else now
    cached = None
    try:
        item = load(cache_path)
        stamp = item.get("checked_at")
        if (isinstance(item, dict) and item.get("repository") == repo and item.get("source", "release") == source
                and isinstance(stamp, (int, float)) and not isinstance(stamp, bool)
                and 0 <= now - stamp < settings["interval_hours"] * 3600
                and item.get("status") in ("CHECKED", "UNAVAILABLE")
                and (item["status"] != "CHECKED" or SEMVER.fullmatch(str(item.get("latest", ""))))):
            cached = item
    except (OSError, ValueError, AttributeError, TypeError):
        pass
    if offline:
        result = {"status": "OFFLINE", "current": current}
        if cached and cached["status"] == "CHECKED":
            result["latest_cached"] = cached["latest"]
        return result
    if cached and not force:
        result = dict(cached)
        result["cached"] = True
    else:
        try:
            url = ("https://raw.githubusercontent.com/" + repo + "/refs/heads/main/gamekit.json"
                   if source == "main" else "https://api.github.com/repos/" + repo + "/releases/latest")
            remote = (fetcher or fetch)(url, settings["timeout_seconds"])
            if source == "main":
                if remote.get("name") != metadata["name"] or remote.get("repository") != repo:
                    raise ValueError("Remote package identity mismatch")
                latest = remote["version"]
            else:
                if remote.get("draft") or remote.get("prerelease"):
                    raise ValueError("Expected a published stable release")
                latest = remote["tag_name"]
            version(latest)
            result = {"status": "CHECKED", "repository": repo, "source": source, "latest": latest,
                      "checked_at": now, "cached": False}
        except (OSError, ValueError, KeyError, TypeError, AttributeError, urllib.error.URLError):
            result = {"status": "UNAVAILABLE", "repository": repo, "source": source,
                      "checked_at": now, "cached": False}
        try:
            save(cache_path, result)
        except OSError:
            result["cache_writable"] = False
    result["current"] = current
    if result["status"] == "CHECKED":
        result["status"] = "UPDATE_AVAILABLE" if version(result["latest"]) > version(current) else "CURRENT"
        if result["status"] == "UPDATE_AVAILABLE":
            result["action"] = "auto_install_when_idle" if settings["auto_install"] else "notify_only"
    return result
