import hashlib
import json
import posixpath
import re
import xml.etree.ElementTree as ElementTree
import zipfile
from pathlib import Path


PROJECT = Path(__file__).resolve().parent
SOURCE = PROJECT / "input" / "source"
OUTPUT = PROJECT / "work" / "source-review"
NAMESPACES = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}


def inspect_deck(path):
    with zipfile.ZipFile(path) as archive:
        assert archive.testzip() is None, path.name
        presentation = ElementTree.fromstring(archive.read("ppt/presentation.xml"))
        relationships = ElementTree.fromstring(
            archive.read("ppt/_rels/presentation.xml.rels")
        )
        targets = {item.attrib["Id"]: item.attrib["Target"] for item in relationships}
        slides = []
        for page, item in enumerate(presentation.findall("p:sldIdLst/p:sldId", NAMESPACES), 1):
            target = targets[item.attrib[f"{{{NAMESPACES['r']}}}id"]]
            filename = posixpath.normpath(posixpath.join("ppt", target)).lstrip("/")
            slide = ElementTree.fromstring(archive.read(filename))
            paragraphs = []
            for paragraph in slide.findall(".//a:p", NAMESPACES):
                value = "".join(node.text or "" for node in paragraph.findall(".//a:t", NAMESPACES))
                if value.strip():
                    paragraphs.append(value)
            slides.append({"page": page, "xml": filename, "paragraphs": paragraphs})
        size = presentation.find("p:sldSz", NAMESPACES).attrib
        return {"file": path.name, "slide_count": len(slides), "size_emu": size, "slides": slides}


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((PROJECT / "source-manifest.json").read_text())
    for record in manifest["files"]:
        path = PROJECT / record["local_path"]
        assert path.stat().st_size == int(record["size"]), path.name
        assert hashlib.sha256(path.read_bytes()).hexdigest() == record["sha256"], path.name
    assert sorted(path.name for path in SOURCE.glob("*.md")) == ["AI協作思考_V11.md"]
    script = (SOURCE / "AI協作思考_V11.md").read_text(encoding="utf-8")
    sections = re.split(r"(?m)^### 畫面 (\d+)｜([^\n]+)\n", script)
    scenes = []
    for offset in range(1, len(sections), 3):
        body = sections[offset + 2].split("\n## 附錄", 1)[0]
        match = re.search(r"#### 講稿\s*\n(.*?)(?=\n#### |\n---|\Z)", body, re.S)
        narration = match.group(1).strip() if match else ""
        scenes.append({
            "scene": int(sections[offset]),
            "title": sections[offset + 1],
            "narration": narration,
            "han_characters": len(re.findall(r"[\u3400-\u9fff]", narration)),
            "deck_references": sorted(set(re.findall(r"Slides_V\d+\.pptx", body))),
        })
    decks = [inspect_deck(path) for path in sorted(SOURCE.glob("*.pptx"))]
    han_characters = sum(scene["han_characters"] for scene in scenes)
    review = {
        "scene_count": len(scenes),
        "chapter_count": len(re.findall(r"(?m)^## 第.+段｜", script)),
        "narration_han_characters": han_characters,
        "timing_caveat": "Planning only: excludes English, pauses, and extra dialogue reading; not measured TTS.",
        "narration_minutes_at_220_to_260_han_per_minute": [round(han_characters / 260, 1), round(han_characters / 220, 1)],
        "scenes": scenes,
        "decks": decks,
    }
    (OUTPUT / "inventory.json").write_text(json.dumps(review, ensure_ascii=False, indent=2) + "\n")
    for deck in decks:
        text = "\n\n".join(
            f"=== Page {slide['page']} ===\n" + "\n".join(slide["paragraphs"])
            for slide in deck["slides"]
        )
        (OUTPUT / (Path(deck["file"]).stem + ".txt")).write_text(text + "\n")
    print(json.dumps({key: value for key, value in review.items() if key not in {"scenes", "decks"}}, ensure_ascii=False))
    print(json.dumps([{key: value for key, value in deck.items() if key != "slides"} for deck in decks], ensure_ascii=False))


if __name__ == "__main__":
    main()
