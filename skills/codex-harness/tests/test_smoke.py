import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch


specification = importlib.util.spec_from_file_location("harness_smoke", Path(__file__).parents[1] / "smoke.py")
smoke = importlib.util.module_from_spec(specification)
specification.loader.exec_module(smoke)


class OutputTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name).resolve()
        self.output_root = self.root / "fixtures"
        self.output_root.mkdir()
        output_patch = patch.object(smoke, "OUTPUT_ROOT", self.output_root)
        output_patch.start()
        self.addCleanup(output_patch.stop)

    def test_child_fixture_is_allowed(self):
        output = self.output_root / "run"
        self.assertEqual(smoke.fixture_output(output), output)

    def test_fixture_root_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "child directory"):
            smoke.fixture_output(self.output_root)

    def test_production_path_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "child directory"):
            smoke.fixture_output(self.root / "production")

    def test_symlink_escape_is_rejected(self):
        (self.output_root / "escape").symlink_to(self.root, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "child directory"):
            smoke.fixture_output(self.output_root / "escape/production")


if __name__ == "__main__":
    unittest.main()
