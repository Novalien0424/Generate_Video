"""work/captions.json -> work/captions.ass: one line, 45 px Noto Sans TC Medium, white with a navy
outline (no box, per the user's earlier subtitle rule), bottom-centre inside the caption band."""
import json
from script_io import ROOT

HEAD = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Noto Sans CJK TC Medium,45,&H00FFFFFF,&H00FFFFFF,&H00402B0B,&H64000000,0,0,0,0,100,100,1,0,1,3.2,1.2,2,120,120,46,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def ts(t):
    cs = max(0, round(t * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def main():
    cues = json.loads((ROOT / "work/captions.json").read_text())
    # close short gaps (< 0.5 s) to 2 frames so captions don't blink between consecutive lines
    for c, n in zip(cues, cues[1:]):
        if 0 < n["start"] - c["end"] < 0.5:
            c["end"] = round(n["start"] - 2 / 30, 3)
    lines = [f"Dialogue: 0,{ts(c['start'])},{ts(c['end'])},Cap,,0,0,0,,{c['text']}" for c in cues]
    (ROOT / "work/captions.ass").write_text(HEAD + "\n".join(lines) + "\n")
    print(len(lines), "cues")


if __name__ == "__main__":
    main()
