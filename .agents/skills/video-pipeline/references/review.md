# Review the encoded cut

Set `P` to the film directory, `FINAL` to a fresh output path and `SIZE`, `FPS` and mix targets from the brief. Run from the repo root. Existing renderers with a finished mix go straight to verification with `--master` pointing to the matching audio of record.

```sh
PY=.venv-mv/bin/python
S=skills/opus-video-pipeline/scripts
H=skills/codex-harness
"$PY" "$S/compose.py" --video "$P/renders/raw.mp4" --voice "$P/work/narration.wav" --out "$FINAL"
"$PY" "$S/verify.py" --final "$FINAL" --expect-size "$SIZE" --expect-fps "$FPS" --qa-dir "$FINAL.qa"
```

For a song use `--audio "$P/work/master.wav"` in place of `--voice`. Effects-only stems start at master zero. [Mix and offsets](../../../../skills/opus-video-pipeline/references/ffmpeg-compose.md)

- The verifier defaults to H.264/yuv420p. For a ProRes 422 HQ editing master with 48 kHz 24-bit PCM, use `--profile prores-hq`. Set `--lufs` and `--tp` for the mix. For silent films omit composition and pass `--video-only --expect-duration SECONDS`. Use exact rates such as `30000/1001`. `--expect-subtitles N` checks embedded tracks. `--expect-bt709` checks limited-range SDR tags. Confirm the actual [color conversion](../../video-code-render/references/finishing.md) separately.
- Read the report, inspect its sheet and resolve warnings against the edit. For a plain UTF-8 SRT run `"$PY" "$H/caption_check.py" "$SRT" --video "$FINAL"`. Add `--transcript "$TXT"` for clean text in the same language and reading order, including punctuation. Preview line breaks, speaker changes, significant sounds and timing in the player.
- Review the final at normal speed with sound when available. Then try the critical passage muted at viewing size. What did the viewer see, in what order, and what could they infer incorrectly? For a new look, a fresh viewer can test that question without seeing the intended answer. Compare revisions to the previous version. Report the method used, including any missing listening or playback pass.

For a [feature introduction](feature-intros.md), give a fresh viewer only the intended picture, sound and visible page copy. Play through once without interruption. Ask “What happened?” before offering any prompts. Did they connect the outcome to the request and explain the product’s part? What did they have to guess? Test the opening alone with another fresh viewer when the setup is in doubt. Stop before the demonstration and ask what matters and why. Restore missing context or narrow an overstated claim. Compare pace and preference separately. [Other product films](product-films.md#review-the-export)

### Check small-player text

Open [Cut review](../../../../skills/codex-harness/player_review.html) locally at 100% zoom. Load a browser-compatible cut and optionally its predecessor. Set the actual slot and fit. Check the first frame, one pass, then three plays for a loop. Switch A/B under the same settings. Check the elapsed time and dropped frames before judging rhythm. Recheck suspect playback in a native player.

[screen_reads.py](../../../../skills/codex-harness/screen_reads.py) saves the visible crop at entry, midpoint and the last displayed frame before exit. Use a JSON list of expected lines. Each box is left, top, right, bottom as fractions of the displayed picture.

```json
[{"text":"Live view","start_s":8.6,"end_s":10.1,"box":[0.40,0.12,0.66,0.29]}]
```

```sh
"$PY" "$H/screen_reads.py" "$FINAL" "$READS" "$SHEET" --size 384 --ocr eng
```

For a website player, replace `--size 384` with the measured slot and fit, for example `--slot 342x257 --fit cover`. Boxes still refer to the full picture. Centered `cover` trims edges and `contain` adds space. Partial and missing reads fail even without OCR. Inspect the sheet, then check the actual page for object position, masks, controls and captions. Test paused, playing, reduced motion and the loop seam where applicable. Record any untested page behavior.

Omit `--ocr eng` for a visual sheet alone. Local Tesseract checks one line per crop. A `contrast_retry` follows an empty result. Read the original samples, including punctuation, contrast and nearby icons. Check that a learner can read a value when making the decision, even if it appears larger in the recap. Check the surrounding movement for collisions between samples. If the declared hold starts during a fade, fix the timing or shorten the stated hold. A correct reading of one line says little about comprehension of the edit.

## Inspect a disputed moment

Audio correlation only measures the mix against the master. Check the pictured action against the intended word, hit or pause. Use fresh output names. Times are seconds on the final file clock.

```sh
"$PY" "$H/cue_frames.py" --video "$FINAL" --at "$CUE" --out "$FINAL.qa/cue.png"
"$PY" "$H/cue_frames.py" --video "$FINAL" --span "$IN" "$OUT" --out "$FINAL.qa/move.png"
```

`--at` shows the previous, displayed and next frames. Repeat it for several cues. `--span` includes the displayed start and excludes the end. Inspect every frame around a short suspect move. For longer spans `--step N` samples every Nth frame plus the last. Review occlusion, collisions, one-frame defaults and final position. [compare_source.py](../../../../skills/codex-harness/compare_source.py) distinguishes aligned takes using the same unchanged textured detail. A tie is inconclusive.

For a cropped still opening into motion, [align the two shots](recorded-timing.md) and inspect both sides of the cut. Check whether another moving or brighter subject draws the eye away.

For a steady control, crop the same region from two originals. Include complete glyphs on both sides. [state_change.py](../../../../skills/codex-harness/state_change.py) checks every displayed frame against those references. Use fractional picture coordinates and up to 96 frames. Inspect the sheet. For tiny numerals try `--detail` to compare in a 1920 × 1200 preview. Check that moving the cue one frame fails. If a value and count change together, compare both. A highlight can preserve the count while dimming the input. Normalized correlation can miss that change. Review moving crops, dissolves and loading states separately.

```sh
"$PY" "$H/state_change.py" "$FINAL" "$BEFORE" "$AFTER" "$SHEET" \
  --span 4.1 5.1 --at 4.6 --box 0.55 0.70 0.79 0.81
```

For local Apple playback issues on macOS 27 with Swift 6.4, run `caffeinate -i swift "$H/playback.swift" "$FINAL"`. The [muted AVPlayer probe](../../../../skills/codex-harness/playback.swift) runs in real time and reports observed presentation times and waits. Compare them with the expected cadence. Sampling can miss buffers under load. Use full decode to establish file integrity and listen separately.

When available, video understanding can sample a permitted file sparsely, then inspect a short interval with audio. Local paths can trigger uploads. Keep restricted material local. With local tools inspect decoded frames, extract the final audio for listening where supported and measure the signal. An ASR match checks words only.
