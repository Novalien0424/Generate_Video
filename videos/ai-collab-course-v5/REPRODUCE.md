# Reproduce V5 from sources

All commands from `videos/ai-collab-course-v5/scripts/`; `PY=../../../.venv-mv/bin/python`.
Pinned: HyperFrames CLI 0.8.186, GSAP 3.14.2 (vendored), Noto Sans CJK TC subset (OFL), FFmpeg 9.0.1,
ElevenLabs `eleven_v4` voice Yu `fQj4gJSexpu8RDE2Ii5m` (stability 0.5, similarity 0.75).

| Step | Command | Output |
|---|---|---|
| Voice batch (paid step already done; do not regenerate blindly) | `$PY build_voice_batch.py` then `python3 ~/.claude/skills/elevenlabs-v4/scripts/el.py --env-file ../../../.env plan …` / `tts …` | `work/voice/takes/*.mp3/json`, `ledger.json` |
| Voice QA | `$PY voice_qa.py [SECTION …]` (ids: re-check only those) | `work/voice/wav/`, `voice-qa.json` |
| Clock | `$PY timeline.py && python3 captions_ass.py && python3 transcript.py` | `work/timeline.json`, `narration.wav`, `captions.*`, `TRANSCRIPT.txt` |
| Picture source | `$PY build_film.py` (re-subset fonts with pyftsubset if on-screen text changes) | `hf/ch01…ch10/` |
| Checks | `./check_all.sh`, `./review_all.sh` | `work/check/`, `work/review/` |
| Sound | `$PY sound.py --sfx-only` (code SFX), `$PY extend_act.py 3` when the film outgrows an act (repeats whole bars → `work/music/act3-ext.wav`), `$PY bed_el.py` (ElevenLabs Music acts in `work/music/` → `work/bed-el.wav`; code bed `sound.py` is the fallback) | `work/sfx.wav`, `work/bed-el.wav` |
| Render | `./render_all.sh` (delivery, `--experimental-fast-capture=false`, segmented, `--resume` on failure) then `./join_chapters.sh` | `renders/chapters/*.mp4`, `renders/raw.mp4` (24,780 frames) |
| Compose | `$PY ../../../skills/opus-video-pipeline/scripts/compose.py --video ../renders/raw.mp4 --voice ../work/narration.wav --music ../work/bed-el.wav --music-db -7.8 --sfx ../work/sfx.wav --sfx-db -2.5 --subs ../work/captions.ass --subs-mode burn --fonts-dir ~/Library/Fonts --out ../renders/final.mp4` | `renders/final.mp4`, `.mix.wav`, `.compose.json` |
| Verify | `$PY ../../../skills/opus-video-pipeline/scripts/verify.py --final ../renders/final.mp4 --expect-size 1920x1080 --expect-fps 30` and `$PY qa_final.py` | `renders/qa/`, `work/qa-final.json` |

Every page of every flip is exactly 60 frames; `qa_final.py flips` measures it from the pixels.
