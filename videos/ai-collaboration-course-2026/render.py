import argparse
import concurrent.futures
import hashlib
import json
import subprocess
from pathlib import Path

from produce import FPS, PROJECT, WORK, RENDERS, REVISION, read_json, run, save_json


VERSION = "layer-entry-1"


def render_shot(shot, folder):
    if REVISION == "v3" and shot["kind"] != "chat":
        # UI-only revision: reuse the verified V2 movie segments verbatim.
        original = PROJECT / "renders/v2/shots" / f"{shot['id']}.mp4"
        assert original.exists(), original
        return str(original)
    if REVISION in {"v2", "v3", "v4"}:
        return render_semantic_shot(shot, folder)
    basename = WORK / "plates" / shot["id"]
    destination = folder / f"{shot['id']}.mp4"
    record_path = destination.with_suffix(".json")
    digest = hashlib.sha256(VERSION.encode() + str(shot["frames"]).encode())
    for suffix in ["-base.png", "-layer.png"]:
        digest.update(Path(str(basename) + suffix).read_bytes())
    fingerprint = digest.hexdigest()
    if destination.exists() and record_path.exists() and read_json(record_path).get("sha256") == fingerprint:
        return str(destination)
    duration = shot["frames"] / FPS
    movement = 12 if shot["kind"] in {"cover", "closing"} else 20
    filters = f"[1:v]format=rgba[layer];[0:v][layer]overlay=x=0:y='{movement}*pow(max(0,1-t/0.34),3)':format=auto[plate];[plate][2:v]overlay=x='88+1728*min(t/{duration:.9f},1)':y=920:format=auto,format=yuv420p[out]"
    command = ["ffmpeg", "-v", "warning", "-nostdin", "-y", "-threads", "2", "-filter_complex_threads", "1",
        "-loop", "1", "-framerate", "30", "-i", str(basename) + "-base.png",
        "-loop", "1", "-framerate", "30", "-i", str(basename) + "-layer.png",
        "-f", "lavfi", "-i", "color=c=0x0087DC:s=16x6:r=30",
        "-filter_complex", filters, "-map", "[out]", "-frames:v", str(shot["frames"]),
        "-an", "-c:v", "h264_videotoolbox", "-b:v", "10M", "-profile:v", "high", "-pix_fmt", "yuv420p",
        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
        "-movflags", "+faststart", str(destination)]
    with destination.with_suffix(".log").open("w") as log:
        subprocess.run(command, stdout=log, stderr=log, check=True)
    probe = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=nb_frames,width,height,r_frame_rate,duration", "-of", "json", str(destination)]))["streams"][0]
    assert int(probe["nb_frames"]) == shot["frames"], (shot["id"], probe)
    assert probe["width"] == 1920 and probe["height"] == 1080 and probe["r_frame_rate"] == "30/1"
    save_json(record_path, {"sha256": fingerprint, "probe": probe, "command": command})
    print(f"Rendered {shot['id']} {duration:.2f}s", flush=True)
    return str(destination)


def render_semantic_shot(shot, folder):
    basename = WORK / "plates" / shot["id"]
    destination = folder / f"{shot['id']}.mp4"
    record_path = destination.with_suffix(".json")
    layers = read_json(Path(str(basename) + "-motion.json"))
    digest = hashlib.sha256(b"semantic-reveal-v2-1" + json.dumps(shot, sort_keys=True).encode())
    inputs = [Path(str(basename) + "-base.png")] + [Path(layer["path"]) for layer in layers]
    digest.update(json.dumps(layers, sort_keys=True).encode())
    for source in inputs:
        digest.update(source.read_bytes())
    fingerprint = digest.hexdigest()
    if destination.exists() and record_path.exists() and read_json(record_path).get("sha256") == fingerprint:
        return str(destination)
    command = ["ffmpeg", "-v", "warning", "-nostdin", "-y", "-threads", "2", "-filter_complex_threads", "1"]
    for source in inputs:
        command += ["-loop", "1", "-framerate", str(FPS), "-i", str(source)]
    filters = []
    previous = "0:v"
    for i, layer in enumerate(layers, 1):
        at, x, y = layer["at"], layer["x"], layer["y"]
        # Individual semantic elements settle once. No perpetual motion or time indicator.
        filters.append(f"[{i}:v]format=rgba,fade=t=in:st={at:.6f}:d=0.23:alpha=1[l{i}]")
        filters.append(f"[{previous}][l{i}]overlay=x={x}:y='{y}+12*pow(max(0,1-(t-{at:.6f})/0.3),3)':enable='gte(t,{at:.6f})':format=auto[p{i}]")
        previous = f"p{i}"
    filters.append(f"[{previous}]format=yuv420p[out]")
    command += ["-filter_complex", ";".join(filters), "-map", "[out]", "-frames:v", str(shot["frames"]),
        "-an", "-c:v", "h264_videotoolbox", "-b:v", "10M", "-profile:v", "high", "-pix_fmt", "yuv420p",
        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart", str(destination)]
    with destination.with_suffix(".log").open("w") as log:
        subprocess.run(command, stdout=log, stderr=log, check=True)
    probe = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=nb_frames,width,height,r_frame_rate,duration", "-of", "json", str(destination)]))["streams"][0]
    assert int(probe["nb_frames"]) == shot["frames"], (shot["id"], probe)
    assert (probe["width"], probe["height"], probe["r_frame_rate"]) == (1920, 1080, "30/1")
    save_json(record_path, {"sha256": fingerprint, "probe": probe, "command": command, "semantic_layers": len(layers)})
    print(f"Rendered {shot['id']} {shot['frames']/FPS:.2f}s / {len(layers)} semantic layers", flush=True)
    return str(destination)


def render(manifest, workers=2):
    shots = read_json(WORK / f"{manifest}.json")
    folder = RENDERS / ("looks" if manifest == "looks" else "shots")
    folder.mkdir(parents=True, exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as executor:
        results = list(executor.map(lambda shot: render_shot(shot, folder), shots))
    if manifest == "shots":
        listing = WORK / "picture.ffconcat"
        listing.write_text("ffconcat version 1.0\n" + "\n".join(f"file '{path}'" for path in results) + "\n")
        run(["ffmpeg", "-v", "warning", "-y", "-f", "concat", "-safe", "0", "-i", listing,
            "-c", "copy", "-movflags", "+faststart", RENDERS / "picture.mp4"])


def burn():
    duration = read_json(WORK / "scenes.json")["duration_sec"]
    run(["ffmpeg", "-v", "warning", "-y", "-threads", "2", "-filter_complex_threads", "1",
        "-i", RENDERS / "picture.mp4", "-f", "concat", "-safe", "0", "-i", WORK / "captions.ffconcat",
        "-filter_complex", "[1:v]fps=30,format=rgba[captions];[0:v][captions]overlay=x=0:y=930:format=auto,format=yuv420p[out]",
        "-map", "[out]", "-frames:v", round(duration * FPS), "-an", "-c:v", "h264_videotoolbox",
        "-b:v", "12M", "-profile:v", "high", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-colorspace", "bt709", "-movflags", "+faststart", RENDERS / "raw.mp4"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Resumable local 1080p/30 video rendering, no audio regeneration.")
    parser.add_argument("stage", choices=["looks", "shots", "burn"])
    parser.add_argument("--workers", type=int, default=2)
    arguments = parser.parse_args()
    if arguments.stage == "burn":
        burn()
    else:
        render(arguments.stage, arguments.workers)
