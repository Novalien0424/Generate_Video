"""Keep the Codex startup catalog small and its specialist routes usable."""

import json
import os
from pathlib import Path
import re
import subprocess
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[3]
SKILLS = ROOT / ".agents/skills"
PAGES = {p.parent.name: p for p in SKILLS.glob("*/SKILL.md")}
STARTUP = {"hyperframes", "speak-human-tw", "video-doctor", "video-pipeline", "vortex-operations"}


class SkillContext(unittest.TestCase):
    def test_implicit_invocation(self):
        self.assertTrue(STARTUP <= PAGES.keys())
        for name, page in PAGES.items():
            with self.subTest(skill=name):
                metadata = page.parent / "agents/openai.yaml"
                config = yaml.safe_load(metadata.read_text()) if metadata.exists() else {}
                implicit = config.get("policy", {}).get("allow_implicit_invocation", True)
                self.assertIs(implicit, name in STARTUP)

    def test_specialists_are_linked_from_startup_skills(self):
        linked = set()
        for name in STARTUP:
            page = PAGES[name]
            for link in re.findall(r"\]\(([^)#\s]+/SKILL\.md)(?:#[^)]*)?\)", page.read_text()):
                linked.add((page.parent / link).resolve())
        for name in PAGES.keys() - STARTUP:
            with self.subTest(skill=name):
                self.assertIn(PAGES[name], linked)

    @unittest.skipUnless(os.environ.get("CHECK_CODEX_PROMPT") == "1", "opt-in local Codex CLI check")
    def test_rendered_startup_catalog(self):
        # Keep user instructions, other plugins and the raw prompt out of test output.
        result = subprocess.run(
            ["codex", "debug", "prompt-input"], cwd=ROOT, text=True,
            capture_output=True, check=True, timeout=60,
        )
        messages = [part.get("text", "") for item in json.loads(result.stdout)
                    for part in item.get("content", [])]
        catalog = next((text for text in messages if text.startswith("<skills_instructions>")), "")
        roots = dict(re.findall(r"^- `(r\d+)` = `([^`]+)`", catalog, re.M))
        visible = []
        for line in catalog.splitlines():
            match = re.search(r"\(file: (.+/SKILL\.md)\)$", line)
            if match:
                prefix, rest = match[1].split("/", 1)
                path = Path(roots[prefix]) / rest if prefix in roots else Path(match[1])
                if path.parent.parent == SKILLS:
                    visible.append(path.parent.name)
        self.assertCountEqual(visible, STARTUP)
        for name, page in PAGES.items():
            body = page.read_text().split("\n---\n", 1)[1].strip()
            self.assertFalse(any(body in message for message in messages), f"{name} preloaded")


if __name__ == "__main__":
    unittest.main()
