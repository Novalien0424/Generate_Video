# File formats of a course

Every file the kit reads or writes, with the rules its tools check. `templates/` holds a filled example of each
hand-written file (a two-scene film about reading a weather map).

## Contents

1. The course folder · 2. course.json · 3. SCRIPT.md · 4. FACTS.md · 5. STORYBOARD.md · 6. Takes ·
7. timeline.json, cues.json, captions · 8. captions.en.txt · 9. bed-map.json and sfx-events · 10. chapters.json ·
11. Group projects · 12. Renders and delivery · 13. Revisions

## 1. The course folder

```
<course>/
  course.json  BRIEF.md  TREATMENT.md  COURSE.md  AGENTS.md      made by new_course.py
  media/photos/  media/footage/                                   pictures and recordings the films may show
  work/                                                           course-wide work (fact-check reports, kit sheet)
  <unit>/                                                         one film (u01, intro, 03-maps …), made by new_unit.py
    SCRIPT.md  FACTS.md  STORYBOARD.md  captions.en.txt
    TRANSCRIPT.txt  TRANSCRIPT.en.txt                             written by timeline.py / captions_en.py
    work/voice/batch.json  segments-meta.json  takes/            voice_batch.py, the paid voice step
    work/voice/voice.log  paid-<time>/                            voice_batch.py --unchecked; takes set aside by voice.sh
    work/voice/qa-inputs.json  qa-report.txt                      voice_qa_inputs.py, voice_qa.py
    work/voice/takes/<take>.pre-fade.mp3                          fix_tails.py (the take before its tail fade)
    work/STORYBOARD-NOTES.md  STORYBOARD-RULINGS.md               storyboard writer, director
    work/timeline.json  cues.json  captions.json|srt  narration.wav   timeline.py
    work/captions.en.srt  chapters.json                           captions_en.py, chapters.py
    work/bed-map.json  sfx-events-<G>.json  bed.wav  sfx.wav  sound-report.json   director, builders, sound.py
    hf/<G>/                                                       one HyperFrames project per group
    hf/filmkit.py  FILMKIT.md  FILMKIT.ready                      the film kit (optional; builder-brief.md)
    renders/<unit>-delivery.txt                                   deliver.py, only when stand-in pictures were allowed
    renders/groups/<G>.mp4  raw.mp4  <unit>-final.mp4  qa/        deliver.py, review_pack.py
```

The kit's scripts find the course by `--course PATH`, else `COURSE_ROOT`, else the nearest folder at or above the
working directory that holds `course.json`. A unit is a folder name of letters, digits and hyphens.

## 2. course.json

JSON. Every key is optional; the kit's defaults (`scripts/coursekit.py`, `DEFAULTS`) fill what is missing, and a
nested object is merged key by key. `templates/course/course.json` lists them all with a `_doc` line.

| Key | Used by | Meaning |
|---|---|---|
| `title`, `language` | new_course, hfkit | course title; the `<html lang>` of every picture (default `zh-Hant-TW`) |
| `voice.provider` | voice.sh | `"elevenlabs"` or `"free"`; absent: ElevenLabs when there is a voice_id or a key, else free |
| `voice.free_voice` | voice.sh | the free narrator, `ENGINE:VOICE`; written at the first free recording, so later units keep it |
| `voice.voice_id` | voice_batch | the narrator's voice id on the paid voice service; empty = the paid route refuses |
| `voice.model_id`, `language_code`, `output_format`, `stability`, `similarity_boost` | voice_batch | the request settings |
| `open_mark` | voice.sh | a script holding this mark (default `待實測`) is not recorded |
| `lint.hanzi_range` | lint_script | `{"<glob over unit names>": [min, max]}`, first match wins; a narration outside it is a WARN |
| `captions.vocab` | timeline | words a caption line must not split (jieba's dictionary is simplified Chinese); a name of several words (`Eagle Eye Networks`, `root cause`) goes here too, or its words can land on two captions |
| `captions.tracks` | deliver, splice_tail, patch_groups | `[{lang, title}]` of the Chinese and English subtitle tracks |
| `media.footage_dir`, `photos_dir` | hfkit | folders (relative to the course) of recordings and pictures |
| `media.detections` | hfkit | a detector run's JSON (`{"pictures": {id: {"detections": [{box, label, score}]}}}`) |
| `media.top_crop`, `pixelate`, `pix_block` | hfkit | px always cropped from a recording's top; extra pixelation per source file |
| `fonts.dirs`, `fonts.bold|black|medium|mono` | hfgroup, chapters | where the four faces are found (Noto Sans CJK TC, JetBrains Mono) |
| `python` | hfgroup | the interpreter beside which `pyftsubset` lives (default: the one running hfgroup) |
| `engine` | hfgroup, deliver | the pinned HyperFrames package (default `hyperframes@0.10.21`) |
| `chapters.style`, `chapters.font` | chapters | colours and sizes of the chapter line; which face it uses |
| `delivery.size`, `fps`, `music_db`, `sfx_db` | deliver | expected picture; bed and effects levels at the mix |
| `fact_check.model`, `effort`, `max_tokens` | fact_check.sh | the API model (default `fable`, `high`) |
| `fact_check.brief`, `sheets`, `local_only`, `out_dir` | fact_check.sh | the prompt file, the course fact sheets attached every time, globs never attached, where reports go |

## 3. SCRIPT.md

```
# 看懂天氣圖                                   ← the unit title (TRANSCRIPT.txt, the title card)
<!-- one idea; sources; what the film owns -->

## S01 | 先猜
EMOTION: curious, light
PEAK: question | 那條線是什麼？ | 等一下揭曉     ← tag | phrase (exactly once in NARRATION) | where it pays off
GUESS: 那條線是什麼？                          ← optional; the narration ends on its question
NARRATION:
打開一張天氣圖，……那條線是什麼？
VISUAL:
English description of the picture; on-screen strings in `code`.
```

Scene ids `S01`, `S02` … (an insert keeps its neighbour's number and adds a letter: `S03T`). NARRATION is one
paragraph of spoken Traditional Chinese: full-width punctuation, numbers written as read aloud. `lint_script.py`
ERRORs: a PEAK phrase not exactly once in its narration, a malformed PEAK line, a scene without EMOTION / NARRATION /
VISUAL, a storyboard cue not in its scene's narration. WARNs: number + 塊 (heard as money), number + 行, half-width
punctuation or digits in narration, a GUESS scene not ending on a question, a length outside `lint.hanzi_range`.

An open figure is written as 【待實測：what must be measured】 (course.json `open_mark`) and listed in FACTS.md under
"Runs needed"; `voice.sh` refuses to record while one is left.

## 4. FACTS.md

Free Markdown with one table the fact checker reads: scene · what is said · the value in the record · the record
(file and key, or URL and date read). Then "Runs needed" (one line per open figure: what to run and where the
result goes) and, last, the language pass summary.

## 5. STORYBOARD.md

Front matter between `---` lines:

```
---
fps: 30
groups: A = S01–S03 · B = S04–S06          ← one HyperFrames project per group; a group may come back for
                                             another segment (A = S01–S03 · T1 = S03T · A = S04)
chapters: … : 開場 film 0:00 · 等壓線 S02 b1  ← name + (film 0:00 | Sxx bN), 4–6 chapters, each >= 10 s
---
```

Then one section per scene:

```
## Scene S01 — 先猜
- group: A
- pad_after: 3.0                ← silent seconds after the narration (3.0 after a GUESS)
- lead_in: 0.3                  ← optional: move this scene's start earlier (a whole multiple of 0.1 s)
- transition_in: how the first picture grows out of the last one

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| b1 | 「打開一張天氣圖」 | tablet | lands with the map | in from bottom | — |
| b2 | (pad) | ring | fills | — | — |
```

The cue column is a verbatim quote of that scene's NARRATION in 「」 (short, unique in the scene, in spoken order) or
`(pad)` (0.3 s after the narration ends). `timeline.py` stops the unit before writing anything if a cue is missing,
ambiguous or out of order. Inside a table cell `\|` is a literal pipe. `storyboard_strings.py` lists every `code`
string that neither SCRIPT.md nor the kit's library.md and builder-brief.md give (exit 1 when there is one).

Beside it, `work/STORYBOARD-NOTES.md` (the writer's notes: groups and frames, decisions, strings shortened or
split, VISUAL against NARRATION, new elements, a closing "For the director" list) and
`work/STORYBOARD-RULINGS.md` (the director's ruling on each item of that list). A ruling wins over a note; both
are read by the builders of the groups they name. See `storyboard-writer.md`.

## 6. Takes

`<unit>/work/voice/takes/<unit>-Sxx.mp3` and `.json`, one per scene, written by the paid voice step
(`skills/elevenlabs-v4/scripts/el.py tts`). The JSON holds `clean_text` (the narration as spoken, audio tags
removed) and `clean_timing` (`[{char, start, end, coverage}]`, seconds from the take's start). `batch.json` (from
voice_batch.py) is the request list: one item per scene with `id`, `text` and the voice settings.

## 7. timeline.json, cues.json, captions

Written by `timeline.py`; read-only for everyone else.

- `timeline.json`: `unit`, `title`, `fps`, `total_f`, `total`, `audio`, `lead`, `tail`, `groups` (`{id, scenes,
  start_f, dur_f, start, dur, segments: [{film_start_f, src_start_f, dur_f, scenes}]}`) and `scenes` (`{id, title,
  group, start_f, dur_f, start_f_in_group, start, dur, speech_start(_local), speech_end(_local), pad_after, take,
  take_at(_local), take_dur, clean_text, char_times(_local)}`).
- `cues.json`: a list of `{id: "S01-b03", scene, group, beat, kind: "quote" | "pad", cue, char, t, frame, t_end,
  t_local, frame_local, t_group, frame_group}` (`t`, `frame`: the film clock).
- `captions.json` and `captions.srt`: clause-level Chinese captions from the character times, at most two lines.
  They and `TRANSCRIPT.txt` join the letters the script spaces for the voice ("V L M" → "VLM", `despace.py`);
  `timeline.json` keeps the spoken text. The English captions are written separately and were never affected.
- `narration.wav`: 48 kHz 16-bit stereo, exactly `total_f / fps` seconds.
- `timeline-before-inserts.json` (optional, copied by hand before inserting scenes): the basis that `verify()`
  compares against, so a group's render stays valid when an insert is added.

## 8. captions.en.txt

One line per English caption: `FIRST[-LAST]<tab>text`. FIRST and LAST are 1-based numbers of the Chinese captions in
`work/captions.json`; the English caption takes their span. ` | ` splits a span into several captions timed in
proportion to their length. Every Chinese caption is covered exactly once, in order; `#` starts a comment.
`captions_en.py` fails on a gap, an overlap, a line over 42 characters after wrapping to two lines, or more than
20 characters a second.

## 9. bed-map.json and sfx-events

- `work/bed-map.json` (the director, from a `draft_bed_map.py` draft): `{"start": "out", "changes": [{"cue":
  "S01-b01", "state": "normal", "why": …}]}`.
  States: `out`, `sparse`, `normal`, `drive`, `resolve` (final). Times come from cues.json.
- `work/sfx-events-<G>.json` (a group's `G.write_sfx()`): `[{t, kind, note, scene}]`, `t` in film seconds. Kinds:
  stamp confirm strike step chime delay tap whoosh slide write flap tick pop. `sound.py --make-basis` (once, before
  inserts) writes `sfx-basis.json` so that older events files are re-timed onto a changed timeline.

## 10. chapters.json

`work/chapters.json` (from `chapters.py`): `{"chapters": [{"title", "start"}], "style": {colours, sizes, "font": "<path>"}}`.
`deliver.py compose` burns the thin chapter line when the file exists and marks the final file with the same
chapters.

## 11. Group projects

`<unit>/hf/<G>/` is made by `hfgroup.py new` and owned by its builder: `build.py` (from `py/build_template.py`;
it imports `py/hfkit.py` from the kit through `COURSE_KIT_PY`) writes `index.html` and `compositions/*.html`;
`assets/desk/` (the kit's lib), `assets/fonts/` (subsets and `metrics.js`) and `assets/narration.wav` are copied
or cut by `hfgroup.py build|sync`. Review output goes to `review/` and `stills/`. `AGENTS.md` and `CLAUDE.md` in
the project point builders at the kit.

## 12. Renders and delivery

`deliver.py`: `renders/groups/<G>.mp4` (delivery renders), `renders/groups/parts/` (frame-exact cuts of split
groups), `renders/raw.mp4` (the joined picture, exactly `total_f` frames), `renders/<unit>-final.mp4` (voice, bed,
effects, two soft subtitle tracks, chapter marks), `renders/qa/` (verify output). `review_pack.py` adds
`renders/qa/pack/` (stills, contact sheets, phone sheets, motion strips; `work/review-strips.json` names the strips:
`{"<name>": "<cue id>"}`).

## 13. Revisions

A revision of a published film lives in `<unit>/work/rev-YYYY-MM-DD[-topic]/`: `REVISION.md` (the proposal, format
in `templates/briefs/reviser.md`), `before/` (copies taken before anything changed), and the voice QA report.
`apply_revision.py` reads sections 2 and 3 of REVISION.md. See `revisions.md`.
