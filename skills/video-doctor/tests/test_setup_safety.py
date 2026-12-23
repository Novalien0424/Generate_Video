"""setup.sh deletes only what it put in its own clone. Offline: a small copy of the repository with pretended tools and a
home folder of its own, in a temporary folder; the real home and the real clone are never touched.
Run: python -m unittest discover -s skills/video-doctor/tests"""
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
NEEDED = ["setup.sh", "start.sh", "requirements", "requirements.txt", "skills/video-doctor/SKILL.md",
          "skills/video-doctor/scripts", "skills/opus-video-pipeline/SKILL.md", "skills/opus-video-pipeline/scripts/env.sh",
          "skills/opus-video-pipeline/scripts/cost_guard.sh", "skills/course-kit/SKILL.md",
          "skills/course-kit/templates/course/course.json"]
FAKES = {
    "uv": "echo uv 1.0.0",
    "node": 'case "$1" in -p) echo 24.0.0 ;; *) echo v24.0.0 ;; esac',
    "npm": 'echo "$HOME/.npm"',
    "npx": 'case "$*" in *"browser path"*) echo /x/chrome-headless-shell ;; *) echo 0 ;; esac',
    "ffmpeg": 'case "$*" in *encoders*) echo " V libx264 x" ;; *) echo "ffmpeg version 8" ;; esac',
    "ffprobe": "true",
    "browser": "echo drawn",
}


def script(path, body):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"#!/bin/sh\n{body}\n")
    path.chmod(0o755)


class Safety(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="setup-safety-")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp)
        self.home, self.clone, self.out = self.tmp / "home", self.tmp / "clone", self.tmp / "outside"
        for d in (self.home, self.clone, self.out):
            d.mkdir()
        for name in NEEDED:
            src, dst = REPO / name, self.clone / name
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copytree(src, dst) if src.is_dir() else shutil.copy2(src, dst)

    def run_setup(self, *args, script_path=None, rc=0):
        env = {"HOME": str(self.home), "PATH": "/usr/bin:/bin:/usr/sbin:/sbin", "TERM": "dumb",
               "HYPERFRAMES_BROWSER_PATH": str(self.tmp / "fake/browser")}
        r = subprocess.run([str(script_path or self.clone / "setup.sh"), *args], env=env, cwd=self.tmp, text=True,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, timeout=120)
        if rc is not None:
            self.assertEqual(r.returncode, rc, r.stdout)
        return r.stdout

    def folder(self, path, text="mine"):
        path.mkdir(parents=True, exist_ok=True)
        (path / "SKILL.md").write_text(text)
        return path / "SKILL.md"

    def installed(self, engine="new"):
        """tools, an environment and the engine, as if they were there already: an install then has nothing to fetch"""
        for name, body in FAKES.items():
            script(self.tmp / "fake" / name if name == "browser" else self.clone / ".tools/bin" / name, body)
        script(self.clone / ".venv-mv/bin/python", "exit 0")
        pin = json.loads((self.clone / "skills/course-kit/templates/course/course.json").read_text())["engine"].split("@")[1]
        pack = self.home / ".npm/_npx/1/node_modules/hyperframes"
        for s in ("hyperframes", "hyperframes-cli"):
            self.folder(pack / "dist/skills" / s, engine)
        (pack / "package.json").write_text(f'{{\n  "version": "{pin}"\n}}\n')

    def engine_bump(self):
        course = self.clone / "skills/course-kit/templates/course/course.json"
        text = course.read_text()
        pin = json.loads(text)["engine"]
        course.write_text(text.replace(pin, "hyperframes@99.0.0"))

    # 1. through a link to the script
    def test_link_to_the_script_means_the_clone(self):
        marker = self.folder(self.home / ".tools")
        own = self.folder(self.home / ".claude/skills/hyperframes")
        lock = self.home / "skills-lock.json"
        lock.write_text("{}")
        (self.clone / ".tools").mkdir()
        (self.home / "one").symlink_to(self.clone / "setup.sh")
        (self.home / "setup.sh").symlink_to("one")            # a relative link to a link
        self.run_setup("--uninstall", script_path=self.home / "setup.sh")
        self.assertTrue(marker.exists() and own.exists() and lock.exists())
        self.assertFalse((self.clone / ".tools").exists())

    def test_refuses_outside_the_repository(self):
        marker, other = self.folder(self.out / ".tools"), self.out / "setup.sh"
        own = self.folder(self.out / ".claude/skills/hyperframes")
        (self.out / "skills-lock.json").write_text("{}")
        shutil.copy2(self.clone / "setup.sh", other)
        for flag in ("--uninstall", "--update", "--check"):
            self.assertIn("not this repository", self.run_setup(flag, script_path=other, rc=3))
        self.assertTrue(marker.exists() and own.exists() and (self.out / "skills-lock.json").exists())

    # 2. folders that are links to somewhere else
    def test_linked_folders_are_not_followed(self):
        for name in (".tools", ".venv-mv", ".claude/skills"):
            with self.subTest(name):
                target = self.out / name.replace("/", "-")
                marker = self.folder(target / "hyperframes")
                (target / ".made-by-setup").touch()
                (target / "packs").write_text("project|hyperframes|first version\n")
                link = self.clone / name
                link.parent.mkdir(exist_ok=True)
                link.symlink_to(target)
                self.assertIn("left alone", self.run_setup("--uninstall"))
                self.assertTrue(marker.exists() and link.is_symlink())
                if name != ".venv-mv":
                    self.assertIn("is a link to another folder", self.run_setup("--update", rc=3))
                    self.assertEqual(sorted(p.name for p in target.iterdir()), [".made-by-setup", "hyperframes", "packs"])
                link.unlink()

    def test_linked_parent_is_not_followed(self):
        marker = self.folder(self.out / "skills/hyperframes")
        (self.clone / ".tools").mkdir()
        (self.clone / ".tools/packs").write_text("project|hyperframes|first version\n")
        (self.clone / ".claude").symlink_to(self.out)
        self.run_setup("--uninstall")
        self.assertTrue(marker.exists())

    # 3. guides in the user's own skills folder
    def test_update_leaves_a_users_own_guide(self):
        own = self.folder(self.home / ".claude/skills/hyperframes")
        self.installed()
        self.run_setup("--skills", "user", "--no-fonts", rc=None)
        cli = self.home / ".claude/skills/hyperframes-cli/SKILL.md"
        self.assertEqual((own.read_text(), cli.read_text()), ("mine", "new"))
        self.engine_bump()
        self.installed("newer")
        out = self.run_setup("--update", "--skills", "user", "--no-fonts", rc=None)
        self.assertIn("this setup did not put them there: hyperframes", out)
        self.assertEqual((own.read_text(), cli.read_text()), ("mine", "newer"))
        # the user's own copy takes the place of ours: the record alone does not make it ours
        shutil.rmtree(cli.parent)
        self.folder(cli.parent)
        self.installed("newest")
        (self.clone / ".tools/packs").write_text((self.clone / ".tools/packs").read_text().replace("99.0.0", "98.0.0"))
        self.run_setup("--update", "--skills", "user", "--no-fonts", rc=None)
        self.assertEqual(cli.read_text(), "mine")
        self.run_setup("--uninstall")
        self.assertTrue(own.exists() and cli.exists())

    def test_project_guides_are_updated_and_removed(self):
        self.installed()
        self.run_setup("--no-fonts", rc=None)
        skills = self.clone / ".claude/skills"
        self.assertEqual((skills / "hyperframes/SKILL.md").read_text(), "new")
        own = self.folder(skills / "remotion-mine")
        self.engine_bump()
        self.installed("newer")
        self.run_setup("--update", "--no-fonts", rc=None)
        self.assertEqual((skills / "hyperframes/SKILL.md").read_text(), "newer")
        self.run_setup("--uninstall")
        self.assertEqual([p.name for p in skills.iterdir()], ["remotion-mine"])
        self.assertTrue(own.exists() and (self.clone / "skills/course-kit/SKILL.md").exists())

    # 4. a clone made with the first version, whose record is skills-lock.json
    def test_old_lock_names_what_goes(self):
        skills = self.clone / ".claude/skills"
        for s in ("hyperframes", "remotion-create", "remotion-render", "remotion-mine", "hyperframes-mine"):
            self.folder(skills / s)
        (self.clone / ".tools").mkdir()
        entry = {"computedHash": "0", "installMode": "copy"}
        (self.clone / "skills-lock.json").write_text(json.dumps({"skills": {
            "hyperframes": {**entry, "ref": "v0.10.21", "source": "heygen-com/hyperframes", "sourceType": "github"},
            "hyperframes-mine": {**entry, "source": "someone/skills", "sourceType": "github"},
            "remotion-create": {**entry, "source": "./.tools/src/remotion", "sourceType": "local"},
        }, "version": 2}, indent=2))
        self.run_setup("--uninstall")
        self.assertEqual(sorted(p.name for p in skills.iterdir()), ["hyperframes-mine", "remotion-mine", "remotion-render"])


if __name__ == "__main__":
    unittest.main()
