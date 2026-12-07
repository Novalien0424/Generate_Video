import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = ROOT / "skills/opus-video-pipeline/scripts"
CLAUDE_SKILLS = ("mac-fleet", "render-to-real", "opus-video-pipeline", "video-doctor", "elevenlabs-v4", "suno",
                 "publish-course", "higgsfield", "blender-shots")   # the list in skills/sync.sh
BLOCKED = (
    "ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_BASE_URL",
    "CLAUDE_CODE_USE_BEDROCK", "CLAUDE_CODE_USE_VERTEX", "CLAUDE_CODE_USE_FOUNDRY",
    "OPENAI_API_KEY", "OPENROUTER_API_KEY", "FAL_KEY", "FAL_API_KEY", "HEYGEN_API_KEY",
    "HF_KEY", "HF_API_KEY", "HF_API_SECRET", "HF_CREDENTIALS", "GEMINI_API_KEY",
    "GOOGLE_API_KEY", "REPLICATE_API_TOKEN", "RUNWAYML_API_SECRET", "KIE_API_KEY",
    "SUNO_API_KEY", "AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY",
)
AUDIO = ("ELEVENLABS_API_KEY", "AZURE_SPEECH_KEY")


class ClaudeCompatibilityTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.directory = Path(self.temporary.name)
        self.home = self.directory / "home"
        self.workspace = self.directory / "workspace"
        self.bin = self.directory / "bin"
        for directory in (self.home, self.workspace, self.bin):
            directory.mkdir()
        self.environment = {
            "HOME": str(self.home),
            "PATH": str(self.bin) + os.pathsep + os.environ.get("PATH", os.defpath),
        }
        stub = (
            "import json, os, sys; "
            f"print(json.dumps({{'args': sys.argv[1:], 'visible': [name for name in {BLOCKED + AUDIO!r} if name in os.environ]}}))"
        )
        executable = self.bin / "claude"
        executable.write_text(f'#!/bin/sh\nexec {shlex.quote(sys.executable)} -c {shlex.quote(stub)} "$@"\n')
        executable.chmod(0o755)

    def launch(self, *arguments):
        environment = dict(self.environment)
        environment.update({name: "test-only-not-a-credential" for name in BLOCKED + AUDIO})
        result = subprocess.run(
            ["bash", str(SCRIPTS / "safe-claude.sh"), *arguments],
            cwd=self.workspace, env=environment, text=True, capture_output=True, check=True,
        )
        return json.loads(result.stdout)

    def test_safe_launcher_strips_provider_keys_and_preserves_arguments(self):
        result = self.launch("--version", "argument with spaces")
        self.assertEqual(result["args"], ["--version", "argument with spaces"])
        self.assertEqual(result["visible"], [])

    def test_audio_opt_in_retains_only_audio_keys(self):
        result = self.launch("--with-audio-keys", "--version")
        self.assertEqual(result["args"], ["--version"])
        self.assertEqual(result["visible"], list(AUDIO))

    def test_cost_guard_accepts_clean_environment(self):
        result = subprocess.run(
            ["bash", str(SCRIPTS / "cost_guard.sh")], cwd=self.workspace,
            env=self.environment, text=True, capture_output=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("RESULT: OK", result.stdout)

    def test_cost_guard_rejects_api_billing_without_printing_value(self):
        sentinel = "test-only-billing-sentinel"
        result = subprocess.run(
            ["bash", str(SCRIPTS / "cost_guard.sh")], cwd=self.workspace,
            env=dict(self.environment, ANTHROPIC_API_KEY=sentinel), text=True, capture_output=True,
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("RESULT: FAIL", result.stdout)
        self.assertNotIn(sentinel, result.stdout + result.stderr)

    @unittest.skipUnless(shutil.which("zsh") and shutil.which("rsync"), "Claude sync needs zsh and rsync")
    def test_claude_sync_installs_only_its_own_skills_in_temporary_home(self):
        subprocess.run(
            ["zsh", str(ROOT / "skills/sync.sh"), "install"], cwd=self.workspace,
            env=self.environment, text=True, capture_output=True, check=True,
        )
        destination = self.home / ".claude/skills"
        self.assertEqual({path.name for path in destination.iterdir()}, set(CLAUDE_SKILLS))
        for name in CLAUDE_SKILLS:
            source = ROOT / "skills" / name
            expected = {
                path.relative_to(source): path.read_bytes() for path in source.rglob("*")
                if path.is_file() and "__pycache__" not in path.parts and path.name != ".DS_Store"
            }
            actual = {
                path.relative_to(destination / name): path.read_bytes()
                for path in (destination / name).rglob("*") if path.is_file()
            }
            self.assertEqual(actual, expected)


if __name__ == "__main__":
    unittest.main()
