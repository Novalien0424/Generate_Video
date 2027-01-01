"""Tests for templates/*.workflow.js: the meta block, the phases, no clock or chance, a named model for every agent,
and (when node is installed) that each file parses. Nothing is run; no agent is started.

    python -m unittest discover -s skills/course-kit/tests -p test_workflow_templates.py
"""
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
TEMPLATES = sorted((KIT / "templates").glob("*.workflow.js"))


class WorkflowTemplates(unittest.TestCase):
    def test_the_film_review_cycle_is_there(self):
        names = {p.name for p in TEMPLATES}
        self.assertLessEqual({f"{n}-film.workflow.js" for n in ("review", "fix", "confirm")}, names)

    def test_starts_with_meta(self):
        for path in TEMPLATES:
            with self.subTest(path.name):
                text = path.read_text(encoding="utf-8")
                self.assertTrue(text.startswith("export const meta = {"))

    def test_phases_are_declared(self):
        for path in TEMPLATES:
            with self.subTest(path.name):
                text = path.read_text(encoding="utf-8")
                meta = text[:text.index("\n}\n")]
                declared = set(re.findall(r"title: '([^']+)'", meta))
                used = set(re.findall(r"\bphase(?:\(|: )'([^']+)'", text))
                self.assertTrue(used)
                self.assertEqual(used, declared)

    def test_no_clock_and_no_chance(self):
        for path in TEMPLATES:
            with self.subTest(path.name):
                text = path.read_text(encoding="utf-8")
                for banned in ("Date.now(", "Math.random(", "new Date()"):
                    self.assertNotIn(banned, text)

    def test_every_agent_names_its_model(self):
        # every agent's options are written on one line that begins its literal with the label; the model stands in that
        # line, or in a role constant spread into it
        for path in TEMPLATES:
            with self.subTest(path.name):
                text = path.read_text(encoding="utf-8")
                roles = set(re.findall(r"^const (\w+) = \{ model: ", text, re.M))
                options = [ln for ln in text.splitlines() if "{ label: " in ln]
                self.assertTrue(options)
                for line in options:
                    named = " model: " in line or roles & set(re.findall(r"\.\.\.(\w+)", line))
                    self.assertTrue(named, line.strip())

    @unittest.skipUnless(shutil.which("node"), "node is not installed")
    def test_parses(self):
        # the Workflow tool runs the file as the body of an async function: it may await and return at the top level
        with tempfile.TemporaryDirectory() as tmp:
            for path in TEMPLATES:
                with self.subTest(path.name):
                    text = path.read_text(encoding="utf-8")
                    js = Path(tmp) / "workflow.js"
                    body = text.replace("export const meta", "const meta", 1)
                    js.write_text("async function run() {" + body + "\n}\n", encoding="utf-8")
                    r = subprocess.run(["node", "--check", str(js)], capture_output=True, text=True)
                    self.assertEqual(r.returncode, 0, r.stderr)


if __name__ == "__main__":
    unittest.main()
