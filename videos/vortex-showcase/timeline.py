#!/usr/bin/env python3
"""Build the film's clock from the voiced beats and the director's holds.

  ../../.venv-mv/bin/python timeline.py            # writes work/narration.wav, scenes.json, captions
  ../../.venv-mv/bin/python timeline.py --check    # prints the table, writes nothing

Reads work/vo/<id>.wav (made by narrate.py), work/scenes.json and work/holds.json.
A beat's span runs from the end of the previous span to its last word plus its hold.
narrate.py has one gap for every scene; this gives each beat its own.
"""
import argparse, json, wave, pathlib, sys

W = pathlib.Path(__file__).parent / "work"


def ts(t):
    h, r = divmod(t, 3600); m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s - int(s)) * 1000)):03d}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="print the table only")
    a = ap.parse_args()
    doc = json.loads((W / "scenes.json").read_text())
    holds = json.loads((W / "holds.json").read_text())
    caps = json.loads((W / "captions.json").read_text())
    missing = [s["id"] for s in doc["scenes"] if s["id"] not in holds["after"]]
    if missing:
        sys.exit(f"holds.json has no hold for: {missing}")
    rate = None; pcm = bytearray(); t = 0.0; shift = {}
    for i, s in enumerate(doc["scenes"]):
        with wave.open(str(W / "vo" / f"{s['id']}.wav")) as w:
            assert (w.getnchannels(), w.getsampwidth()) == (1, 2), s["id"]
            rate = rate or w.getframerate(); assert w.getframerate() == rate, s["id"]
            frames = w.readframes(w.getnframes()); dur = w.getnframes() / rate
        lead = holds["lead_in"] if i == 0 else holds["pre_roll"]
        span_start = t; a0 = t + lead; a1 = a0 + dur; span_end = a1 + holds["after"][s["id"]]
        pcm += b"\0\0" * round(lead * rate) + frames + b"\0\0" * round(holds["after"][s["id"]] * rate)
        shift[s["id"]] = a0 - s["audio_start"]
        s.update(audio_start=round(a0, 3), audio_end=round(a1, 3), speech_sec=round(dur, 3),
                 span_start=round(span_start, 3), span_end=round(span_end, 3),
                 span_sec=round(span_end - span_start, 3), hold_after=holds["after"][s["id"]])
        t = len(pcm) / 2 / rate
        s["span_end"] = round(t, 3); s["span_sec"] = round(t - span_start, 3)
        print(f"{s['id']:5} span {span_start:7.2f}-{t:7.2f}  voice {a0:7.2f}-{a1:7.2f}  hold {holds['after'][s['id']]:.1f}  {s['title']}")
    doc["duration_sec"] = round(t, 3)
    print(f"total {t:.2f} s = {int(t // 60)} min {t % 60:.1f} s")
    if a.check:
        return
    for line in caps["lines"]:
        d = shift[line["scene"]]; line["start"] = round(line["start"] + d, 3); line["end"] = round(line["end"] + d, 3)
    with wave.open(str(W / "narration.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(bytes(pcm))
    (W / "scenes.json").write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n")
    (W / "captions.json").write_text(json.dumps(caps, indent=1, ensure_ascii=False) + "\n")
    (W / "captions.srt").write_text("".join(
        f"{n}\n{ts(l['start'])} --> {ts(l['end'])}\n{l['text']}\n\n" for n, l in enumerate(caps["lines"], 1)))
    print("wrote work/narration.wav, scenes.json, captions.json, captions.srt")


if __name__ == "__main__":
    main()
