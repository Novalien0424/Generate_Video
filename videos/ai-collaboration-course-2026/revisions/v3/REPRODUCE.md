# V3 Copilot business UI correction

Source: ui_v3.py. It reads frozen work/v2/scenes.json and shots.json; does not regenerate voice or timing.
Official references and font URLs/hashes: input/references/copilot-business/sources.json.
Runtime: existing repo Python 3.12, Chrome/Puppeteer and FFmpeg. Chinese uses installed macOS PingFang TC.

From repository root:

```sh
export VIDEO_REVISION=v3
P=videos/ai-collaboration-course-2026
PY=.venv-mv/bin/python
$PY "$P/ui_v3.py"
caffeinate -i node "$P/capture.mjs" shots S02- S04- S05- S06- S09- S10- S11- S14-01 S14-02 S14-03 S14-04 S15- S16-01 S16-02 S16-03 S17-01 S20- S22- S27- S28- S31- S35-
$PY "$P/qa_v3.py" content
caffeinate -i "$PY" -u "$P/render.py" shots --workers 2
caffeinate -i "$PY" -u "$P/render.py" burn
ffmpeg -v error -y -i "$P/renders/v3/raw.mp4" -i "$P/renders/v2/final.mp4" -map 0:v:0 -map 1:a:0 -c copy -movflags +faststart "$P/renders/v3/final.mp4"
caffeinate -i "$PY" skills/opus-video-pipeline/scripts/verify.py --final "$P/renders/v3/final.mp4" --master "$P/renders/v2/final.mix.wav" --expect-size 1920x1080 --expect-fps 30 --max-frames 24 --frame-width 960 --tp -1.5 --timeline "$P/work/v3/qa-timeline.json"
$PY "$P/qa_v3.py" frames
$PY "$P/qa.py" subtitle-check
ffmpeg -v error -i "$P/renders/v3/final.mp4" -f null -
```

capture.mjs automatically skips nonchat shots in V3 so the V2 symlinks cannot be overwritten; specifying chat prefixes is optional. render.py returns the V2 original movie path for all 76 nonchat shots. 38 chat slots now show 18 full original messages with prior context; repeated page slots intentionally hold that full message.
The 44.8px caption PNGs and exact AAC packets are reused. No time stretch, new narration, invented assistant reply, synthetic typing or provider call.
Font QA is recorded from Chrome CSS.getPlatformFontsForNode. Content QA verifies original-message text, all page substrings, dimensions, timing equality and frozen nonchat plates.
Previous V2 builders are preserved in revisions/v2-source; V1 builders remain in revisions/v1-source. Existing delivered videos are untouched.
