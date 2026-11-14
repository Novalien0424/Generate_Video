import argparse
import hashlib
import json
import re
import shutil
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from produce import FPS, FONT, PROJECT, WORK, DOCS, RENDERS, REVISION, normalize, read_json, run, save_json


def sheet(paths, destination, width=480, columns=3):
    height = round(width * 9 / 16)
    rows = (len(paths) + columns - 1) // columns
    canvas = Image.new("RGB", (columns * width, rows * (height + 36)), "#e8eff3")
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype(str(FONT), 17)
    for index, path in enumerate(paths):
        left = index % columns * width
        top = index // columns * (height + 36)
        preview = Image.open(path).convert("RGB").resize((width, height))
        canvas.paste(preview, (left, top))
        draw.text((left + 12, top + height + 7), path.stem, font=font, fill="#183747")
    destination.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(destination, quality=92)


def frame(video, seconds, path, width=960):
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{seconds:.6f}", "-i", video,
         "-frames:v", "1", "-vf", f"scale={width}:-2", path])


def look_pack():
    pack = RENDERS / "qa/look-pack"
    pack.mkdir(parents=True, exist_ok=True)
    paths = []
    for name in ["image", "white", "blue", "baseline"]:
        video = RENDERS / f"looks/look-{name}.mp4"
        for moment in [0, 3, 16]:
            destination = pack / f"{name}-{moment:02}s.jpg"
            frame(video, moment, destination)
            paths.append(destination)
        run(["ffmpeg", "-v", "error", "-y", "-i", video, "-frames:v", "1",
            "-vf", "select='lt(n,12)',scale=320:-2,tile=6x2", pack / f"strip-{name}.jpg"])
    sheet(paths, pack / "contact_sheet.jpg", 480, 3)
    sheet(paths, pack / "phone.jpg", 360, 3)
    for filename in ["BRIEF.md", "TREATMENT.md", "FACTS.md"]:
        shutil.copyfile(PROJECT / filename, pack / filename)
    (pack / "timing.md").write_text("# Look test\nThree 20-second treatments plus plain baseline at 1920x1080/30.\nSame hook; content enters over 0.34s (12px, cubic ease-out), then deliberate reading hold.\nBlue dot advances above the reserved caption zone. Dialogue/narration is not final-mixed in these picture tests.\nChoose a visual system, not audio quality; do not claim listening or final caption QA.\nImage subject is bundled conceptual collaboration imagery, not actual Delta employees.\nCandidate: image-led opening, white explanation pages; blue only as contrast when needed.\n")
    save_json(pack / "report.json", {"layout": read_json(WORK / "looks-layout-qa.json"), "stills_only": True, "audio_review": "not performed"})
    print(pack)


def content_check():
    scenes = read_json(WORK / "scenes.json")["scenes"]
    shots = read_json(WORK / "shots.json")
    captions = read_json(WORK / "captions.json")["lines"]
    assert len(scenes) == 41 and {shot["scene"] for shot in shots} == {scene["id"] for scene in scenes}
    for scene in scenes:
        lines = [caption for caption in captions if caption["scene"] == scene["id"]]
        assert normalize("".join(caption["text"] for caption in lines)) == normalize(scene["text"]), scene["id"]
        assert lines[0]["start"] >= scene["audio_start"]
        assert lines[-1]["end"] <= scene["audio_end"] + 0.1
        for passage in read_json(WORK / "protected-passages.json"):
            if passage["scene"] == scene["id"]:
                assert passage["spoken"] in scene["text"]
        dialogue_shots = [shot for shot in shots if shot["scene"] == scene["id"] and shot["kind"] == "chat"]
        if scene["dialogues"]:
            original = "".join(dialogue["text"] for dialogue in scene["dialogues"])
            actual = "".join(shot["text"] for shot in dialogue_shots)
            assert re.sub(r"\s", "", original) == re.sub(r"\s", "", actual), scene["id"]
    assert all(left["end_frame"] == right["start_frame"] for left, right in zip(shots, shots[1:]))
    assert all(left["end"] <= right["start"] for left, right in zip(captions, captions[1:]))
    assumption_shots = [shot for shot in shots if shot["kind"] == "chat"
                        and any(term in shot["text"] for term in ["電價", "能源價格"])]
    assert assumption_shots and all("案例假設" in shot.get("screen_title", "")
                                   and "待查證" in shot["screen_title"] for shot in assumption_shots)
    for record in read_json(PROJECT / "source-manifest.json")["files"]:
        assert hashlib.sha256((PROJECT / record["local_path"]).read_bytes()).hexdigest() == record["sha256"]
    layouts = read_json(WORK / "shots-layout-qa.json")
    assert {report["id"] for report in layouts} == {shot["id"] for shot in shots}
    assert all(not report["errors"] and report["fonts"] for report in layouts)
    report = {"scenes": len(scenes), "shots": len(shots), "captions": len(captions),
        "protected_passages": "exact", "dialogue_order_and_text": "exact excluding whitespace/markdown",
        "source_hashes": "unchanged", "timeline_contiguous": True, "caption_coverage": "100% normalized spoken text",
        "unverified_price_contexts_labeled": [shot["id"] for shot in assumption_shots],
        "overflows": 0, "audio": "provider boundary/text integrity; listening not yet performed",
        "minimum_shot_seconds": min(shot["frames"] for shot in shots) / FPS}
    if REVISION == "v2":
        from produce import CAPTION_SIZE
        assert CAPTION_SIZE == 64 * .7
        for shot in shots:
            document = (WORK / f"plates/{shot['id']}.html").read_text()
            assert '<div class="rail">' not in document and '<div class="caption-zone">' not in document
        for index in range(len(captions)):
            alpha = np.asarray(Image.open(WORK / f"caption-images/{index:04}.png"))[:, :, 3]
            # Text-only alpha: no background rectangle or horizontal backing area.
            assert np.count_nonzero(alpha) / alpha.size < .10
            assert not alpha[:35].any() and not alpha[108:].any()
        assert all(read_json(WORK / "vo" / f"{scene['id']}.json")["provider"] == "free-online-edge-tts" for scene in scenes)
        import statistics
        report.update({"subtitle_px": CAPTION_SIZE, "subtitle_background": "none; alpha glyphs only",
            "progress_bars": 0, "voice_provider": "free-online-edge-tts; no paid synthesis",
            "duration_seconds": read_json(WORK / "scenes.json")["duration_sec"],
            "median_shot_seconds": statistics.median(shot["frames"] / FPS for shot in shots),
            "semantic_reveals": sum(len(shot["motion"]) for shot in shots),
            "minimum_original_page_seconds": min(shot["frames"] / FPS for shot in shots if shot["kind"] == "chat"),
            "declared_reading_padding_seconds": sum(scene.get("reading_hold_sec", 0) + sum(edit["silence_seconds"] for edit in scene.get("pause_edits", [])) for scene in scenes),
            "inside_scene_silence_seconds": sum(edit["silence_seconds"] for scene in scenes for edit in scene.get("pause_edits", [])),
            "long_shots": [{"id": shot["id"], "seconds": shot["frames"] / FPS, "semantic_reveals": len(shot["motion"])} for shot in shots if shot["frames"] / FPS > 15]})
    save_json(WORK / "content-qa.json", report)
    selected = [shots[round(index * (len(shots) - 1) / 21)] for index in range(22)]
    save_json(WORK / "qa-timeline.json", {"purpose": "QA samples derived from narration-owned shots, not a production clock",
        "key_moments": [{"t": shot["start_frame"] / FPS + min(shot["frames"] / FPS / 2, 3), "type": shot["id"]} for shot in selected]})
    print(json.dumps(report, ensure_ascii=False))


def all_plate_sheets():
    shots = read_json(WORK / "shots.json")
    for offset in range(0, len(shots), 12):
        paths = [WORK / f"plates/{shot['id']}.png" for shot in shots[offset:offset + 12]]
        sheet(paths, RENDERS / f"qa/plates-{offset // 12 + 1:02}.jpg", 640, 3)


def subtitle_check():
    captions = read_json(WORK / "captions.json")["lines"]
    shots = read_json(WORK / "shots.json")
    destination = WORK / "caption-qa"
    destination.mkdir(exist_ok=True)
    results = []
    for index in sorted({round(sample * (len(captions) - 1) / 23) for sample in range(24)}):
        caption = captions[index]
        moment = (caption["start_frame"] + caption["end_frame"] - 1) // 2
        shot = next(shot for shot in shots if shot["start_frame"] <= moment < shot["end_frame"])
        actual_path = destination / f"{index:04}.png"
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{moment / FPS:.6f}",
             "-i", RENDERS / "final.mp4", "-frames:v", "1",
             "-vf", "crop=1920:150:0:930", actual_path])
        background = Image.open(WORK / f"plates/{shot['id']}.png").convert("RGBA").crop((0, 930, 1920, 1080))
        overlay = Image.open(WORK / f"caption-images/{index:04}.png").convert("RGBA")
        bounds = overlay.getbbox()
        expected = Image.alpha_composite(background, overlay).convert("RGB").crop(bounds)
        actual = Image.open(actual_path).convert("RGB").crop(bounds)
        error = float(np.abs(np.asarray(actual, dtype=np.float32) - np.asarray(expected, dtype=np.float32)).mean())
        results.append({"caption": index, "time": moment / FPS, "text": caption["text"],
                        "mean_absolute_rgb_error": round(error, 4), "pass": error < 5})
    save_json(WORK / "rendered-caption-qa.json", {"samples": results,
        "purpose": "24 decoded final-video caption crops compared with expected source plates; not full-video OCR",
        "pass": all(result["pass"] for result in results)})
    assert all(result["pass"] for result in results), results
    print(f"Decoded subtitle checks: {len(results)} passed; maximum RGB MAE {max(result['mean_absolute_rgb_error'] for result in results):.4f}")


def final_pack():
    pack = RENDERS / f"qa/{arguments.pack}"
    frames = pack / "frames"
    frames.mkdir(parents=True, exist_ok=True)
    video = RENDERS / "final.mp4"
    shots = read_json(WORK / "shots.json")

    def select(scene, needle="", last=False):
        matching = [shot for shot in shots if shot["scene"] == scene and needle in shot.get("text", "")]
        return matching[-1 if last else 0]["id"]

    targets = ["S01-01", "S01-02", "S01-05", "S02-01", "S03-03", "S07-03", "S12-04",
               select("S14", last=True), select("S16", "先不寫經費"), "S17-02", "S21-01", "S21-02",
               select("S22", last=True), "S25-02", select("S27", "電價"), "S31-01", "S32-01", "S33-03",
               select("S35", "辦公室"), select("S35", last=True), "S36-02", "S38-02", "S40-05", "S41-04"]
    paths = []
    timing_lines = ["# Sampled evidence", "", "Picture sources, original prompt text and deliberate reading holds are documented in STORYBOARD.md.", "Narration owns timing; subtitle cues are from service WordBoundary metadata, not duration guesses.", "Only screenshots and motion strips supplied to reviewer. Audio listening is unavailable; do not score it as heard.", "report.json retains the verifier's separate sample index; the actual pack-frame index is listed here and in frames/ filenames.", ""]
    for target in targets:
        shot = next(item for item in shots if item["id"] == target)
        moment = (shot["start_frame"] + min(shot["frames"] / 2, 105)) / FPS
        if target == "S01-01":
            moment = 0
        path = frames / f"{moment:08.2f}-{target}.jpg"
        frame(video, moment, path)
        paths.append(path)
        timing_lines.append(f"- {moment:.3f}s: {target} — {shot['headline']}")
    strip_targets = ["S01-03", "S03-05", "S07-03", "S21-01", "S38-02", "S41-03"] if REVISION == "v2" else ["S01-01", "S03-03", "S07-03", "S21-01", "S35-01", "S41-04"]
    for target in strip_targets:
        shot = next(item for item in shots if item["id"] == target)
        if REVISION == "v2":
            duration = shot["frames"] / FPS
            moment = shot["start_frame"] / FPS
            timing_lines.append(f"- strip-{target}.jpg: 12 time-sampled frames across {duration:.3f}s at {moment:.3f}s; sampling interval {duration / 12:.3f}s. This is sequence-frame inspection, not video playback.")
            timing_lines.append(f"  Semantic events: {json.dumps(shot['motion'], ensure_ascii=False)}")
            run(["ffmpeg", "-v", "error", "-y", "-ss", moment, "-i", video, "-t", duration,
                "-vf", f"fps={12 / duration:.9f},scale=320:-2,tile=6x2", "-frames:v", "1", pack / f"strip-{target}.jpg"])
            continue
        moment = max(0, shot["start_frame"] / FPS - 0.1)
        timing_lines.append(f"- strip-{target}.jpg: 12 sequential frames, {moment:.6f}s + frame_index/30 (indices 0–11).")
        run(["ffmpeg", "-v", "error", "-y", "-ss", moment, "-i", video, "-frames:v", "1",
            "-vf", "select='lt(n,12)',scale=320:-2,tile=6x2", pack / f"strip-{target}.jpg"])
    sheet(paths, pack / "contact_sheet.jpg", 480, 4)
    sheet(paths, pack / "phone.jpg", 360, 4)
    for filename in ["BRIEF.md", "TREATMENT.md", "FACTS.md", "STORYBOARD.md"]:
        text = ((DOCS if filename == "STORYBOARD.md" else PROJECT) / filename).read_text()
        if filename == "BRIEF.md":
            text = text.split("## Look 選擇與修訂", 1)[0]
        (pack / filename).write_text(text)
    for source in [WORK / "content-qa.json", WORK / "rendered-caption-qa.json", RENDERS / "qa/report.json"]:
        if source.exists():
            shutil.copyfile(source, pack / source.name)
    (pack / "timing.md").write_text("\n".join(timing_lines) + "\n")
    if REVISION == "v2":
        save_json(pack / "editing-evidence.json", {"shots": [{key: shot.get(key) for key in
            ["id", "scene", "kind", "headline", "start_frame", "frames", "cue", "cue_offset_sec", "motion"]} for shot in shots],
            "caption_size": 44.8, "subtitle_backing": False, "audio_perceptual_review": "unavailable; signal/ASR only",
            "intended_use": "free refined demo for user voice review", "full_prompt_reading": "pause supported; narration explains changes"})
    print(pack)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=["look-pack", "content-check", "all-plate-sheets", "subtitle-check", "final-pack"])
    parser.add_argument("--pack", default="final-pack", choices=["final-pack", "final-pack-r2", "final-pack-r3"])
    arguments = parser.parse_args()
    globals()[arguments.stage.replace("-", "_")]()
