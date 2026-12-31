import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import gamekit
import context_ui as ui


class ContextUI(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.project = Path(temp.name)
        gamekit.init_project(SimpleNamespace(project=self.project))

    def run_phase(self, *phases, **kwargs):
        return gamekit.preflight(SimpleNamespace(
            project=self.project, task=None, offline=True, skill="ui-reskin",
            phase=list(phases), guide=bool(phases), **kwargs))

    def test_union_preserves_all_documents_and_tools(self):
        old = self.run_phase()
        full = self.run_phase("full")
        self.assertEqual(old["skill_resources"],full["skill_resources"])
        union = set()
        snippets = {}
        for phase in ui.PHASES[:-1]:
            result = self.run_phase(phase)
            union.update(result["skill_resources"])
            for k, text in result["guide"].items():
                snippets.setdefault(k,set()).update(text.splitlines())
            for key in ("status","errors","unapproved_profiles","context","update"):
                self.assertEqual(result[key],old[key])
        self.assertEqual(union,set(old["skill_resources"]))
        for k,text in full["guide"].items():
            self.assertEqual(set(text.splitlines()),snippets[k])

    def test_brief_preserves_guidance_and_status(self):
        plan = self.run_phase("full")
        raw = ui.brief(plan)
        header = json.loads(raw.splitlines()[0])
        for key in ("status","update","context","errors","unapproved_profiles","guideKey"):
            self.assertEqual(header[key],plan[key])
        for k,doc in plan["guide"].items():
            self.assertIn("references/"+k+".md"+chr(10)+doc.rstrip(),raw)
        self.assertIn("scripts/quality_gate.py",header["relativeToSkill"])
        self.assertIn("guide",plan)

    def test_cli_guide_prints_on_legacy_code_page(self):
        for flags in ([], ["--brief"]):
            proc = subprocess.run(
                [sys.executable, str(ROOT / "tools/gamekit.py"), "preflight", "--project", str(self.project),
                 "--skill", "ui-reskin", "--phase", "start", "--guide", "--offline", *flags],
                capture_output=True, env={**os.environ, "PYTHONIOENCODING": "cp1252", "PYTHONUTF8": "0"})
            self.assertEqual(proc.returncode, 0, proc.stderr.decode("utf-8", "replace"))
            self.assertIn('"status":"READY"', proc.stdout.decode("utf-8"))

    def test_start_is_small_and_qa_stays_deep(self):
        start = self.run_phase("start")
        self.assertEqual(set(start["guide"]),{"reference-assets"})
        self.assertIn("skills/ui-reskin/workflow.md",start["skill_resources"])
        qa = self.run_phase("qa")
        self.assertIn("quality_gate.py",qa["guide"]["deep-qa"])
        self.assertIn("layout_guard.py"," ".join(qa["skill_resources"]))
        self.assertIn("verifyGlyphs",qa["guide"]["deep-qa"])
        self.assertIn("TAB01",self.run_phase("tabs")["guide"]["deep-qa"])

    def test_combined_and_reused_guide(self):
        x = self.run_phase("tabs","feedback","qa")
        self.assertEqual(len(x["skill_resources"]),len(set(x["skill_resources"])))
        y = self.run_phase("feedback","qa","tabs",seen=x["guideKey"])
        self.assertTrue(y["guideUnchanged"])
        self.assertNotIn("guide",y)
        self.assertIn("guide",self.run_phase("qa",seen=x["guideKey"]))
        with patch.object(gamekit,"project_errors",return_value=["invalid task"]):
            z = self.run_phase("qa",seen=x["guideKey"])
            self.assertEqual(z["status"],"BLOCKED")
            self.assertNotIn("guideUnchanged",z)

    def test_family_includes_siblings_and_fresh_data(self):
        master = self.project / "master.json"
        for version in [1,2]:
            master.write_text(json.dumps(dict(version=version,components={
                k:{"family":k[0]} for k in ["a1","a2","b1"]})))
            x = self.run_phase("buttons",master="master.json",component=["a1"])
            self.assertEqual(set(x["readOnlyFamilies"]["components"]),{"a1","a2"})
            self.assertEqual(x["readOnlyFamilies"]["version"],version)
        with self.assertRaises(ValueError):
            self.run_phase("tabs",master="../outside",component=["a1"])
        with self.assertRaises(ValueError):
            self.run_phase("tabs",master="master.json",component=["unknown"])

    def test_fallback_on_heading_change(self):
        text = "## new version\nnever drop this"
        self.assertEqual(ui.excerpt(text,ui.DEEP,{"qa"}),text)

    def test_engine_errors_survive_summary(self):
        spec={"id":"root","children":[dict(id=k,width=100,height=50,interactive=True,
              position="absolute") for k in "ab"]}
        payload=dict(spec=spec,view=dict(width=320,height=200))
        out=ui.layout_summary(json.dumps(payload).encode())
        self.assertEqual(out["status"],"BLOCKED")
        self.assertTrue(out["errors"])
        spec["children"].pop()
        self.assertEqual(ui.layout_summary(json.dumps(payload).encode())["status"],"MEASURED")
