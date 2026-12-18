"""Project skills must route to real references and matching engine versions."""
import json
from pathlib import Path
import re
import unittest
from urllib.parse import unquote, urlsplit

import yaml

HARNESS = Path(__file__).resolve().parents[1]
ROOT = HARNESS.parents[1]
SKILLS = ROOT / ".agents/skills"
LOCK = json.loads((HARNESS / "engines.lock.json").read_text())


class SkillContract(unittest.TestCase):
    def test_entrypoints(self):
        for page in SKILLS.glob("*/SKILL.md"):
            with self.subTest(skill=page.parent.name):
                front, body = page.read_text().split("\n---\n", 1)
                info = yaml.safe_load(front)
                self.assertEqual(info["name"], page.parent.name)
                self.assertTrue(info["description"].strip() and body.strip())

    def test_local_links(self):
        for page in SKILLS.rglob("*.md"):
            for target in re.findall(r"\]\(([^)\s]+)\)", page.read_text()):
                url = urlsplit(target)
                if url.scheme or not url.path:
                    continue
                dest = (page.parent / unquote(url.path)).resolve()
                with self.subTest(page=page.name, target=target):
                    self.assertTrue(dest.is_relative_to(ROOT))
                    if dest.is_relative_to(ROOT / "skills/vendor"):
                        # Validate the version even on CI hosts without the optional reference cache.
                        bundle = dest.relative_to(ROOT / "skills/vendor").parts[0]
                        self.assertIn(bundle, {f"{k}-{v['version']}" for k, v in LOCK.items()})
                        if not (ROOT / "skills/vendor" / bundle).exists():
                            continue
                    self.assertTrue(dest.exists())

    def test_render_pins(self):
        dependencies = json.loads((HARNESS / "smoke/package.json").read_text())["dependencies"]
        resolved = json.loads((HARNESS / "smoke/package-lock.json").read_text())["packages"]
        for name, spec in LOCK.items():
            self.assertEqual(dependencies[name], spec["version"])
            self.assertEqual(resolved[f"node_modules/{name}"]["version"], spec["version"])
        self.assertEqual(dependencies["@remotion/cli"], dependencies["remotion"])
        for path, metadata in resolved.items():
            if "/@remotion/" in path and "/node_modules/" not in path:
                self.assertEqual(metadata["version"], dependencies["remotion"], path)
