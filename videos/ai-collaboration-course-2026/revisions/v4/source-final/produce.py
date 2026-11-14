import argparse
import asyncio
import hashlib
import html
import json
import math
import os
import re
import subprocess
import unicodedata
import wave
from pathlib import Path

import edge_tts
from PIL import Image, ImageDraw, ImageFont


PROJECT = Path(__file__).resolve().parent
ROOT = PROJECT.parents[1]
REVISION = os.environ.get("VIDEO_REVISION", "")
assert not REVISION or re.fullmatch(r"[a-z0-9-]+", REVISION)
WORK = PROJECT / "work" / REVISION
DOCS = PROJECT / "revisions" / REVISION if REVISION else PROJECT
RENDERS = PROJECT / "renders" / REVISION
FPS = 30
VOICE = "zh-TW-YunJheNeural"
RATE = "+15%" if REVISION == "v2" else "-8%"
CAPTION_SIZE = 64 * 0.7 if REVISION in {"v2", "v3", "v4"} else 64
FONT = PROJECT / "input/delta-work-skill/assets/fonts/NotoSansTC-Regular.otf"


def save_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def read_json(path):
    return json.loads(path.read_text())


def run(command):
    subprocess.run([str(part) for part in command], check=True)


def normalize(text):
    return "".join(character.casefold() for character in unicodedata.normalize("NFKC", text)
                   if character.isalnum())


def spoken(text):
    return re.sub(r"\s+", " ", text.replace("<", "").replace(">", "").replace("\\", "")).strip()


def split_dialogue(text, max_lines=4):
    blocks = []
    current = ""
    font = ImageFont.truetype(str(FONT), 64)

    def line_count(value):
        return sum(max(1, math.ceil(font.getlength(line.replace("**", "")) / 1380))
                   for line in value.splitlines() if line.strip())

    paragraphs = []
    group = ""
    depth = 0
    for line in text.splitlines(keepends=True):
        group += line
        depth += line.count("(") + line.count("（") - line.count(")") - line.count("）")
        if depth <= 0:
            paragraphs.append(group)
            group = ""
            depth = 0
    if group:
        paragraphs.append(group)
    for paragraph in paragraphs:
        if current and line_count(current + paragraph) > max_lines:
            blocks.append(current)
            current = ""
        while line_count(paragraph) > max_lines:
            limit = max(index for index in range(1, len(paragraph)) if line_count(paragraph[:index]) <= max_lines)
            candidates = [match.end() for match in re.finditer(r"[，。；？！？, ]", paragraph[:limit])
                          if match.end() >= limit * 0.55 and not (
                              re.search(r"[A-Za-z] $", paragraph[:match.end()])
                              and re.match(r"[A-Za-z]", paragraph[match.end():]))]
            boundary = candidates[-1] if candidates else limit
            if current:
                blocks.append(current)
                current = ""
            blocks.append(paragraph[:boundary])
            paragraph = paragraph[boundary:]
        current += paragraph
    if current:
        blocks.append(current)
    assert "".join(blocks) == text
    return [block.strip() for block in blocks if block.strip()]


def prepare():
    WORK.mkdir(parents=True, exist_ok=True)
    DOCS.mkdir(parents=True, exist_ok=True)
    overrides = read_json(DOCS / "narration.json") if (DOCS / "narration.json").exists() else {}
    source = (PROJECT / "input/source/AI協作思考_V11.md").read_text()
    matches = list(re.finditer(r"(?m)^### 畫面 (\d+)｜([^\n]+)\n", source))
    scenes = []
    script = ["# 用 AI 協作投影片：從一句要求，到能開會的提案\n"]
    protected = []
    for index, match in enumerate(matches):
        body = source[match.end():matches[index + 1].start() if index + 1 < len(matches) else len(source)]
        body = body.split("\n## 附錄", 1)[0]
        scene_id = f"S{int(match[1]):02}"
        chapter = re.findall(r"(?m)^## 第.+段｜([^\n]+)", source[:match.start()])[-1]
        narration = re.search(r"#### 講稿\s*\n(.*?)(?=\n#### |\n---|\Z)", body, re.S)[1].strip()
        for passage in re.findall(r"<(.*?)>", narration, re.S):
            protected.append({"scene": scene_id, "source": passage, "spoken": spoken(passage)})
        narration = spoken(narration)
        if scene_id == "S06":
            narration += " 這個案例要面對管理室和進駐公司的主管，目標是在三個月內完成改善，但不能影響辦公效率，也不能犧牲員工滿意度。至於怎麼做，我還沒有答案，這正是接下來要和 AI 討論的部分。對話裡提到的電價調整，先當作待查證的規劃情境，不是已確認的公告。"
        if scene_id == "S09":
            narration += " 重點不是把稱呼換成主管，而是讓內容直接回答：這件事和聽眾有什麼關係，需要他們做什麼。"
        if scene_id == "S11":
            narration += " 這裡先說明希望爭取的支持。至於電費能否回收、需要多久，還不能只憑期待下結論。"
        if scene_id == "S22":
            narration += " 這段原對話用了客製技能和子代理，不代表公司 Copilot 預設就有。請以公司實際開放的功能為準；沒有這些功能，也可以分步完成。"
        if scene_id == "S31":
            narration = narration.replace("到了第六份，我才指定 Delta Visual Explainer。", "到了第六份，我才指定 Delta Visual Explainer。這個範本來自 ChatGPT Work。示範保留原指令；在公司 Copilot 裡，請改用公司實際提供的範本和功能。")
        if scene_id == "S35":
            narration = "這是套版後的最後一輪 Review。我提出三個內容上的要求：補上 Agenda、縮短標題，以及讓每一頁的原因和做法接得起來。 例如，把『為電價調整做好準備』改成『節能計畫緣起』。目標頁要先說清楚掌握現況、改善行動和衡量結果，不要再混入場域範圍。 所以這輪先把逐頁內容規劃好，再製作投影片，最後沿用指定範本。內容安排由主要協作者負責，子代理只負責產出，不把內容判斷一起交出去。 最後也記得更新檔名，避免把舊版誤認為最新版本。"
        if scene_id == "S39":
            narration = narration.replace("我們再檢查一次。 最後，我們沿著 Agenda 把整份報告走一次。", "我們沿著 Agenda 把整份報告走一次。")
        narration = overrides.get(scene_id, narration)
        if scene_id == "S03" and scene_id in overrides:
            narration += " " + next(passage["spoken"] for passage in protected if passage["scene"] == scene_id)
        visual = re.search(r"#### 畫面示意\s*\n(.*?)(?=\n#### |\Z)", body, re.S)[1].strip()
        dialogues = []
        for dialogue in re.finditer(r"#### 對話原文｜([^\n]+)\n(.*?)(?=\n#### |\n---|\n## |\Z)", body, re.S):
            raw = dialogue[2].strip()
            clean = re.sub(r"(?m)^```(?:text)?\s*$", "", raw).strip()
            clean = re.sub(r"(?m)^> ?", "", clean)
            dialogues.append({"role": dialogue[1], "text": clean,
                              "pages": split_dialogue(clean)})
        scenes.append({"id": scene_id, "number": int(match[1]), "title": match[2],
                       "chapter": chapter, "text": narration, "visual": visual,
                       "dialogues": dialogues})
        script.append(f"## {scene_id} | {match[2]}\n\nNARRATION:\n{narration}\n\nVISUAL:\n{visual}\n")
    for passage in protected:
        assert passage["spoken"] in next(scene["text"] for scene in scenes if scene["id"] == passage["scene"])
    assert len(scenes) == 41
    (DOCS / "SCRIPT.md").write_text("\n".join(script))
    (DOCS / "TRANSCRIPT.txt").write_text("用 AI 協作投影片｜完整旁白\n台灣男聲 AI 試配版\n\n" +
        "\n\n".join(f"[{scene['id']}] {scene['title']}\n{scene['text']}" for scene in scenes) + "\n")
    (DOCS / "DIALOGUE.txt").write_text("V11 畫面原對話（僅移除 Markdown 區塊標記）\n\n" +
        "\n\n".join(f"[{scene['id']}] {dialogue['role']}\n{dialogue['text']}"
                    for scene in scenes for dialogue in scene["dialogues"]) + "\n")
    save_json(WORK / "content.json", scenes)
    save_json(WORK / "protected-passages.json", protected)
    print(f"Prepared {len(scenes)} scenes; {len(protected)} protected passages unchanged", flush=True)


async def voice():
    folder = WORK / "vo"
    folder.mkdir(exist_ok=True)
    semaphore = asyncio.Semaphore(2)

    async def generate(scene):
        async with semaphore:
            basename = folder / scene["id"]
            synthesis_text = scene["text"].replace("HVAC", "H V A C").replace("HEVC", "H E V C")
            fingerprint = hashlib.sha256((VOICE + RATE + synthesis_text).encode()).hexdigest()
            record = basename.with_suffix(".json")
            if record.exists() and read_json(record).get("sha256") == fingerprint and basename.with_suffix(".wav").exists():
                print(f"Cached {scene['id']}", flush=True)
                return
            for attempt in range(3):
                try:
                    boundaries = []
                    audio = bytearray()
                    communicator = edge_tts.Communicate(synthesis_text, VOICE, rate=RATE, boundary="WordBoundary")
                    async for chunk in communicator.stream():
                        if chunk["type"] == "audio":
                            audio.extend(chunk["data"])
                        elif chunk["type"] == "WordBoundary":
                            boundaries.append(chunk)
                    assert audio and boundaries
                    assert normalize("".join(item["text"] for item in boundaries)) == normalize(scene["text"]), scene["id"]
                    basename.with_suffix(".mp3").write_bytes(audio)
                    run(["ffmpeg", "-v", "error", "-y", "-i", basename.with_suffix(".mp3"),
                         "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", basename.with_suffix(".wav")])
                    save_json(record, {"sha256": fingerprint, "provider": "free-online-edge-tts", "voice": VOICE,
                                       "rate": RATE, "text": scene["text"], "synthesis_text": synthesis_text, "words": boundaries})
                    print(f"Generated {scene['id']} ({len(audio)} bytes)", flush=True)
                    return
                except Exception as error:
                    print(f"Retry {scene['id']} {attempt + 1}: {error!r}", flush=True)
                    if attempt == 2:
                        raise
                    await asyncio.sleep(3 * (attempt + 1))
    await asyncio.gather(*(generate(scene) for scene in read_json(WORK / "content.json")))


def caption_chunks(text):
    parts = re.findall(r".+?(?:[，。！？；?!,;][」』）】]*|$)", text)
    output = []
    font = ImageFont.truetype(str(FONT), 64)
    for part in parts:
        part = part.strip()
        while font.getlength(part) > 1472:
            boundary = max(index for index in range(1, len(part)) if font.getlength(part[:index]) <= 1344)
            breaks = [match.start() if match[0] in "「『（" else match.end()
                      for match in re.finditer(r"[：:、 「『（]", part[:boundary])
                      if match.start() >= max(10, boundary * 0.55)]
            if breaks:
                boundary = breaks[-1]
            while boundary > 12 and re.match(r"[A-Za-z]", part[boundary - 1]) and re.match(r"[A-Za-z]", part[boundary]):
                boundary -= 1
            while boundary < len(part) and part[boundary] in "，。！？、；：?!.」』）〉":
                boundary += 1
            output.append(part[:boundary].strip())
            part = part[boundary:].strip()
        if part:
            if output and len(part) <= 3 and font.getlength(output[-1] + part) <= 1472:
                output[-1] += part
            else:
                output.append(part)
    assert normalize("".join(output)) == normalize(text)
    return output


def word_character_times(words):
    times = []
    for word in words:
        count = len(normalize(word["text"]))
        for index in range(count):
            times.append(((word["offset"] + word["duration"] * index / count) / 1e7,
                          (word["offset"] + word["duration"] * (index + 1) / count) / 1e7))
    return times


def timestamp(seconds, separator=","):
    milliseconds = round(seconds * 1000)
    hours, remainder = divmod(milliseconds, 3600000)
    minutes, remainder = divmod(remainder, 60000)
    whole, fraction = divmod(remainder, 1000)
    return f"{hours:02}:{minutes:02}:{whole:02}{separator}{fraction:03}"


def timing():
    content = read_json(WORK / "content.json")
    cursor = 0
    scenes = []
    captions = []
    with wave.open(str(WORK / "narration.wav"), "wb") as output:
        output.setparams((1, 2, 48000, 0, "NONE", "not compressed"))
        for index, scene in enumerate(content):
            scene["timeline_start"] = cursor / 48000
            silence = (0.20 if index == 0 else 0.24) if REVISION == "v2" else (0.65 if index == 0 else 0.8)
            output.writeframes(bytes(round(silence * 48000) * 2))
            cursor += round(silence * 48000)
            start = cursor / 48000
            words = read_json(WORK / "vo" / f"{scene['id']}.json")["words"]
            with wave.open(str(WORK / "vo" / f"{scene['id']}.wav"), "rb") as audio:
                assert audio.getparams()[:3] == (1, 2, 48000)
                audio_bytes = audio.readframes(audio.getnframes())
            if REVISION == "v2" and scene["id"] == "S21":
                # A short silent reading window lets the first rewrite settle before
                # the narrator names the second pair. Original speech stays unaltered.
                position = normalize(scene["text"]).index(normalize("第二組"))
                count = 0
                for word_index, word in enumerate(words):
                    if count == position:
                        break
                    count += len(normalize(word["text"]))
                assert count == position
                boundary = words[word_index]["offset"] / 1e7
                gap_samples = max(0, round((7.0 - silence - boundary) * 48000))
                previous = words[word_index - 1]
                previous_end = (previous["offset"] + previous["duration"]) / 1e7
                insertion = round((previous_end + boundary) / 2 * 48000)
                assert previous_end <= boundary
                audio_bytes = audio_bytes[:insertion * 2] + bytes(gap_samples * 2) + audio_bytes[insertion * 2:]
                for word in words[word_index:]:
                    word["offset"] += round(gap_samples / 48000 * 1e7)
                scene["pause_edits"] = [{"before": "第二組", "source_time": insertion / 48000,
                                         "silence_seconds": gap_samples / 48000}]
            output.writeframes(audio_bytes)
            cursor += len(audio_bytes) // 2
            scene.update({"audio_start": start, "audio_end": cursor / 48000, "speech_sec": cursor / 48000 - start})
            if REVISION == "v2":
                scene["timed_words"] = words
            times = word_character_times(words)
            position = 0
            for chunk in caption_chunks(scene["text"]):
                count = len(normalize(chunk))
                if not count:
                    continue
                captions.append({"scene": scene["id"], "text": chunk,
                    "start": round(start + times[position][0], 5),
                    "end": round(start + times[position + count - 1][1] + 0.09, 5)})
                position += count
            assert position == len(times)
            if REVISION == "v2":
                from visuals import plan_for
                from motion_v2 import minimum_seconds
                minimum = sum(minimum_seconds(shot) for shot in plan_for(scene)) + 0.1
                hold = max(0, minimum - (cursor / 48000 - scene["timeline_start"]))
                padding = round(hold * 48000)
                output.writeframes(bytes(padding * 2))
                cursor += padding
                scene["reading_hold_sec"] = padding / 48000
            scenes.append(scene)
        tail = round((0.8 if REVISION == "v2" else 1.4) * 48000)
        output.writeframes(bytes(tail * 2))
        cursor += tail
    duration = cursor / 48000
    for index, scene in enumerate(scenes):
        scene["span_start"] = 0 if index == 0 else (scenes[index - 1]["audio_end"] + scene["audio_start"]) / 2
        scene["span_end"] = duration if index + 1 == len(scenes) else (scene["audio_end"] + scenes[index + 1]["audio_start"]) / 2
        if REVISION == "v2":
            scene["span_start"] = scene["timeline_start"]
            scene["span_end"] = scenes[index + 1]["timeline_start"] if index + 1 < len(scenes) else duration
        scene["span_sec"] = scene["span_end"] - scene["span_start"]
        scene["start_frame"] = round(scene["span_start"] * FPS)
        scene["end_frame"] = round(scene["span_end"] * FPS)
    for index, caption in enumerate(captions):
        next_start = captions[index + 1]["start"] if index + 1 < len(captions) else duration
        caption["end"] = min(caption["end"], next_start)
        caption["start_frame"] = round(caption["start"] * FPS)
        caption["end_frame"] = max(caption["start_frame"] + 1, round(caption["end"] * FPS))
    save_json(WORK / "scenes.json", {"schema": "opus-video-pipeline/scenes@1", "engine": "edge-tts",
        "voice": VOICE, "rate": RATE, "lang": "zh-TW", "duration_sec": duration, "scenes": scenes})
    save_json(WORK / "captions.json", {"source": "edge-word-boundaries", "lines": captions})
    (DOCS / "SUBTITLES.srt").write_text("\n".join(
        f"{index}\n{timestamp(caption['start'])} --> {timestamp(caption['end'])}\n{caption['text']}\n"
        for index, caption in enumerate(captions, 1)))
    chapter_lines = []
    seen = set()
    for scene in scenes:
        if scene["chapter"] not in seen:
            chapter_lines.append(f"{timestamp(scene['span_start'], '.').split('.')[0]}  {scene['chapter']}")
            seen.add(scene["chapter"])
    (DOCS / "CHAPTERS.txt").write_text("\n".join(chapter_lines) + "\n")
    print(f"Narration: {duration:.3f} sec; captions: {len(captions)}", flush=True)


def caption_images():
    folder = WORK / "caption-images"
    folder.mkdir(exist_ok=True)
    font = ImageFont.truetype(str(FONT), CAPTION_SIZE)
    blank = folder / "blank.png"
    Image.new("RGBA", (1920, 150)).save(blank)
    captions = read_json(WORK / "captions.json")["lines"]
    total_frames = round(read_json(WORK / "scenes.json")["duration_sec"] * FPS)
    cursor = 0
    records = []

    def add(path, frame_count):
        if frame_count > 0:
            records.extend([f"file '{path.resolve()}'", "option framerate 30", f"duration {frame_count / FPS:.9f}"])

    for index, caption in enumerate(captions):
        add(blank, caption["start_frame"] - cursor)
        canvas = Image.new("RGBA", (1920, 150))
        draw = ImageDraw.Draw(canvas)
        width = draw.textlength(caption["text"], font=font)
        assert width < 1720, (index, width, caption["text"])
        left = (1920 - width) / 2
        if REVISION in {"v2", "v3", "v4"}:
            draw.text((960, 68), caption["text"], font=font, fill="#183747", anchor="mm", stroke_width=1, stroke_fill="white")
        else:
            draw.rounded_rectangle((left - 28, 10, left + width + 28, 128), radius=13, fill=(15, 39, 55, 241))
            draw.text((960, 68), caption["text"], font=font, fill="white", anchor="mm", stroke_width=0)
        path = folder / f"{index:04}.png"
        canvas.save(path)
        end_frame = min(caption["end_frame"], captions[index + 1]["start_frame"] if index + 1 < len(captions) else total_frames)
        add(path, end_frame - caption["start_frame"])
        cursor = end_frame
    add(blank, total_frames - cursor)
    records.extend([f"file '{blank.resolve()}'", "option framerate 30"])
    (WORK / "captions.ffconcat").write_text("ffconcat version 1.0\n" + "\n".join(records) + "\n")
    print(f"Caption plates: {len(captions)}", flush=True)


def slides_hd():
    destination = WORK / "slides-hd"
    destination.mkdir(exist_ok=True)
    for version in range(1, 8):
        if list(destination.glob(f"Slides_V{version}-*.png")):
            continue
        run(["pdftoppm", "-png", "-scale-to-x", "2560", "-scale-to-y", "-1",
             WORK / f"source-review/font-fixed/Slides_V{version}.pdf", destination / f"Slides_V{version}"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Reproducible V11 course production; no paid providers.")
    parser.add_argument("stage", choices=["prepare", "voice", "timing", "caption-images", "slides-hd"])
    arguments = parser.parse_args()
    if arguments.stage == "voice":
        asyncio.run(voice())
    else:
        globals()[arguments.stage.replace("-", "_")]()
