# Capturing the portal for a film

Contents: what the recorder delivers · takes · 2× stills · the marks file · names and footage ·
marking the picture · what is untested

The film is built in two layers: a clean picture of the real page (a take or a pair of stills),
and a pointer, zooms and click marks drawn by the compositor from a log of what was really
clicked. The capture session therefore brings back pictures plus measurements, not a finished
screen recording.

## What the recorder delivers (measured on this Mac)

| Fact | Value |
|---|---|
| Format | VP8 WebM at 25 fps, one CSS pixel per image pixel |
| Bitrate at 1440×900 | 0.4–0.8 Mbit/s on a still page; 2.2 Mbit/s with a video playing in the page (one 14.8 s take of a public test clip, measured 2026-12-18 and then deleted) |
| In-page video | recorded (that clip played at about 29 fps and came through at the take's 25 fps) |
| MP4 copy | re-encoded at a quarter to a half of the WebM's bitrate: build from the WebM |
| Default size | padded to 800×600 unless both `width` and `height` are passed |
| Device scale | 1, so `scale: "device"` stills are 1440×900 too |

What follows from it:

- A take is good enough for motion (live tiles, a timeline, a list filling) and too soft for
  text the film zooms into. Zoomed text comes from a 2× still laid over the take.
- 25 fps repeats frames unevenly in a 30 fps film. Deliver a film whose base layer is a take at
  25 or 50 fps; a film built from stills can be 30 or 60.
- Keep recorded camera video small in the frame.

## Takes

- `browser_resize` to 1440×900 first, so rehearsal and stills see the layout the take will.
- Rehearse the whole path at that viewport before recording, and note where the page differs
  from the plan.
- `browser_video_start` with a unique `name`, `width: 1440`, `height: 900`, `show_actions: false`
  (the default draws the recorder's own pointer and labels into the picture).
- One recording per conversation; stop it (`browser_video_stop`) before leaving the tab. Check
  each file with `ffprobe` before anything is built on it.
- Move the pointer as a person would only if the take's own pointer will be used. For the
  two-layer build, park it off the controls: the compositor draws the pointer.
- A wait (a search running) is recorded at full length. The film shortens it openly and prints
  the measured time (`skills/opus-video-pipeline/references/screen-in-picture.md`, Waits).

## 2× stills

```bash
.venv-mv/bin/python skills/vortex-portal/scripts/still2x.py --snippet --viewport 1440x900
```

prints the code for `browser_run_code_unsafe`. It answers with the size (2880×1800). Then
`browser_evaluate` with function `() => window.__still2x` and `filename: "<name>.b64"` (the file
lands in the research browser's folder, `<browser>` in SKILL.md, named in `LOCAL.md`), and

```bash
.venv-mv/bin/python skills/vortex-portal/scripts/still2x.py \
  --b64 <browser>/<name>.b64 --out "$P/work/stills/<name>.png"
```

- File each still with `capture.py` straight away: `marks.json` cites the id it prints.
- Shoot each still in the same run and from the same script as the take. A still pass run later
  from an older script showed a state the recording never had, and ten stills were re-shot after
  a chapter had been built on them.
- Take one before and one after every step the film shows, pointer parked on the menu.
- Look at every still before it goes to a builder: a validation error, a "Copied to clipboard!"
  toast, the pointer on the line the narration names.

## The marks file

Write `marks.json` beside the captures as the session goes. Builders place and time everything
from it.

```json
{"viewport": [1440, 900], "device_scale": 1, "language": "en", "take": "V20261218-03",
 "steps": [{"id": "open-search", "action": "click", "label": "Think Search",
            "box": [1180, 64, 132, 36], "point": [1246, 82],
            "t_input": 3.48, "t_result": 4.92,
            "still_before": "V20261218-04", "still_after": "V20261218-05"}]}
```

- `box` and `point` are CSS pixels of the control that was really clicked, read just before the
  click. Check each box on a still: a box 3840 wide on a 1920 page, or one on a title row
  instead of its data row, cost a builder a guess.
- `t_input` and `t_result` are seconds in the take, found by stepping its frames: the first
  frame in which the control shows its hover or pressed state, and the first in which the
  result shows. The controller's clock is not the take's: one team measured about 0.8 s between
  them.
- `browser_run_code_unsafe` with `filename` echoes the whole script into the result. Keep
  scripts short, and keep a name map in a file the page loads itself so real names are never
  printed into the conversation.

## Names and footage

- Names: replace them in the page before the still or take (text nodes and attributes,
  re-applied after each re-render), and log the replacement with the capture so sample names are
  never taken for evidence.
- A shot presented as a search result or a fired alert shows what the product really returned.
  The route that keeps both privacy and proof is a scene staged in front of a demo-site camera
  (a colleague, a known car), then searched or alerted on for real.
- Scenario and illustration shots (the person at the counter, the event as a film shot) may use
  stand-in footage with no real people (`openai-image` stills, paid per picture: quote and log
  as that skill says), marked as illustration.
- Real footage of other people is the last resort: faces and plates blurred, every frame
  checked by eye. Automatic blur misses frames and flickers, and a blur over the thing a search
  matched on hides the proof.
- Online on 2026-12-09: the `.VIVOTEK HQ` site, five cameras, among them "192 parking lot
  entrance" and "192 Dock". Check again on the day.

## Marking the picture

A real product screen is marked 產品畫面 with its capture date; a redrawn one 示意，非產品畫面
(English films: "Product screen · <date>" / "Illustration"). Sample data is marked as such.
A shortened wait carries its real duration at the moment of the cut.

## What is untested

- Whether the portal's own live streams record as cleanly as the public test clip did. Judge the
  first take of live tiles at full size before planning a film around them.
- Chrome's own recorder (`Page.startScreenRecording`, 60 fps) is not wired into the research
  browser. Until it is, the numbers above are the ceiling.
