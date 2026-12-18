#!/usr/bin/env python3
"""Render local video fixtures and save logs, stream checks and inspection images."""

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
FIXTURE = Path(__file__).with_name("smoke")
PIPELINE = ROOT / "skills/opus-video-pipeline/scripts"
PYTHON = ROOT / ".venv-mv/bin/python"
BIN = FIXTURE / "node_modules/.bin"
BLENDER = Path("/Applications/Blender.app/Contents/MacOS/Blender")
OUTPUT_ROOT = ROOT / "videos/_codex-smoke"


def fixture_output(directory):
    output = directory.resolve()
    if not output.is_relative_to(OUTPUT_ROOT.resolve()) or output == OUTPUT_ROOT.resolve():
        raise ValueError(f"Fixture output must be a child directory of {OUTPUT_ROOT}")
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--engine", action="append", choices=("hyperframes", "remotion", "manim", "blender"))
    default_output = OUTPUT_ROOT / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%f")
    parser.add_argument("--output", type=Path, default=default_output, help="Fixture directory under videos/_codex-smoke/")
    args = parser.parse_args()
    try:
        output = fixture_output(args.output)
    except ValueError as error:
        parser.error(str(error))
    output.mkdir(parents=True, exist_ok=True)
    logs = output / "logs"
    logs.mkdir(exist_ok=True)
    environment = dict(
        os.environ,
        HYPERFRAMES_PYTHON=str(PYTHON),
        HYPERFRAMES_SKIP_SKILLS="1",
        HYPERFRAMES_NO_TELEMETRY="1",
        HYPERFRAMES_NO_UPDATE_CHECK="1",
        PYTHONDONTWRITEBYTECODE="1",
    )
    report_path = output / "results.json"
    report = json.loads(report_path.read_text()) if report_path.is_file() else {}

    def run(label, command, cwd=ROOT):
        print(f"RUN {label}", flush=True)
        with (logs / f"{label}.log").open("w") as log:
            result = subprocess.run([str(item) for item in command], cwd=cwd, env=environment, stdout=log, stderr=subprocess.STDOUT)
        if result.returncode:
            print((logs / f"{label}.log").read_text()[-6000:], file=sys.stderr)
            raise RuntimeError(f"{label} exited {result.returncode}; see {logs / (label + '.log')}")

    def inspect(engine, video, width, height, duration):
        mode = [] if engine == "hyperframes" else ["--video-only", "--expect-duration", str(duration)]
        run(f"{engine}-verify", [
            PYTHON, PIPELINE / "verify.py", "--final", video, "--qa-dir", output / f"{engine}-qa",
            "--expect-size", f"{width}x{height}", "--expect-fps", "30", "--expect-subtitles", "0", *mode,
        ])
        actual_duration = float(subprocess.check_output([
            "ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=duration",
            "-of", "csv=p=0", video,
        ], text=True))
        run(f"{engine}-sheet", [
            "ffmpeg", "-v", "error", "-y", "-i", video,
            "-vf", f"fps=3/{duration},scale=640:-2,tile=3x1", "-frames:v", "1",
            output / f"{engine}-sheet.jpg",
        ])
        return {"status": "pass", "path": str(video.relative_to(output)), "width": width,
                "height": height, "fps": 30, "duration_sec": actual_duration,
                "full_decode": True, "visual_review": "pending", "checked_at": datetime.now(timezone.utc).isoformat()}

    engines = args.engine or ["hyperframes", "remotion", "manim", "blender"]
    for engine in engines:
        try:
            if engine == "hyperframes":
                work = output / "work"
                project = output / "hf"
                project.mkdir(exist_ok=True)
                run("narrate", [PYTHON, PIPELINE / "narrate.py", "--script", FIXTURE / "SCRIPT.md", "--work", work, "--engine", "say", "--lang", "en"])
                timing = json.loads((work / "scenes.json").read_text())
                duration = timing["duration_sec"]
                boundary = timing["scenes"][1]["span_start"]
                html = (FIXTURE / "index.html").read_text()
                for key, value in {"__DURATION__": duration, "__BOUNDARY__": boundary, "__SECOND__": duration - boundary}.items():
                    html = html.replace(key, str(value))
                (project / "index.html").write_text(html)
                (project / "compositions").mkdir(exist_ok=True)
                for name in ("scene-one.html", "scene-two.html"):
                    shutil.copyfile(FIXTURE / name, project / "compositions" / name)
                shutil.copyfile(FIXTURE / "node_modules/gsap/dist/gsap.min.js", project / "gsap.min.js")
                run("hyperframes-check", [
                    BIN / "hyperframes", "check", "--at-transitions", "--frame-check", "--strict", "--no-cache",
                ], cwd=project)
                raw = output / "hyperframes-raw.mp4"
                run("hyperframes-render", [
                    BIN / "hyperframes", "render", "--quality", "delivery", "--workers", "2", "--fps", "30", "--output", raw,
                ], cwd=project)
                video = output / "final.mp4"
                run("compose", [PYTHON, PIPELINE / "compose.py", "--video", raw, "--voice", work / "narration.wav", "--offset", "0", "--out", video])
                report[engine] = inspect(engine, video, 1280, 720, duration)
                report[engine]["audio_review"] = "pending"
            elif engine == "remotion":
                video = output / "remotion.mp4"
                run("remotion-render", [BIN / "remotion", "render", FIXTURE / "remotion.tsx", "Smoke", video, "--codec", "h264", "--concurrency", "2"], cwd=FIXTURE)
                report[engine] = inspect(engine, video, 640, 360, 2)
            elif engine == "manim":
                media = output / "manim"
                run("manim-render", [PYTHON, "-m", "manim", "--renderer", "cairo", "-r", "640,360", "--fps", "30", "--media_dir", media, FIXTURE / "manim_scene.py", "Smoke"])
                clips = list((media / "videos").glob("**/Smoke.mp4"))
                if len(clips) != 1:
                    raise RuntimeError("Manim output is missing or ambiguous")
                video = output / "manim.mp4"
                shutil.copyfile(clips[0], video)
                report[engine] = inspect(engine, video, 640, 360, 2)
            else:
                frames = output / "blender"
                run("blender-render", [BLENDER, "-b", "--python-exit-code", "1", "-P", FIXTURE / "blender_scene.py", "--", frames])
                video = output / "blender.mp4"
                run("blender-encode", ["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-start_number", "1", "-i", frames / "frame_%04d.png", "-c:v", "libx264", "-pix_fmt", "yuv420p", video])
                report[engine] = inspect(engine, video, 640, 360, 1)
        except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as error:
            report[engine] = {"status": "fail", "error": str(error)}
            report_path.write_text(json.dumps(report, indent=2) + "\n")
            print(f"FAIL {engine}: {error}", file=sys.stderr)
            return 1
        report_path.write_text(json.dumps(report, indent=2) + "\n")
        print(f"PASS {engine}: {report[engine]['path']}", flush=True)
    print(f"Evidence: {report_path}; inspect the images and final audio before delivery.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
