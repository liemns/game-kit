import copy
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import auto_update
import gamekit
from common import load, save
from update import check

class AutomaticUpdates(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.project = Path(self.temp.name)
        self.cache = self.project / ".gamekit/cache"
        self.meta = copy.deepcopy(gamekit.metadata())
        self.new = {"status": "UPDATE_AVAILABLE", "latest": "9.0.0", "current": self.meta["version"]}
        self.calls = []
        self.host = patch("auto_update.detect_host", return_value=("codex", "gamekit-local"))
        self.host.start()
        self.addCleanup(self.host.stop)
        self.planner = patch("auto_update.commands", return_value=[["codex", "refresh"], ["codex", "install"]])
        self.planner.start()
        self.addCleanup(self.planner.stop)
        self.installed = patch("auto_update.installed_version", return_value=True)
        self.installed.start()
        self.addCleanup(self.installed.stop)

    def runner(self, argv, project):
        self.calls.append(argv)
        return 0
    def apply(self, **kwargs):
        return auto_update.apply(self.meta, self.new, self.project, self.cache,
                                 runner=self.runner, now=100000, **kwargs)
    def test_idle_installs_once_then_requires_reload(self):
        first = self.apply()
        self.assertEqual(first["install_status"], "UPDATED_RELOAD_REQUIRED")
        second = self.apply()
        self.assertTrue(second["install_cached"])
        self.assertEqual(len(self.calls), 2)
    def test_pinned_marketplace_or_missing_new_package_never_claims_updated(self):
        with patch("auto_update.installed_version", return_value=False):
            self.assertEqual(self.apply()["install_status"], "UPDATE_RETRY_LATER")

    def test_explicit_task_prevents_install(self):
        self.assertEqual(self.apply(task="TASK-1")["install_status"], "DEFERRED_ACTIVE_TASK")
        self.assertEqual(self.calls, [])
    def test_any_open_project_task_prevents_install(self):
        save(self.project / ".gamekit/tasks/TASK-1/lock.json", {"brief_digest": "abc"})
        self.assertEqual(self.apply()["install_status"], "DEFERRED_ACTIVE_TASK")
        self.assertEqual(self.calls, [])
    def test_verified_and_cancelled_tasks_allow_install(self):
        for task, completion in (
            ("T1", {"status": "VERIFIED", "brief_digest": "abc"}),
            ("T2", {"status": "CANCELLED", "reason": "owner cancelled"})):
            base = self.project / ".gamekit/tasks" / task
            save(base / "lock.json", {"brief_digest": "abc"})
            save(base / "completion.json", completion)
        self.assertEqual(self.apply()["install_status"], "UPDATED_RELOAD_REQUIRED")
    def test_stale_completion_does_not_close_task(self):
        base = self.project / ".gamekit/tasks/T1"
        save(base / "lock.json", {"brief_digest": "new"})
        save(base / "completion.json", {"status": "VERIFIED", "brief_digest": "old"})
        self.assertEqual(self.apply()["install_status"], "DEFERRED_ACTIVE_TASK")
    def test_failed_native_manager_does_not_retry_each_skill(self):
        with patch("auto_update.run", return_value=1) as run:
            first = auto_update.apply(self.meta, self.new, self.project, self.cache, now=100000)
            second = auto_update.apply(self.meta, self.new, self.project, self.cache, now=100001)
        self.assertEqual(first["install_status"], "UPDATE_RETRY_LATER")
        self.assertTrue(second["install_cached"])
        self.assertEqual(run.call_count, 1)
    def test_lock_prevents_concurrent_installs(self):
        (self.cache / "auto-install.lock").mkdir(parents=True)
        self.assertEqual(self.apply()["install_status"], "UPDATE_IN_PROGRESS")
        self.assertEqual(self.calls, [])
    def test_developer_copy_not_overwritten(self):
        with patch("auto_update.detect_host", return_value=(None, None)):
            self.assertEqual(self.apply()["install_status"], "SKIPPED_DEVELOPMENT_COPY")
        self.assertEqual(self.calls, [])
    def test_disable_and_reentrancy_guards(self):
        for flag in ("GAMEKIT_AUTO_UPDATE", "GAMEKIT_UPDATE_IN_PROGRESS"):
            with patch("auto_update.os.environ", {**os.environ, flag: "0" if flag == "GAMEKIT_AUTO_UPDATE" else "1"}):
                self.assertNotIn("install_status", self.apply())
        self.meta["update"]["auto_install"] = False
        self.assertNotIn("install_status", self.apply())
        self.assertEqual(self.calls, [])
    def test_no_network_update_means_no_install(self):
        for status in ("OFFLINE", "UNAVAILABLE", "CURRENT", "DISABLED"):
            self.new["status"] = status
            self.assertNotIn("install_status", self.apply())
        self.assertEqual(self.calls, [])
    def test_main_metadata_identity_is_checked(self):
        for remote in (
            {"name": "different", "repository": self.meta["repository"], "version": "9.0.0"},
            {"name": "gamekit", "repository": "different/repo", "version": "9.0.0"},
            {"name": "gamekit", "repository": self.meta["repository"], "version": "9.0.0-rc.1"}):
            result = check(self.meta, self.cache, force=True, fetcher=lambda *_: remote)
            self.assertEqual(result["status"], "UNAVAILABLE")
    def test_main_check_does_not_need_release(self):
        urls = []
        def fetch(url, timeout):
            urls.append(url)
            return {"name": "gamekit", "repository": self.meta["repository"], "version": "9.0.0"}
        result = check(self.meta, self.cache, fetcher=fetch)
        self.assertEqual(result["status"], "UPDATE_AVAILABLE")
        self.assertEqual(urls, ["https://raw.githubusercontent.com/liemns/game-kit/refs/heads/main/gamekit.json"])
    def test_cache_from_release_source_is_not_reused_for_main(self):
        save(self.cache / "update.json", {"repository": self.meta["repository"], "source": "release",
                                        "status": "CHECKED", "latest": "9.0.0", "checked_at": 100000})
        result = check(self.meta, self.cache, now=100001, fetcher=lambda *_: {
            "name": "gamekit", "repository": self.meta["repository"], "version": self.meta["version"]})
        self.assertFalse(result["cached"])
        self.assertEqual(result["status"], "CURRENT")
    def test_permission_denied_keeps_current_package(self):
        with patch("auto_update.save", side_effect=PermissionError("read-only")):
            self.assertEqual(self.apply()["install_status"], "UPDATE_RETRY_LATER")
        self.assertEqual(self.calls, [])
        self.assertFalse((self.cache / "auto-install.lock").exists())

class HostAdapters(unittest.TestCase):
    def test_detect_native_package_locations(self):
        for path, expected in (
            ("/u/.codex/plugins/cache/gamekit-local/gamekit/0.1.2", ("codex", "gamekit-local")),
            ("/u/.claude/plugins/cache/gamekit-local/gamekit/0.1.2", ("claude", "gamekit-local")),
            ("/u/.gemini/extensions/gamekit", ("gemini", None)),
            ("/workspace/GameKit", (None, None))):
            self.assertEqual(auto_update.detect_host(Path(path)), expected)
    def test_native_command_arguments_are_scoped(self):
        with patch("auto_update.executable", side_effect=lambda name: [name]):
            self.assertEqual(auto_update.commands("codex", "gamekit-local"), [
                ["codex", "plugin", "marketplace", "upgrade", "gamekit-local", "--json"],
                ["codex", "plugin", "add", "gamekit@gamekit-local", "--json"]])
            self.assertEqual(auto_update.commands("claude", "gamekit-local")[-1],
                             ["claude", "plugin", "update", "gamekit@gamekit-local"])
            self.assertEqual(auto_update.commands("gemini", None),
                             [["gemini", "extensions", "update", "gamekit"]])
        with self.assertRaises(ValueError):
            auto_update.commands("codex", "bad;command")

if __name__ == "__main__":
    unittest.main()

