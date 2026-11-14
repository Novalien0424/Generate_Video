import importlib.util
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


if __name__ == "__main__":
    unittest.main()
