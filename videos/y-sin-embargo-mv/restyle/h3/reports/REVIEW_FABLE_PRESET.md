# Review of PRESET_DECISION_2026-10-06 (draft of 05:15)

Reviewer: Fable, 2026-10-06. Read-only: I inspected the contact sheets, run records, logs, frames in
`~/ComfyUI-H3/output/h3/`, the scoring code and the ComfyUI build; I ran no generations. Tags:
[observed: file] = I looked at it; [verified: URL] = checked against the source; [reported: URL] = search
result I did not open; [inference] = my reasoning.

Paths are relative to `videos/y-sin-embargo-mv/restyle/h3/` unless absolute.

## 1. Judgement

The direction is right (a LoRA-accelerated Ref2VA pass, not 20-step finals, on this Mac), and the measurements
are real and well logged. But the recommendation is not yet earned by the evidence:

- **The "20 steps does not fit 107 frames in 32 GB" conclusion is wrong as stated.** The four OOMs hit a
  self-imposed cap: ComfyUI was launched with `PYTORCH_MPS_HIGH_WATERMARK_RATIO=1.0`, so the allocator stops at
  24.96 GiB = 1.0 x the 26.8 GB recommended working set; PyTorch's default is 1.7. Every OOM record says
  "MPS allocated 23.92 GiB ... max allowed 24.96 GiB, tried to allocate 1.09 GiB" [observed: runs/N05_base20e_*.json;
  research/local/h3/COMFY_MPS_AND_DRIVE_MODES.md:243 sets the ratio to 1.0 "first runs only"] [reported:
  https://docs.pytorch.org/docs/2.8/mps_environment_variables.html]. The run was 1.1 GiB short, not 10 GiB
  short. Section 3 gives the fixes. This also means the Acc8 memory risk on 141-209-frame shots is probably
  solvable the same way, which changes the film plan.
- **One shot, one seed, one character, one lighting condition is not enough to pick the film preset.**
  N08 is a 56-frame single-character night close-up. The film is 62 shots, 15 of them two-character, 34 longer
  than 73 frames, and 38 of them in interiors or a grand hall that have not been tested at all
  [observed: refsets/*.json]. The framing comparison rests on one sample where the two 20-step variants are
  tight and Acc8 is not; section 4 argues the tightness is probably text+reference driven and cheaply testable.
- **The identity numbers quoted as a tie (0.66 vs 0.67) are within noise, and the metric rewards the exact
  failure mode seen in every preset** (her face turning to the camera in the second half of N08), see section 5.
- **Three defects appear in every preset and are not in the draft:** no visible rain in any output of the rain
  segment, the eyeline/face turning frontal after frame ~40 of N08, and object errors (piano accordion for the
  bandoneon, an instrument that changes mid-shot in N05). These matter more to the film than 3 vs 8 vs 20 steps.
- A real, periodic 17-frame seam exists in every TaoMate run (ratio 1.3-1.7, a step not a glitch) and matches an
  open ComfyUI issue whose candidate one-line fix is still absent from this build (section 6).

Bottom line: **do not start the ~5.5-night film pass yet.** Spend one to two nights on the tests in section 8
(memory cap, framing/eyeline levers, non-street shots, seed spread, LoRA speed). Acc8 will very likely survive
as the film preset, but the prompt, control and memory settings it runs with should change first.

## 2. MUST-FIX (in the decision, before any film pass)

### M1. Re-state the memory finding and test the cap before ruling out anything
- Evidence: all four N05 20-step failures are "max allowed 24.96 GiB" with 23.92 GiB allocated and a 0.56-1.09 GiB
  request [observed: runs/N05_base20.json, N05_base20e_cff.json, N05_base20e_split.json, N05_base20e_end1.json].
  The split run finished samp1 (10 steps, 4,424 s) and died in samp2; the end1 run died inside samp1 after
  3,792 s (about step 9). Same graph, different failure points: the peak is marginal and allocator-cache
  dependent, not structurally 10 GB too big [inference].
- TaoMate at the same 107 frames and the same 864x480 completed with the same 26 GB footprint
  [observed: runs/N05_taomate_cn1.json]; steps do not change activation size, so the 20-step graph is not
  fundamentally bigger; the LoRA-free path even runs lighter per step (see S3).
- Fix order, cheapest first (all untried): (1) `PYTORCH_MPS_HIGH_WATERMARK_RATIO=1.15` (28.7 GiB) on the ComfyUI
  launch, with the memlog watchdog killing the process if swap used exceeds ~22 GB or system free memory
  falls under 5% for 60 s; the process already runs at 24-26 GB with 12-16 GB swap, so 1.1-2 GiB more is paging,
  not a cliff [inference]; (2) split sampling every 4-5 steps rather than 10, since each `/free` empties the
  allocator cache; (3) `--reserve-vram 4` is on the launch line [observed: `ps`]: at SHARED vram state it mostly
  affects ComfyUI's loading decisions, but drop it to 2 for a one-run check; (4) a temporal split of the latent
  (see S6). Do **not** use ratio 0.0: it removes the limit entirely and the kernel, not PyTorch, then decides
  what dies [reported: same docs page].
- Until (1) is measured, the draft's "No 20-step finals" should read "no 20-step finals *under the current cap*".

### M2. The preset choice needs at least these data points before committing nights
1. Acc8 on N04-N07 (running): confirm 107 frames fit, and look at the two-character staging, the instrument and the
   crowd in N04 at 8 steps, not 3.
2. Acc8 N08 with two more seeds: the between-seed spread of the identity median. One seed cannot support "0.66 vs
   0.67".
3. One shot each from the untested shot classes: an apartment interior (S15, 107 f, 1 char), the livehouse singing
   close-up (S27, 124 f, `sing` picture), the grand hall (N16, 73 f), and an extreme wide with no character (S01,
   141 f). Interiors have many flat planes (walls, table tops): if the "pillar vanishes" behaviour of N08 repeats on
   a kitchen wall, the layout problem is general, not a street quirk.
4. The longest shot (S50, 209 f, or S10, 192 f, two characters) at Acc8 with M1's cap raised. 1,067 grid frames
   (19% of the film) are in the six shots over 124 frames [observed: refsets].
5. The framing/eyeline A/B of section 4 on N08 (three runs of ~30 min).

### M3. Rain is missing from every output of the rain segment
- Blender N04-N08 show heavy rain streaks; no H3 output (TaoMate, Acc8, either 20-step) shows falling rain; only
  wet pavement [observed: reports/*/N0*_sheet.jpg, scratchpad n08_presets.jpg]. The prompt says "night, rain",
  "rain on her lashes"; the depth control cannot carry rain.
- Fix: composite the Blender rain layer in post (a rain-only pass with alpha, screened over the H3 frames with a
  1 px blur), as the postcard is already composited. It is deterministic and identical across presets and
  retakes. Prompting "heavy visible rain streaks in the lamp light" is the fallback and will vary per shot
  [inference].

### M4. Eyeline and head turn are not held
- N08 Blender: she looks frame-left for the whole shot. All presets hold that for frames 0-28 and turn her toward
  the camera at 42-55 [observed: n08_presets.jpg rows 2-5]. With the head blurred out of the depth (tools/
  depth_to_control.py) the control carries head position and size but no orientation, and two frontal face pictures
  pull the face to the lens [inference, consistent with LongTake's "face-only refs pull toward a close-up",
  research/local/h3/CHARACTER_CONSISTENCY.md:111].
- The one no-head-blur run (`taomate_cn13_nohb`) kept her more in profile at frames 0-28 at no identity cost
  (0.528 vs 0.544 median, within noise) [observed: reports/taomate_cn13_nohb/N08_sheet.jpg, REPORT.md]. Test
  no-blur (or half-radius blur) with Acc8, and put `face_34` before `face_front` in the picture order on
  profile/three-quarter shots.

### M5. Objects and staging
- Hai's bandoneon is drawn as a piano accordion with a keyboard in N04 and in N05 frames 26-53, although the
  body picture shows a button bandoneon [observed: reports/taomate_cn1/N04_sheet.jpg, N05_sheet.jpg,
  refs/hai_body.png]. In N05 the instrument becomes a red object by frame 80 [observed: taomate_stage/N05_sheet.jpg].
  In N07 the stretched bellows in the depth become a red scarf flying out horizontally at frames 28-42
  [observed: taomate_cn1/N07_sheet.jpg]. Hai is seated behind the stool in N04 while the depth has him standing
  [observed: N04_sheet.jpg].
- These are TaoMate (3-step) results; re-judge at Acc8. If they persist: name the instrument in the detailed
  description every time it is visible ("a square button bandoneon, no keyboard"), and give the stretched-bellows
  frames a sentence. The crowd with umbrellas in N04 is in the depth (background silhouettes) and is fine.

## 3. The 20-step OOM: causes and fixes not yet tried

Ranked by cost; (a)-(c) are each one run.

a. **Raise the watermark ratio to 1.15-1.25** (see M1). The missing headroom is about 1 GiB.
b. **Split more often** (every 4-5 steps). The split run proves `/free` between halves works; the failure moved
   from step ~9 to step ~13, which smells like cache growth, not a fixed peak [inference from the two failure
   times in runs/N05_base20e_split.json and N05_base20e_end1.json].
c. **Drop the LoRA-on-GGUF transfer** (speed, not memory; see S3), and set `patch_on_device` only if memory allows.
d. **Temporal latent split**: a community node splits the H3 latent into segments for sampling in limited VRAM
   [reported: https://github.com/bbaudio-2025/Comfyui-MiniMax-H3-LatentSplit]. Unverified by me; worth reading
   its code before relying on it. The seam risk is identity drift between segments; with depth control and the same
   references the seam should mostly be texture [inference].
e. **ControlNet-Union v1 patch** (5 control blocks instead of 10) is smaller, but v1 has fewer modalities and a
   different config; a wrong config loads silently and produces garbage [observed: scratchpad cn2.md lines 23-33].
   Last resort.
f. **Lower resolution** (768x432, -21% tokens) hurts identity, which the research already flags as the main
   risk at 0.41 MP. Not for character shots; acceptable for the four no-character shots if they are the ones that
   do not fit.
g. **Q3 quant**: saves ~1.5-2 GB of weights at a quality cost the research rejects for identity. Not worth it when
   (a) is untested.
h. **Control-latent cache**: the `ctl` stage costs 214-367 s per shot (3.5-6 min) and is recomputed per preset
   [observed: runs]. Cache it per shot (it depends only on the depth video and canvas). Over 62 shots that is ~4 h
   per extra pass. Time, not memory.
i. **Chunked feed-forward** was tried (chunk 4) and still OOMed with higher swap [observed: N05_base20e_cff.json].

Is 20 steps worth it anywhere? Per step the base model is *cheaper* than the LoRA presets (132-146 s/step vs
179-190 s/step at 56 frames, see S3), so 20 steps is 2.0-2.5x Acc8 per frame, not 1.8x as the draft's per-frame
numbers imply (53-58 s/frame vs 31.6). At close range its skin reads best on the sheet [observed:
n08_presets.jpg, rows 4-5 vs 3]. If the framing fix in section 4 works for 20 steps, a 20-step pass on the ~17
close/medium-close shots (<= 73 frames, about 1,100 grid frames) costs roughly 15-18 h, i.e. +1.5-2 nights, and is a
defensible "hero" option. Decide after the A/B, not now.

## 4. Framing drift and the vanished pillar

What the sheet shows [observed: scratchpad n08_presets.jpg, the three N08 sheets]:
- Frames 0-28: the depth silhouette has her head spanning roughly the upper 20-60% of the frame, left of centre.
  Acc8 matches that scale and position. Both 20-step variants (CN end 0.6 and 1.0) fill the frame with her face,
  about 1.6x too tight. TaoMate is looser than the depth (head ~30-55%) with a streetlamp parked on top of her head
  in N06 and N08 (a composition tic).
- Frames 42-55: all presets converge on a similar medium shot, while the depth at 55 has her larger and cut at the
  top of frame. So "Acc8 follows the depth" holds for the first half of one shot; in the second half nobody does.
- CN end 0.6 vs 1.0 changed nothing about the 20-step tightness: scale is decided in the first steps and the depth
  silhouette size is under-weighted against text and references [inference].

Likely causes, in order: (1) the prompt's shot-size words ("A close shot, 85 mm lens, three-quarter") in every shot,
generated from the shot list [observed: prompts/N08.txt]; (2) two face close-ups as Pictures 1 and 2 pulling the
frame toward a close-up (LongTake, cited above); (3) the Acc LoRA (parallel-decoding distillation) weakening text
adherence, which would make it *look* like better control following [inference]; (4) flat, constant-depth regions
carry no object identity: the right-third pillar in N08 is a mid-gray rectangle, and H3 put mid-distance street
there, which honours the depth value and ignores the object [observed: N08 depth tiles vs h3 tiles].

Cheap tests (one variable each, N08, Acc8, ~30 min per run):
1. Remove "A close shot, 85 mm lens" (keep eyeline and camera move) and let the depth set the scale. Run it on
   20-step too if a 20-step hero option is wanted.
2. Picture order `body, face_34, face_front` for medium/wide shots; `face_34, face_front, body` for
   profile/three-quarter close-ups.
3. No head blur (M4).
4. A per-shot layout sentence from the Blender set: "A concrete arcade pillar fills the right third of the frame,
   close to the lens and out of focus." The location paragraph says "covered arcade" but never where the pillar is.
5. Control strength 1.3 only for the first 30% of steps (`start/end_percent`), not throughout; the cn13 run changed
   little at 3 steps.
6. Gray control at low strength: Union 2.0 supports Gray (luminance video) [observed: scratchpad cn2.md line 25,
   61]. It would carry the pillar and the rain, but also the CG face shading, so mask the heads to mid-gray exactly
   as the depth is blurred. The KJ apply node takes one control video, so this is depth *or* gray per run, or a
   hand-composited single image (e.g. depth with the pillar's edges drawn in); two control branches would double the
   13.5 GB patch and will not fit. Test gray alone at 0.4 on N08 once; if it holds the pillar without CG leakage,
   consider it for shots whose layout is mostly flat planes.

## 5. Identity scoring

- The scorer is insightface buffalo_l cosine against the averaged template of `face_front`+`face_34` of the look,
  every 3rd frame, faces >= 48 px, no yaw filter, PASS = median >= 0.50 and p10 >= 0.35 [observed: tools/faceid.py
  lines 6-9, 65-87]. The research proposed a |yaw| <= 45 deg validity filter and a margin against the other
  character's template [observed: research/local/h3/CHARACTER_CONSISTENCY.md:494-520]; the yaw filter is not
  implemented and the margin is computed but never shown in the night table.
- Consequences: (1) profile frames depress p10 and frontal frames inflate the median, so a preset that turns her
  toward the lens (the M4 fault) scores *better*; the Acc8-vs-20-step comparison is confounded with the framing
  fault. (2) With 19 samples and per-frame std 0.088, the median's standard error is about +/-0.025; between-seed
  spread is unmeasured. Differences under ~0.05 are noise: 0.656 vs 0.665 is a tie; 0.656 vs 0.544 (TaoMate) is
  probably real; 0.587 (20-step end 1.0) vs 0.656 is borderline.
- The 0.54-0.67 range is where the community lands for H3 Ref2VA with a face picture (0.60-0.75 mean, 0.52 worst)
  [observed: CHARACTER_CONSISTENCY.md:110-119]; nothing is alarming, nothing is exceptional.
- Mole side is right in every preset (her left cheek, image-right when she faces the lens; the master also has a
  second small mark near the mouth, which some frames reproduce) [observed: master/hsiaoyun_MASTER.png vs the N08
  h3 tiles]. Hai's hair, scarf and jacket are consistent in N04, N05, N07 [observed].
- Recommended gate for retakes (film pass): score only |yaw| <= 45 deg frames for median/p10; report the margin for
  every two-character shot (it would have caught the N05 swap, which the metric reported as her median 0.007 while
  the sheet shows two Hais); PASS stays median >= 0.50, p10 >= 0.35, margin >= 0.10; for the ~17 close/medium-close
  shots require median >= 0.60. Also score each shot against the *master* once, to catch reference drift.
- Back view and small faces: n/a is correct for the scorer; replace it with a wardrobe/hair check (dress-region
  colour against the body picture) plus an eye check. The N05 "her id 0.008" row is Hai's face scored against her
  template and should print n/a; the staging.json rule in night_report.py handles that only if the entry existed at
  report time [observed: night_report.py identity()].

## 6. The 17-frame seam

- I recomputed the per-frame differences from the output PNGs. In N05 (taomate_stage) every one of the six
  boundaries is a clean spike: (prev, boundary, next) = (2.4, 4.0, 2.6), (2.9, 4.4, 2.7), (1.3, 2.8, 1.2),
  (1.2, 2.6, 1.1), (1.9, 3.4, 2.0), (1.3, 2.6, 1.0); N04 and N06 show the same at every boundary; the luminance
  step at the boundary is small and negative every time (-0.1 to -0.2 on 0-255) [observed: computed from
  ~/ComfyUI-H3/output/h3/N05_taomate_stage, N04_taomate_cn1, N06_taomate_cn1]. The difference image at a boundary
  (N05 f55->f56) is a faint whole-frame texture change, i.e. the grain re-rolls and the image shifts slightly at
  each latent block; it is a step, not a one-frame glitch, so neighbour-blending will not hide it
  [observed: scratchpad review_boundary.jpg].
- It is mild (no dark frames; 2.6-4.4 vs 26-34 in the reported severe form), but it is periodic at 1.4 Hz and will
  read as "breathing" on static holds. Nobody has watched it yet; watch `reports/taomate_cn1/segment_preview.mp4`
  on N06 (a static frontal) before deciding it is acceptable.
- A matching open issue describes periodic dark frames and stutter every 17 frames across all parameter
  combinations, with a candidate fix of removing the `.to(dtype)` cast on `t_emb = self.time_embedder(t_vals)`
  [reported: https://github.com/Comfy-Org/ComfyUI/issues/15426]. That cast is still present in this build at
  `~/ComfyUI-H3/comfy/ldm/minimax/model.py:749` (ComfyUI commit 5c460d8, 2026-10-04) [observed]. A one-line, fully
  revertible A/B on N06 (73 f, ~18 min at TaoMate) measures it directly with the existing boundary ratio. This is
  the cheapest test on the list and may also be the macOS-27 suspicion in the draft resolved.
- Acc8 N08 had one clean boundary (ratio 1.6 at frame 5) and one with none; too little motion-free data to say it
  is better.

## 7. Throughput and delivery

Per-step cost, from the run records [observed: runs/*.json]:

| run | steps | frames | pictures | LoRA | CN end | s/step | s/step/frame |
|---|---|---|---|---|---|---|---|
| N08 base20e_split | 20 | 56 | 3 | no | 0.6 | 132 | 2.36 |
| N08 base20e_end1 | 20 | 56 | 3 | no | 1.0 | 146 | 2.60 |
| N08 acc8_end1 | 8 | 56 | 3 | yes | 1.0 | 179 | 3.19 |
| N08 taomate_cn13_nohb | 3 | 56 | 3 | yes | 1.0 | 162 | 2.88 |
| N08 taomate_cn1 | 3 | 56 | 4 | yes | 1.0 | 190 | 3.40 |
| N06 taomate_cn1 | 3 | 73 | 4 | yes | 1.0 | 226 | 3.10 |
| N04 taomate_cn1 | 3 | 73 | 7 | yes | 1.0 | 330 | 4.53 |
| N05 taomate_cn1/stage | 3 | 107 | 7 | yes | 1.0 | 459-484 | 4.3-4.5 |

Three things fall out:
- **The LoRA costs about +23% per step** (179 vs 146 s/step, same shot, same CN). ComfyUI-GGUF keeps LoRA patches on
  the offload device and applies them at dequant time in every forward unless `patch_on_device` is set
  [observed: ~/ComfyUI-H3/custom_nodes/ComfyUI-GGUF/nodes.py:36-61,150]. One run with `UnetLoaderGGUFAdvanced`
  and `patch_on_device=True` tells whether most of that 23% comes back (it costs the LoRA's size in GPU memory, a few
  hundred MB for the rank-64 Acc LoRA).
- **Pictures cost more than frames.** Two-character shots (7 pictures) run ~45% more per frame than one-character
  shots (3-4 pictures); going from 56 to 107 frames at 7 pictures added nothing per frame. Reference tokens sit in
  the sequence. Trim to what each shot needs (face_front + face_34 + body for the on-camera character; body or
  back only for the other when their face is hidden).
- **CN to the end costs ~10%** (146 vs 132). Try end 0.75 on Acc8; the framing was set early anyway (section 4).

Film estimate for Acc8 at today's settings [observed: refsets; inference for the scaling]: 43 one-character shots,
3,734 frames at ~25 s/frame sampling + ~5.5 s/frame enc/ctl/dec = 31.6 h; 15 two-character shots, 1,554 frames at
~36+5.5 = 17.9 h; 4 no-character shots, 411 frames at ~19+5.5 = 2.8 h. Total ~52 h = **5.2 ten-hour nights as a
floor**, matching the draft's 5.5. What the draft leaves out: a retake budget (a first pass of 62 shots will
re-run 25-40% of them: +1.5-2 nights), the six >124-frame shots not yet measured, and the two-character premium.
Realistic: **6.5-8 nights for one complete pass**, minus up to ~1 night if `patch_on_device` and CN end 0.75 pay
off, minus ~0.4 night from caching the control latent.

TaoMate for a whole-film draft (2.8 nights) is poor value: its framing, objects and skin differ from Acc8, so a
TaoMate draft does not validate Acc8 shots. Use TaoMate only where it answers a question Acc8 would answer slowly:
the 15 two-character shots (1,554 frames, ~8 h, one night) for staging and picture-set checks, and nothing else.

Delivery at 864x480 then upscale 2.2x to 1080p: acceptable for a POC with Lanczos + grain, and that should be the
baseline. Per-frame ESRGAN shimmers on hair and rain. The quality lever the research found (+0.1 to +0.2 identity
from a ~1 MP refine at low denoise, LongTake) is affordable only on the ~17 close-ups at <= 73 frames: 1024x576 is
1.42x the tokens of 864x480, under what 107 frames already cost at 480p, so it should fit with M1's cap raised. Test
one (N08) before planning it. The latent upscaler and latent-split nodes found in passing [reported:
https://github.com/LBH-123-AI/Comfyui_Minimax_h3_latent_Upscaler] are unverified; do not plan around them.

## 8. What the next 1-2 nights should test, in priority order

Night A (while Acc8 N04-N07 finishes):
1. **Memory cap**: relaunch with `PYTORCH_MPS_HIGH_WATERMARK_RATIO=1.15`, memlog watchdog on; run Acc8 on S50 (209 f)
   or S10 (192 f, two characters). This decides whether the film fits without temporal splits. If it OOMs, add
   split every 4 steps; if it still OOMs, S10/S50 are split-or-EEVEE shots.
2. **Seam A/B**: remove the `.to(dtype)` cast at model.py:749 (user's OK, it is ComfyUI core; revert after), TaoMate
   N06, compare the boundary ratio and the N06 sheet. ~20 min.
3. **Framing/eyeline A/B on N08 Acc8** (three runs): no shot-size/lens words; no head blur; picture order
   `face_34, face_front, body`. Judge scale against the depth silhouette at frames 0, 28, 55 and eyeline at 42-55.
4. **Speed**: N08 Acc8 with `patch_on_device=True` and CN end 0.75; record s/step and peak memory.

Night B:
5. **Seed spread**: N08 Acc8 seeds 8 and 9 with the winning settings from (3); report the identity median spread.
6. **Shot classes**: S15 (apartment, 107 f), S27 (livehouse singing, 124 f, `sing` picture), N16 (grand hall, 73 f),
   S01 (extreme wide, 141 f, no character). Look for flat-plane loss on walls, CG leakage in interiors, singing mouth,
   and the small-face identity on S01's successor shots.
7. **Pillar/gray**: N08 with the layout sentence; N08 with gray control 0.4 and heads masked. Only if (6) shows
   flat-plane loss is general.
8. **Rain composite**: a 2-second composite of the Blender rain pass over Acc8 N08 to confirm the look. No GPU time.

Then rebuild the picture sets per shot (trim pictures, back views, hy20/hy23/hy26 and parents) and start the film in
this order: close/medium-close single-character shots first (highest identity value, fastest), two-character shots
with staging second, wides last.

## 9. SHOULD-CHANGE (in the draft text)

- S1. "It does not fit 107+ frame shots in 32 GB" -> "it did not fit under the 1.0 watermark; untested above it."
- S2. "Identity is close to 20 steps (0.66 vs 0.67)" -> state the seed count (1) and the noise floor (+/-0.03-0.05),
  and say the comparison is confounded by the frontal turn.
- S3. "Longer shots cost more per frame (attention)" -> the measured driver is pictures, not length, up to 107
  frames; keep the caveat for 141-209.
- S4. Add the rain, eyeline, instrument and seam findings to Open risks, with the tests above.
- S5. TaoMate "whole-film draft passes" -> two-character staging passes only.
- S6. Add the retake budget and the picture-trimming rule to the film estimate.
- S7. The N05 identity row (0.007 / 0.008) should print n/a; the margin column should exist for two-character shots.
- S8. Record the launch environment (watermark ratio, reserve-vram, attention mode, ComfyUI commit) in every
  runs/*.json; it is the single most important variable in the OOM story and is in none of them.

## 10. Where I agree with the draft

- The depth control is honoured for position and silhouette (the wrong-depth test, and N06/N07 follow the pose and
  the low angle well) [observed: N06, N07 sheets].
- Acc8 is the right default to carry forward: better skin than TaoMate, holds the first-half framing of N08, half
  the cost of 20 steps, and the distilled 8-step is where the research expected identity to beat 4-step turbo.
- Staging text plus a back picture fixed the N05 swap [observed: taomate_stage/N05_sheet.jpg].
- The GPU is the bottleneck and the stage split with `/free` works; keep it.
