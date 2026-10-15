# QA of a restyled take

Automatic checks decide PASS / WARN / FAIL for attention, never an automatic paid re-roll. A human looks at
the sheet and the clip before anything is promoted.

## `qa.py` metrics (per shot, take vs guide, 480x270 grey)

| Metric | What it catches | Threshold (provisional) |
|---|---|---|
| drift_frames (from conform) | model changed the length | must be 0 after conform; anything else FAIL |
| planned cut offset | a cut moved off its frame | strongest change within +-2 frames must sit on the planned frame |
| extra cuts | model inserted cuts | change > 6x median where the guide has none -> WARN |
| edge NCC mean / min | composition, pose or layout drift | mean >= 0.55, min >= 0.35 |
| motion correlation + lag | gesture timing drift (mouth, taps, hits) | r >= 0.6 and no better lag (gain > 0.1); skipped for near-static shots |
| flicker excess | temporal instability | std of luma change minus the guide's <= 2.0 |
| text OCR | mangled on-screen words | all expected words read by tesseract |

Calibration so far: synthetic only (an identical take scores 1.00; a heavy colour/blur/grain restyle 0.88-0.98;
a mirrored take 0.0-0.35; a 5-frame drift FAILs on cuts). A real photoreal restyle changes texture and light far
more, so **recalibrate edge thresholds on the first real takes** (note the values of takes the user accepts) and
record the new numbers here with the date.

Verdict: FAIL on a moved planned cut, a structure failure, or any retime; WARN on extra or softened cuts (a cut
the model turned into a morph: change under 3x the median or under a quarter of the guide's), on a tail clone/trim
within tolerance for timing-locked models, or on any shot WARN; else PASS. Content-aligned takes (Seedance) are
judged after alignment. qa, promote, repair and qa_face refuse a take conformed against an older version of the
plan (segment digest stored in conform.json).

## Face checks (`qa_face.py`, optional, run with `~/.venvs/restyle-qa/bin/python`)

| Check | How | Threshold (provisional) |
|---|---|---|
| mouth (singing shots, face >= 12 % of frame height) | mediapipe inner-lip opening / face height per frame, take vs guide: Pearson r, best lag | r >= 0.6 and lag 0, else `repair.py lipsync` |
| identity | AuraFace (Apache-2.0) cosine vs the look's approved photoreal ref, every 3rd frame | >= 0.45 pass, 0.35-0.45 review, < 0.35 fail; std <= 0.05 |

Models: `~/.cache/render-to-real/models/face_landmarker.task` (Google) and `auraface/glintr100.onnx` (fal/AuraFace-v1).
mediapipe 1.0.1 crashes on this Mac (graph service); the env pins `mediapipe<0.11` (0.10.35 works). Frames must be
writable arrays. Faces from behind and wides are skipped by design.
Synthetic calibration: a contrast-only change scored mouth r 0.86 and identity 0.63 against the CG ref; heavy
temporal noise dropped detection to 43/57 frames.

## Human review (always)

- `qa/<plan>_<seg>_<label>.jpg`: guide | take for the first, middle and last frame of every shot.
- Watch the conformed segment at full speed with the song (`assemble.py --src restyled` for the stretch).
- Check what metrics can't: identity across shots and segments, age and wardrobe per look, hands and fingers,
  the mole under her left eye, mouth shapes on sung notes, crowd faces, signage legibility (should be illegible),
  CG look leaking (plastic skin, flat silhouettes).

## After review

- Accept: `conform.py promote` (selected shots), then rebuild and run the project's verify.
- Reject: write down the defect and its likely cause (reference, prompt, guide, model), fix the input, and
  quote a new take. A re-roll is a new paid job and needs its own approval.
