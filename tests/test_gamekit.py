import argparse
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import gamekit
from common import ROOT, contained, digest, load, save, schema_errors, task_dir
from update import check, version


class Updates(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.cache = Path(self.temp.name)
        self.meta = copy.deepcopy(gamekit.metadata())
        self.meta["version"] = "0.1.0"  # older than the fake remote release, whatever ships
        self.meta["repository"] = "example/gamekit"
        self.meta["update"]["source"] = "release"
        self.calls = []
    def fetch(self, url, timeout):
        self.calls.append((url, timeout))
        return {"tag_name": "v0.2.0", "draft": False, "prerelease": False}
    def test_repeated_calls_use_cache_and_recalculate_current(self):
        first = check(self.meta, self.cache, now=100000, fetcher=self.fetch)
        second = check(self.meta, self.cache, now=100001, fetcher=self.fetch)
        self.assertEqual(first["status"], "UPDATE_AVAILABLE")
        self.assertTrue(second["cached"])
        self.assertEqual(len(self.calls), 1)
        self.meta["version"] = "0.2.0"
        self.assertEqual(check(self.meta, self.cache, now=100002, fetcher=self.fetch)["status"], "CURRENT")
    def test_expiry_and_force(self):
        check(self.meta, self.cache, now=100000, fetcher=self.fetch)
        check(self.meta, self.cache, now=186400, fetcher=self.fetch)
        check(self.meta, self.cache, now=186401, force=True, fetcher=self.fetch)
        self.assertEqual(len(self.calls), 3)
    def test_offline_never_fetches(self):
        result = check(self.meta, self.cache, offline=True, now=100000, fetcher=self.fetch)
        self.assertEqual(result["status"], "OFFLINE")
        self.assertEqual(self.calls, [])
    def test_failed_requests_are_cached(self):
        def fail(url, timeout):
            self.calls.append(url)
            raise OSError("offline")
        self.assertEqual(check(self.meta, self.cache, now=100000, fetcher=fail)["status"], "UNAVAILABLE")
        self.assertTrue(check(self.meta, self.cache, now=100001, fetcher=fail)["cached"])
        self.assertEqual(len(self.calls), 1)
    def test_unconfigured_has_no_network_or_cache_write(self):
        self.meta["repository"] = None
        self.assertEqual(check(self.meta, self.cache, fetcher=self.fetch)["status"], "UNCONFIGURED")
        self.assertEqual(list(self.cache.iterdir()), [])
    def test_corrupt_cache_recovers(self):
        (self.cache / "update.json").write_text("[]", encoding="utf-8")
        self.assertEqual(check(self.meta, self.cache, now=100000, fetcher=self.fetch)["status"], "UPDATE_AVAILABLE")
    def test_repository_change_invalidates_cache(self):
        check(self.meta, self.cache, now=100000, fetcher=self.fetch)
        self.meta["repository"] = "another/gamekit"
        check(self.meta, self.cache, now=100001, fetcher=self.fetch)
        self.assertEqual(len(self.calls), 2)
    def test_stable_versions_only(self):
        for invalid in ("0.1", "0.1.0-rc.1", "01.2.3", "1.2.3+build"):
            with self.assertRaises(ValueError):
                version(invalid)
        self.assertLess(version("0.9.0"), version("0.10.0"))
    def test_remote_prerelease_is_unavailable(self):
        result = check(self.meta, self.cache, now=100000, fetcher=lambda *_: {
            "tag_name": "v0.3.0", "prerelease": True})
        self.assertEqual(result["status"], "UNAVAILABLE")
    def test_readonly_cache_does_not_block_work(self):
        with patch("update.save", side_effect=PermissionError("read-only")):
            result = check(self.meta, self.cache, now=100000, fetcher=self.fetch)
        self.assertEqual(result["status"], "UPDATE_AVAILABLE")
        self.assertFalse(result["cache_writable"])
    def test_no_remote_artifact_download(self):
        check(self.meta, self.cache, now=100000, fetcher=self.fetch)
        self.assertEqual(self.calls[0][0], "https://api.github.com/repos/example/gamekit/releases/latest")
        self.assertEqual(sorted(p.name for p in self.cache.iterdir()), ["update.json"])


class Tasks(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.project = Path(self.temp.name)
        self.args = argparse.Namespace(project=self.project, task="TASK-1", skill="ui-reskin",
                                       goal="Reskin shop", allow=["src/**"], offline=True)
        gamekit.init_project(self.args)
        self.git("init")
        self.git("config", "user.name", "GameKit Test")
        self.git("config", "user.email", "gamekit-test@example.invalid")
        self.git("config", "core.autocrlf", "false")
        self.git("add", ".")
        self.git("commit", "-m", "baseline")
        gamekit.init_task(self.args)
        self.folder = task_dir(self.project, self.args.task)
        brief = load(self.folder / "brief.json")
        brief["acceptance"] = [{"id": "UI-1", "criterion": "Shop screenshot reviewed",
                                "required": True, "kind": "visual"}]
        save(self.folder / "brief.json", brief)
        gamekit.seal_task(self.args)
    def git(self, *args):
        result = subprocess.run(["git", "-C", str(self.project), *args],
                                capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.strip()
    def finish(self, path="src/shop.txt"):
        target = self.project / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("shop v2", encoding="utf-8")
        self.git("add", ".")
        self.git("commit", "-m", "shop change")
        evidence = self.folder / "evidence" / "review.txt"
        evidence.write_text("Example recorded manual assessment for a fixture", encoding="utf-8")
        handoff = load(self.folder / "handoff.json")
        handoff.update(revision=self.git("rev-parse", "HEAD"), changed_files=[path],
                       criteria=[{"id": "UI-1", "status": "PASS",
                                  "evidence": [{"path": "review.txt", "sha256": digest(evidence)}]}])
        save(self.folder / "handoff.json", handoff)
    def test_valid_handoff_and_compact_preflight(self):
        self.finish()
        self.assertEqual(gamekit.verify_task(self.args)["status"], "PASS")
        result = gamekit.preflight(self.args)
        self.assertEqual(result["status"], "READY")
        self.assertLess(len(json.dumps(result)), 2000)
        self.assertNotIn("monetization.json", " ".join(result["context"]))
    def test_stale_evidence_rejected(self):
        self.finish()
        (self.folder / "evidence" / "review.txt").write_text("changed", encoding="utf-8")
        self.assertEqual(gamekit.verify_task(self.args)["status"], "FAIL")
    def test_dirty_source_rejected(self):
        self.finish()
        (self.project / "src" / "shop.txt").write_text("uncommitted", encoding="utf-8")
        self.assertEqual(gamekit.verify_task(self.args)["status"], "FAIL")
    def test_out_of_scope_diff_rejected(self):
        self.finish("pricing.txt")
        self.assertIn("Out of scope: pricing.txt", gamekit.verify_task(self.args)["errors"])
    def test_false_pass_without_evidence_rejected(self):
        self.finish()
        handoff = load(self.folder / "handoff.json")
        handoff["criteria"][0]["evidence"] = []
        save(self.folder / "handoff.json", handoff)
        self.assertEqual(gamekit.verify_task(self.args)["status"], "FAIL")
    def test_source_update_blocks_task(self):
        with patch("gamekit.source_digest", return_value="different"):
            self.assertEqual(gamekit.preflight(self.args)["status"], "BLOCKED")
    def test_changed_config_blocks_task(self):
        project = load(self.project / ".gamekit" / "project.json")
        project["name"] = "changed"
        save(self.project / ".gamekit" / "project.json", project)
        self.assertEqual(gamekit.preflight(self.args)["status"], "BLOCKED")
    def test_changed_acceptance_blocks_task(self):
        brief = load(self.folder / "brief.json")
        brief["goal"] = "change requirements"
        save(self.folder / "brief.json", brief)
        self.assertEqual(gamekit.preflight(self.args)["status"], "BLOCKED")
    def test_missing_runtime_not_marked_complete(self):
        config = load(self.project / ".gamekit" / "validation.json")
        config["runtime_required"] = True
        save(self.project / ".gamekit" / "validation.json", config)
        self.git("add", ".")
        self.git("commit", "-m", "require runtime")
        self.args.task = "TASK-2"
        gamekit.init_task(self.args)
        self.folder = task_dir(self.project, self.args.task)
        brief = load(self.folder / "brief.json")
        brief["acceptance"] = [{"id": "UI-1", "criterion": "Visual assessment",
                                "required": True, "kind": "visual"}]
        save(self.folder / "brief.json", brief)
        gamekit.seal_task(self.args)
        self.finish()
        result = gamekit.verify_task(self.args)
        self.assertIn("Project requires a passing runtime criterion", result["errors"])
    def test_check_runner_pass_fail_and_timeout(self):
        # Configure before a new lock, never mutate the active task's configuration.
        save(self.project / ".gamekit" / "checks.json", {"checks": [
            {"id": "pass", "argv": [sys.executable, "-c", "print('ok')"], "timeout_seconds": 3},
            {"id": "fail", "argv": [sys.executable, "-c", "raise SystemExit(2)"], "timeout_seconds": 3},
            {"id": "timeout", "argv": [sys.executable, "-c", "import time; time.sleep(5)"], "timeout_seconds": 1}]})
        self.args.task = "TASK-3"
        gamekit.init_task(self.args)
        folder = task_dir(self.project, self.args.task)
        brief = load(folder / "brief.json")
        brief["acceptance"] = [{"id": "C-1", "criterion": "fixture", "required": True, "kind": "code"}]
        save(folder / "brief.json", brief)
        gamekit.seal_task(self.args)
        self.args.check = ["pass", "fail", "timeout"]
        result = gamekit.run_checks(self.args)
        self.assertEqual([entry["status"] for entry in result["checks"]], ["PASS", "FAIL", "BLOCKED"])
        self.args.check = ["pass"]
        gamekit.run_checks(self.args)
        recorded = load(folder / "checks-result.json")
        self.assertEqual({entry["id"] for entry in recorded["checks"]}, {"pass", "fail", "timeout"})

    def test_existing_project_not_overwritten(self):
        result = gamekit.init_project(self.args)
        self.assertEqual(result["status"], "UNCHANGED")
    def test_existing_task_not_overwritten(self):
        with self.assertRaises(ValueError):
            gamekit.init_task(self.args)


class Boundaries(unittest.TestCase):
    def test_path_escape_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            for value in ("../outside", "/absolute", "C:/Windows", "C:relative", "..\\outside", "."):
                with self.assertRaises(ValueError):
                    contained(folder, value)
    def test_schema_rejects_wrong_types_and_extra_fields(self):
        self.assertTrue(schema_errors(True, {"type": "integer"}))
        self.assertTrue(schema_errors({"extra": 1}, {"type": "object", "additionalProperties": False}))
    def test_plugin_layout(self):
        self.assertEqual(gamekit.validate_plugin(None)["status"], "PASS")

    def test_3d_style_skills_and_scripts(self):
        import ast
        routes = load(ROOT / "core" / "skills.json")
        for skill_name in ("origami-model", "voxel-model"):
            self.assertIn(skill_name, routes)
        for profile_name in ("origami-papercraft.json", "sharp-voxel.json"):
            profile = load(ROOT / "profiles" / "art" / profile_name)
            self.assertEqual(profile["status"], "proposal")
        for script_rel in (
            "skills/origami-model/scripts/origami_kit.py",
            "skills/voxel-model/scripts/voxel_kit.py",
            "skills/origami-model/references/examples/origami_rabbit_cute.py",
            "skills/origami-model/references/examples/origami_dragon_boss.py",
            "skills/voxel-model/references/examples/voxel_cute_animals.py",
            "skills/voxel-model/references/examples/voxel_heroic_boss.py",
        ):
            src = (ROOT / script_rel).read_text(encoding="utf-8")
            tree = ast.parse(src, filename=script_rel)
            allowed_third_party = {"bpy", "bmesh", "mathutils", "origami_kit", "voxel_kit"}
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        top = alias.name.split(".")[0]
                        if top not in sys.stdlib_module_names and top not in allowed_third_party:
                            self.fail(f"Unexpected dependency {top} in {script_rel}")
                elif isinstance(node, ast.ImportFrom) and node.module:
                    top = node.module.split(".")[0]
                    if top not in sys.stdlib_module_names and top not in allowed_third_party:
                        self.fail(f"Unexpected dependency {top} in {script_rel}")
        for img_rel in (
            "skills/origami-model/references/images/ref-origami-cute-rabbit.png",
            "skills/origami-model/references/images/ref-origami-cute-crab.png",
            "skills/origami-model/references/images/ref-origami-boss-dragon.png",
            "skills/origami-model/references/images/ref-origami-uv-texture.png",
            "skills/voxel-model/references/images/ref-voxel-cute-sheet.png",
            "skills/voxel-model/references/images/ref-voxel-boss-sheet.png",
        ):
            img_path = ROOT / img_rel
            self.assertTrue(img_path.is_file(), f"Missing reference image {img_rel}")
            self.assertEqual(img_path.read_bytes()[:8], b"\x89PNG\r\n\x1a\n", f"Invalid PNG {img_rel}")
        with tempfile.TemporaryDirectory() as folder:
            proj = Path(folder)
            gamekit.init_project(type("Args", (), {"project": proj})())
            expected_resources = {
                "origami-model": [
                    "profiles/art/origami-papercraft.json",
                    "skills/origami-model/references/examples/origami_dragon_boss.py",
                    "skills/origami-model/references/examples/origami_rabbit_cute.py",
                    "skills/origami-model/references/images/ref-origami-boss-dragon.png",
                    "skills/origami-model/references/images/ref-origami-cute-crab.png",
                    "skills/origami-model/references/images/ref-origami-cute-rabbit.png",
                    "skills/origami-model/references/images/ref-origami-uv-texture.png",
                    "skills/origami-model/references/style-spec.md",
                    "skills/origami-model/scripts/origami_kit.py",
                ],
                "voxel-model": [
                    "profiles/art/sharp-voxel.json",
                    "skills/voxel-model/references/examples/voxel_cute_animals.py",
                    "skills/voxel-model/references/examples/voxel_heroic_boss.py",
                    "skills/voxel-model/references/images/ref-voxel-boss-sheet.png",
                    "skills/voxel-model/references/images/ref-voxel-cute-sheet.png",
                    "skills/voxel-model/references/style-spec.md",
                    "skills/voxel-model/scripts/voxel_kit.py",
                ],
            }
            for skill_name, profile in (
                ("origami-model", "origami-papercraft.json"),
                ("voxel-model", "sharp-voxel.json"),
            ):
                res = gamekit.preflight(type("Args", (), {
                    "project": proj,
                    "skill": skill_name,
                    "task": None,
                    "offline": True,
                })())
                self.assertEqual(res["status"], "READY")
                self.assertEqual(res["skill_resources"], expected_resources[skill_name])
                self.assertNotIn(f".gamekit/profiles/art/{profile}", res["context"])


if __name__ == "__main__":
    unittest.main()
