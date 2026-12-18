from contextlib import redirect_stdout
import importlib.util
from io import StringIO
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch


specification = importlib.util.spec_from_file_location("harness_setup", Path(__file__).parents[1] / "setup.py")
setup = importlib.util.module_from_spec(specification)
specification.loader.exec_module(setup)


class InstallationTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.vendor = self.root / "vendor"
        self.source = self.root / "source"
        self.write_bundle(self.source)
        self.bundle = {
            "repo": "example/skills", "ref": "0123456789abcdef", "paths": ["skills/fixture"],
            "sha256": setup.bundle_digest(self.source),
        }
        self.installer = self.root / "installer.py"
        self.installer.touch()
        vendor_patch = patch.object(setup, "VENDOR", self.vendor)
        vendor_patch.start()
        self.addCleanup(vendor_patch.stop)

    def write_bundle(self, directory, text="fixture"):
        (directory / "fixture").mkdir(parents=True)
        (directory / "fixture/SKILL.md").write_text(text)

    def test_existing_verified_bundle_needs_no_installer_or_network(self):
        self.write_bundle(self.vendor / "engine")
        with patch.object(setup.subprocess, "run") as execute:
            setup.install({"engine": self.bundle}, self.root / "missing-installer")
        execute.assert_not_called()

    def test_drift_is_preserved_without_download(self):
        self.write_bundle(self.vendor / "engine", "user edits")
        with patch.object(setup.subprocess, "run") as execute:
            with self.assertRaisesRegex(RuntimeError, "differs from the lock"):
                setup.install({"engine": self.bundle}, self.installer)
        execute.assert_not_called()
        self.assertEqual((self.vendor / "engine/fixture/SKILL.md").read_text(), "user edits")

    def test_bad_download_is_not_promoted(self):
        def download(command, **kwargs):
            self.write_bundle(Path(command[command.index("--dest") + 1]), "corrupted")

        with patch.object(setup.subprocess, "run", side_effect=download):
            with self.assertRaisesRegex(RuntimeError, "downloaded bundle differs"):
                setup.install({"engine": self.bundle}, self.installer)
        self.assertEqual(list(self.vendor.iterdir()), [])

    def test_verified_download_is_pinned_and_promoted(self):
        def download(command, **kwargs):
            self.assertEqual(command[command.index("--ref") + 1], self.bundle["ref"])
            self.write_bundle(Path(command[command.index("--dest") + 1]))

        with patch.object(setup.subprocess, "run", side_effect=download):
            setup.install({"engine": self.bundle}, self.installer)
        self.assertTrue(setup.bundle_ready("engine", self.bundle))

    def test_versioned_cache_preserves_existing_snapshot(self):
        self.write_bundle(self.vendor / "engine", "prior release")
        new = dict(self.bundle, version="1.2.3", method="download")

        def download(command, **kwargs):
            self.assertEqual(command[command.index("--method") + 1], "download")
            self.write_bundle(Path(command[command.index("--dest") + 1]))

        with patch.object(setup.subprocess, "run", side_effect=download) as execute:
            setup.install({"engine": new}, self.installer)
            setup.install({"engine": new}, self.installer)
            execute.assert_called_once()
        self.assertTrue(setup.bundle_ready("engine", new))
        self.assertEqual((self.vendor / "engine/fixture/SKILL.md").read_text(), "prior release")

    def test_linked_content_cannot_satisfy_integrity_check(self):
        folder = self.vendor / "engine/fixture"
        folder.mkdir(parents=True)
        (folder / "SKILL.md").symlink_to(self.source / "fixture/SKILL.md")
        with self.assertRaisesRegex(ValueError, "symlink"):
            setup.install({"engine": self.bundle}, self.installer)


class RuntimeChecks(unittest.TestCase):
    def test_project_skills_are_required_and_model_can_be_inherited(self):
        project_skills = setup.ROOT / ".agents/skills"
        expected_skills = {manifest.parent.name for manifest in project_skills.glob("*/SKILL.md")}
        blender = Path("/Applications/Blender.app/Contents/MacOS/Blender")
        is_file = Path.is_file

        def fixture_is_file(path):
            return path == blender or is_file(path)

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            skills = root / ".agents/skills"
            for name in expected_skills:
                manifest = skills / name / "SKILL.md"
                manifest.parent.mkdir(parents=True)
                manifest.touch()

            with (
                patch.object(setup, "ROOT", root),
                patch.object(setup.sys, "version_info", (3, 12, 0)),
                patch.object(setup.importlib.metadata, "version", return_value="2.8.0"),
                patch.object(setup.shutil, "which", return_value="/fixture/executable"),
                patch.object(Path, "is_file", fixture_is_file),
                redirect_stdout(StringIO()) as output,
            ):
                self.assertFalse(setup.check({}))
                passed_skills = {
                    line.removeprefix("PASS skill ")
                    for line in output.getvalue().splitlines()
                    if line.startswith("PASS skill ")
                }
                self.assertEqual(passed_skills, expected_skills)

                (skills / "suno/SKILL.md").unlink()
                self.assertTrue(setup.check({}))
                self.assertIn("FAIL skill suno", output.getvalue())


if __name__ == "__main__":
    unittest.main()
