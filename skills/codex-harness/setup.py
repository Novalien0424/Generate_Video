#!/usr/bin/env python3
"""Check the Codex video harness or restore its pinned upstream skill references."""

import argparse
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[2]
LOCK = Path(__file__).with_name("engines.lock.json")
VENDOR = ROOT / "skills/vendor"
SKILLS = {
    "elevenlabs-voice", "higgsfield", "humanizer", "hyperframes", "mac-fleet",
    "openai-image", "publish-course", "remotion-best-practices", "render-to-real",
    "speak-human-tw", "suno", "video-code-render", "video-doctor",
    "video-interaction-mapper", "video-pipeline", "vortex-operations", "vortex-portal",
}


def bundle_digest(directory):
    digest = hashlib.sha256()
    for path in sorted(directory.rglob("*")):
        if path.is_symlink():
            raise ValueError(f"Unexpected symlink in reference bundle: {path}")
        if not path.is_file() or "__pycache__" in path.parts or path.name == ".DS_Store":
            continue
        digest.update(path.relative_to(directory).as_posix().encode() + b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def bundle_path(engine, spec):
    # Keep earlier snapshots intact for films still pinned to them.
    return VENDOR / (f"{engine}-{spec['version']}" if "version" in spec else engine)


def bundle_ready(engine, spec):
    directory = bundle_path(engine, spec)
    if directory.is_symlink():
        return False
    manifests_exist = all(
        (directory / Path(path).name / "SKILL.md").is_file() for path in spec["paths"]
    )
    return manifests_exist and bundle_digest(directory) == spec["sha256"]


def install(bundles, installer):
    VENDOR.mkdir(parents=True, exist_ok=True)
    for engine, spec in bundles.items():
        destination = bundle_path(engine, spec)
        if bundle_ready(engine, spec):
            print(f"PASS {engine}: pinned references already installed")
            continue
        if destination.exists() or destination.is_symlink():
            raise RuntimeError(f"{destination} differs from the lock; preserve/review it before reinstalling")
        if not installer.is_file():
            raise RuntimeError(f"Codex skill-installer missing: {installer}; supply --installer PATH")
        with tempfile.TemporaryDirectory(prefix=f"{engine}-", dir=VENDOR) as staging:
            bundle = Path(staging) / "bundle"
            subprocess.run([
                sys.executable, str(installer), "--repo", spec["repo"], "--ref", spec["ref"],
                "--method", spec.get("method", "git"), "--path", *spec["paths"], "--dest", str(bundle),
            ], check=True)
            if bundle_digest(bundle) != spec["sha256"]:
                raise RuntimeError(f"{engine}: downloaded bundle differs from the locked content")
            bundle.rename(destination)
        print(f"PASS {engine}: installed {spec['ref']}")


def check(bundles):
    failures = []

    def record(label, passed, detail=""):
        print(f"{'PASS' if passed else 'FAIL'} {label}{': ' + detail if detail else ''}")
        if not passed:
            failures.append(label)

    record("Python 3.12", sys.version_info[:2] == (3, 12), sys.version.split()[0])
    for package in ("numpy", "scipy", "soundfile", "librosa", "edge-tts", "torch", "torchaudio", "manim", "PyYAML", "Pillow"):
        try:
            version = importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:
            record(package, False, "missing")
            continue
        compatible = version.startswith("2.8.") if package in {"torch", "torchaudio"} else True
        record(package, compatible, version)
    for command in ("node", "npm", "ffmpeg", "ffprobe", "say", "caffeinate"):
        executable = shutil.which(command)
        record(command, bool(executable), executable or "missing")
    blender = Path("/Applications/Blender.app/Contents/MacOS/Blender")
    record("Blender", blender.is_file(), str(blender))
    for engine, spec in bundles.items():
        record(f"{engine} reference integrity", bundle_ready(engine, spec), spec["ref"])
    for name in sorted(SKILLS):
        record(f"skill {name}", (ROOT / ".agents/skills" / name / "SKILL.md").is_file())
    print("Runtime metadata checks do not replace engine renders, import checks or visual/audio QA.")
    return bool(failures)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "install"))
    parser.add_argument("--legacy", action="store_true", help="use the archived pre-0.10 reference pack for older projects")
    parser.add_argument("--engine", choices=("hyperframes", "remotion"), help="Limit upstream bundle work")
    codex_directory = Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex")))
    parser.add_argument(
        "--installer", type=Path,
        default=codex_directory / "skills/.system/skill-installer/scripts/install-skill-from-github.py",
    )
    args = parser.parse_args()
    try:
        lock = LOCK.with_name("engines.legacy.lock.json") if args.legacy else LOCK
        bundles = json.loads(lock.read_text())
        if args.engine:
            bundles = {args.engine: bundles[args.engine]}
        if args.action == "install":
            install(bundles, args.installer)
            return 0
        return int(check(bundles))
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as error:
        print(f"ERROR {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
