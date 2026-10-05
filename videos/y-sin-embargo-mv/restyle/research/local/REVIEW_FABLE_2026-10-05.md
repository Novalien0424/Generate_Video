# Review of LOCAL_ROUTE_REPORT_2026-10-05 (draft v1)

Reviewer: Fable. Date: 2026-10-05. Scope: the draft report and its four notes (H3_OPEN_WEIGHTS, OPEN_V2V_MODELS,
MAC_RUNTIMES, H3_COMMUNITY_TOOLS), read in full; the decision-bearing claims re-checked today against the primary
sources with `gh`, the Hugging Face API and page fetches. Nothing was downloaded, installed or run.
Tags: [verified: URL] I read it in the primary source today; [reported: URL] a third party says so; [inference] my
reasoning. Where I checked a claim in the report and it held, I say so once and move on.

---

## 1. Overall judgement

The research is unusually good: the four notes are sourced, tagged, and honest about what nobody has measured, and the
report's ranking is defensible for *this machine*. LTX-2.3 IC-LoRA on `ltx-2-mlx` really is the only structure-locked
path with a published run on a 32 GB Mac, and the H3 structure-locked path (Fun ControlNet 2.0 in ComfyUI on MPS)
really is unproven on any Mac. I would keep the ranking. But the report presents it as a quality ranking when it is a
runtime-maturity ranking, and it under-states four things the user will hit on night one: the LTX q8 "pack" is an
87.5 GB download, not 26 GB, so the disk plan does not close; the likeness-LoRA fallback is not trainable on 32 GB;
`--tile-frames` is not available on `ic-lora`, so the six shots over 121 frames have no memory escape hatch and must
be benchmarked, not assumed; and LTX's 32x spatial VAE means faces smaller than about a sixth of the frame lose
identity before the model even runs, which decides which shots LTX can serve at all. The benchmark should be rebuilt
around those facts (section 6). With the must-fix items corrected the report is a sound basis for the decision; without
them the user would commit nights to a plan whose disk, memory and identity assumptions are wrong in ways that only
show up after the downloads.

---

## 2. MUST-FIX (errors or misleading claims)

### M1. Disk budget: the LTX q8 "pack (~26 GB)" is an 87.5 GB repository download
- The HF repo `dgrauet/ltx-2.3-mlx-q8` holds three 20.6 GB transformers (dev, distilled, distilled-1.1), two 7.6 GB
  distilled LoRAs, a 6.3 GB connector, VAEs and upscalers: **87.5 GB total** [verified: HF API `?blobs=true`,
  https://huggingface.co/api/models/dgrauet/ltx-2.3-mlx-q8]. `ltx-2-mlx` resolves a repo id with
  `snapshot_download(...)` (whole repo) [verified: packages/ltx-pipelines-mlx/src/ltx_pipelines_mlx/utils/_orchestration.py
  lines 41, 56]. The README's "~26 GB" is what one pipeline loads, not the download; the README says so only for the 2.5
  packs [verified: README "Pre-converted Weights"].
- Gemma 3 12B 4-bit is 8.1 GB, not 7.5 [verified: HF API mlx-community/gemma-3-12b-it-4bit].
- Consequence: report §4.6 and §5 ("LTX stack ~35-40 GB … Two stacks at once is the limit") is off by ~50 GB. With
  the full q8 snapshot (87.5) + Gemma (8.1) + H3 GGUF stack (~45) + FLUX.2 klein 9B (32 GB bf16 before quantizing)
  + frames (10-15) the total is ~185-190 GB against 182 GB free. **Fix:** download selectively with
  `huggingface-cli download --include` (distilled-1.1 transformer, connector, VAEs, vocoder, x2 upscaler, configs
  ≈ 30 GB; add `transformer-dev` + one distilled LoRA ≈ +28 GB for dev mode, see M3), and state that the H3 stack
  and the image editor cannot be resident on disk at the same time as a full LTX snapshot [inference from the sizes].

### M2. The likeness-LoRA mitigation is not available on this Mac
- Report §1.5 and §4.1 fall back on "a likeness LoRA (ltx-2-mlx can train LoRAs natively; untested here)". The
  trainer's own docs: `--low-ram` (gradient checkpointing) "fits the dev model on **64 GB**" [verified:
  ltx-2-mlx CLAUDE.md, `train` flags]. Phosphene, which wraps the same trainer, says training "needs 64 GB" and a
  48 GB Mac "falls into swap thrash and never finishes" [verified: https://github.com/mrbizarro/Phosphene README,
  "Train Character"]. On 32 GB this is not a mitigation. Either drop it or name it as "borrowed-CUDA only".

### M3. The proposed command omits the identity recipe both Lightricks and fal use (dev mode), which changes cost
- `ltx-2-mlx ic-lora` defaults to the **distilled** transformer (8+3 steps, no CFG); `--dev-transformer` is opt-in and
  is "also the recipe that preserves a source image's identity across a whole clip" (dev transformer + distilled
  LoRA at 0.5 fused alongside the task LoRA, "Comfy Union-Control recipe") [verified: docs/PIPELINES.md `ic-lora`
  Notes; CLAUDE.md "Dev mode"]. fal's own 3DREAL Strong-v2 ComfyUI workflow is exactly that: `ltx-2.3-22b-dev` +
  `ltx-2.3-22b-distilled-lora-384` at 0.5, 15-step scheduler, `LTXVCropGuides`, 2x latent upsampler [verified:
  `workflows/3DREAL-strong-v2-comfyui-workflow.json` in https://huggingface.co/fal/LTX-2.3-3DREAL-LoRA].
- The 15-minute M2 Pro anchor (L1) is the distilled default [verified: PIPELINES.md "Cost (M2 Pro 32 GB, q8,
  `--low-ram`): 1280 × 704, 97 frames ≈ 15 min"]. Dev mode fuses LoRAs at bind time under `--low-ram` ("slower per
  step") and runs more steps, so budget roughly 1.5-2x the distilled time [inference]. The report's "one pass per
  night" rests on the cheaper recipe while the identity claim rests on the dearer one. State both numbers.

### M4. `--tile-frames` is not available on `ic-lora`; long shots have no documented memory relief
- MAC_RUNTIMES §5 (and by inheritance the report) says long shots should be "split or use `--tile-frames 2`". The
  flag matrix marks `--tile-frames`, `--tile-spatial`, `--tile-overlap` and `--no-audio` as **not available** on
  `ic-lora` [verified: docs/PIPELINES.md "Flags by pipeline"]. The README's frame table says 193 frames "Requires
  64GB+ RAM" [verified: README]. Two closed 32 GB issues show how close the margin is at 1280x704x97: a silent
  jetsam SIGKILL during decode (#74, fixed) and VAE-decode auto-tiling that "underestimates by ~80x" (#142, fixed in
  0.14.23+) [verified: https://github.com/dgrauet/ltx-2-mlx/issues/74, /issues/142].
- Six shots exceed 121 frames; the longest is S50 at 208 (209 on the grid; 232 with handles) [verified:
  restyle/research/sources/shot_frames.csv]. Nobody has published a 209-frame ic-lora run on 32 GB. The benchmark
  must include S50; if it fails, the fallback is splitting at a cut-safe point with a shared anchor frame (quality
  risk), not a flag.

### M5. Faces in wide and medium shots: LTX's VAE sets an identity ceiling the report never mentions
- The `ltx-2-mlx` maintainer, answering a facial-distortion report four days ago: "The video VAE compresses 32× in
  each spatial direction, so in a wide shot … a face covers only a few latent cells"; a plain encode→decode at 864x480
  "already changes small facial details" [reported: https://github.com/dgrauet/ltx-2-mlx/issues/188, open,
  2026-10-04]. H3's VAE is f16t4 (16x spatial) [verified: `video_vae/f16t4d24` naming in
  https://huggingface.co/MiniMaxAI/MiniMax-H3, via H3_OPEN_WEIGHTS §1.1].
- Arithmetic [inference]: the project's own rule is "faces at least 1/8 of frame height when acting". At 1280x704 that
  is 88 px = 2.75 LTX latent cells; at H3's 1344x768 it is 96 px = 6 cells; even at H3's 864x480 it is 60 px = 3.75
  cells. So on every medium shot where a face acts (S02-S04, S06-S09, S15-S18, N04, N05, N07, N09, N12-N14, S44,
  S46, S48: roughly a third of the film) LTX at 704p starts from a VAE that cannot carry the mole, the brows or the
  scar, and no keyframe or LoRA restores what the latent cannot hold. This is the strongest argument for H3 on a
  class of shots, and the report's §7 question ("good enough for faces at 1280x704 upscaled?") can be answered for
  free before any DiT download (section 6, step 0).

### M6. The alternative resolution "960x544" is not a legal size for this path
- ltx-2-mlx: "Non-multiples of 64 round down on two-stage paths … requested 480 high → 448 out" [verified:
  PIPELINES.md `--height`; CLAUDE.md "Half-res dims floored to mult-32"]. Lightricks staff on pre-rendered depth: "Your
  depth video's width and height must both be divisible by 64" [verified:
  https://huggingface.co/Lightricks/LTX-2.3-22b-IC-LoRA-Union-Control/discussions/1, MoSalama98, 2026-03-08].
  544/64 = 8.5. Use 1024x576 or 960x512 and recompute A′.

### M7. "MLX (route A) avoids all of these" overstates MLX's correctness record
- True for the PyTorch-MPS bugs listed. But ltx-2-mlx has had its own silent-quality bugs this year: Q4 mosaic on
  M2/M3 (#40), near-silent audio from a strided scatter bug on mlx 0.31.2 (#34), LoRA deltas silently dropped under
  `--low-ram` (#52), jetsam without a traceback (#74), and the macOS-26.5 watchdog kill (#75) [verified: issue list
  https://github.com/dgrauet/ltx-2-mlx/issues?q=is%3Aissue]. The MLX 0.32 TF32-on-NAX precision default
  (mlx#4595) is noted in MAC_RUNTIMES but not in the report, and this M6 is the first NAX-class GPU this project will
  touch. Say "fewer known silent-corruption bugs, and a single-maintainer project (125 stars, 27 issues, requirements
  list M1-M4)" [verified: gh repo API], and keep the per-clip QA gate for route A too.

### M8. Issue #16673 is one unconfirmed report; the report leans on it as established
- #16673 is open, has **zero comments**, one reporter, a GGUF Q4 text encoder and Q8 DiT, and concerns
  `MiniMaxH3AddGuide` / img2img inject, not the Fun ControlNet node [verified: `gh issue view 16673`]. The report's
  bold "H3 multi-frame video guides ignored on MPS" should read "one user reports…", and the benchmark step that
  "checks the control video is honoured" is the right response. Keep that step.

---

## 3. SHOULD-CHANGE (accuracy, framing, completeness)

### S1. Make the basis of the ranking explicit
The ranking is "most likely to produce a frame-locked clip on this Mac tonight", not "best picture". On expected
picture and identity, the evidence in the notes points to H3 (Mickmumpitz's migration, references up to 9 images,
16x VAE, AA leaderboard #2 for the hosted model) [reported: OPEN_V2V §0, H3_OPEN_WEIGHTS §5]. Say so in one sentence
at the top of the verdict, and present the decision as: LTX is the floor that can be built tonight; H3 is the ceiling
that may be reachable for a subset of shots if its Mac path survives the one-shot test.

### S2. State the throughput as two nights, with one night as the optimistic case
At the M2 Pro figure (15 min / 97 frames ≈ 9.3 s per frame) the 6,206-frame grid is ≈ 16 h, i.e. two 10-hour nights
per pass at 1x M2 Pro speed; one night needs the M6 to be ≥ 1.6x an M2 Pro, which is plausible with the Neural
Accelerators but unmeasured for any video model [inference; MAC_RUNTIMES §5.2 assumptions]. Dev mode (M3) and
keyframe generation (62 shots × 3-4 candidates × ~1 min on FLUX.2 9B ≈ 3-4 h [inference from C2/C3]) are not in
the night budget either. "About one full pass per night" should not appear in the verdict without those caveats.

### S3. Frame-count bookkeeping is inconsistent between §1 and §3
§3 renders each shot to the next 8k+1 above its cut length (35→41, 208→209), which is 5,366 frames; the time estimate
uses the handles-length grid, 6,206 frames [verified: my recount of shot_frames.csv: cut 5,154; handles 5,982; LTX
grid from cut 5,366, from handles 6,206; H3 ≥124 padded 7,943 = 1.54x; 32 shots > 81, 6 > 121, 56 < 124]. All the
report's counts are right; pick one convention and say which. (Rendering only to the next 8k+1 saves ~14 %.)

### S4. 3DREAL on ltx-2-mlx: now answerable
`read_lora_reference_downscale_factor` defaults to **1** when the metadata key is missing [verified:
iclora_utils.py line 32-37]; fal's own workflow feeds the guide at `latent_downscale_factor = 1` (full resolution)
[verified: `LTXAddVideoICLoRAGuide` widget values in the 3DREAL workflow JSON; node schema in
https://github.com/Lightricks/ComfyUI-LTXVideo/blob/main/iclora.py]. So ltx-2-mlx will load 3DREAL correctly without
changes; the cost is the full-res reference (about 2x the tokens of Union ref0.5, so more than 2x the attention work)
and the dev-mode recipe (M3). OPEN_V2V §5's open question can be closed.

### S5. H3 on MPS needs the bf16 ControlNet patch, not the int8 one
The 4.53 GB `..._int8_convrot` patch depends on the same int8 path that ComfyUI disables on MPS (#16458 open) and
that ran through a fallback in the MacBook Air report [verified: `gh issue view 16458`; #56 comment "INT8 Metal
kernel unavailable; using comfy's int8 path"]. Plan the memory with the 8.38 GB bf16 patch: DiT Q4 11.4 + CN 8.4 +
activations + tiled VAE, text encoder (Q4_K_M 18.2 GB) in its own phase [verified sizes: Comfy-Org/MiniMax-H3 and
leejet/MiniMax-H3-GGUF via HF API]. Also note the yshenaw "32 GB creator default" (24.70 GB footprint) was measured
on an M3 Ultra by a 4-star repo last pushed 2026-08-19, not on a 32 GB machine [verified: gh repo API; README table].

### S6. Phosphene is not a usable shortcut for this job
Under 48 GB it exposes Motion Control, but on the **LTX-2.5** engine, where the 2.3-trained Union LoRA "still transfers
the motion but loses most of the prompt's grip on the new subject"; LTX-2.3 is not downloaded unless you open the
trainer [verified: Phosphene README "What a fresh install fetches", "LTX-2.3 is not downloaded"]. MAC_RUNTIMES §2.1
should say this; the report rightly ignores Phosphene.

### S7. Upscaling: per-frame upscalers shimmer on video
`mflux` SeedVR2 and Real-ESRGAN-ncnn are **image** upscalers run per frame [verified:
src/mflux/models/seedvr2/README.md]. On 5,154 restyled frames, independent per-frame super-resolution adds temporal
shimmer in hair, rain and haze. Either deliver 1280x704 → 1080p with a plain Lanczos + mild sharpen (what the fal LTX
route would have delivered anyway), or test a video-aware upscale on the benchmark and measure flicker. Do not promise
"upscale to 1080p afterwards" as a solved step.

### S8. Viggle-Animate: say what the card says
The card itself lists "several characters at once, close interaction between them, and shots that cut" as cases
where quality "drops off" [verified: https://huggingface.co/Viggle/Viggle-Animate README "Complex scenes"]. Two of
the film's hardest shots (N04, N05) are exactly that. Keep it as a curiosity test on a single-character shot, not on
N05.

### S9. Source hygiene
The decisive claims are primary-sourced; the SEO-blog items (wccftech, zeerawireless, kingy, mindstudio, modelpiper,
seedance.tv, "15 TFLOPS effective" from an HF card) only feed the M6 scaling guess and the wired-limit sysctl
advice. Label the M6 speed ratio as resting on one GitHub issue (HiQS #5, LLM prefill) plus press, and nothing
diffusion-shaped. The two Mickmumpitz videos and the Layout-To-Render and 3DREAL tutorials exist with the stated
titles [verified: YouTube oEmbed for 7J7hi-Hxpac, Q2oVBVQNQ_U, 0WkixvqnPXw, dqeK4GD2Bd8, hSGRHqjmKbc].

### S10. Claims that checked out (no change needed)
`ic-lora` is Stable, 2.3 packs only, 8k+1 grid with off-grid counts floored with a warning, `--image` repeatable with
frame index and strength, `--refine-steps` / `--single-stage` as described [verified: PIPELINES.md]. 17k+5 grid,
`length` tooltip "trained range is ~124-362", `MiniMaxH3FunControlNetApply` in core with `_fit_frames` index mapping
[verified: comfy_extras/nodes_minimax_h3.py lines 38-49, 105, 427-463, 579]. ControlNet 2.0 "snaps down to the
largest 17n+5", 8 conditions, cfg 1 [verified: alibaba-pai card]. PR #16286 closed unmerged 2026-09-13, PR #15902
still open, #16284 closed, #16458 open [verified: gh]. Viggle official node 404; mirror 0 stars created 2026-10-02
[verified: gh]. Both 32 GB MacBook Air runs are real (#15967 comment: 352x608, 3 s, 11:53; MiniMax-H3 #56 comment:
1:32:07, resolution not stated) [verified: gh]. 3DREAL v2 2026-07-13, 258 likes, 8k+1 noted in the workflow;
Union-Control discussion 4 (Redshift Z-pass, tail blend fixed by `LTXVCropGuides`) [verified: HF]. Layout-To-Render
995 downloads, gated auto-approve, created 2026-09-22 [verified: HF API]. yshenaw Core8 32.21 GB / Core4 24.70 GB
footprints [verified: README table].

---

## 4. Missing options and risks

### Options not considered
1. **Zero-download identity floor test (do this first).** Encode→decode one Blender frame per shot class through
   the LTX-2.3 VAE (encoder + decoder ≈ 1.45 GB) at 1280x704 and 1536x832, and through the H3 video VAE (5.2 GB)
   at 864x480 and 1344x768. Measure face-crop PSNR/SSIM and look at the mole, brows and scar. This bounds what each
   route can ever return on faces, costs minutes, and also exercises the MPS pad-corruption path for H3 [inference,
   grounded in #188 and PR #15902].
2. **Per-shot routing by face size, not by location.** Three classes: (a) close-ups and ECUs (face ≥ 1/3 frame:
   S23, S28, S29, N06, N08, N10, N11, N16, N21, N24, N25, S43, S45, S49) — LTX at 704p is fine; (b) wides with
   small or no faces (S01, S05, S10, S14, S20, S22, N01, N09, N17, N20, N22, N23, S47, S50) — LTX is fine because
   structure, not likeness, carries the shot; (c) mediums with acting faces (listed in M5) — the hard class, where
   H3 at 768p, or LTX on a tighter re-rendered camera (below), is needed. The benchmark should be built around
   class (c).
3. **Crop re-render for class (c).** We own the Blender camera: render a second, tighter camera (same move, 1.5-2x
   zoom on the characters) for each medium shot, restyle it with LTX at 1280x704 so faces get 2x the latent cells,
   and composite it back over the full-frame restyle through the ID matte. Two LTX runs per shot but no new model
   [inference; standard comp practice].
4. **Multi-anchor `--image` for mid-shot look changes.** N12 and N13 change age/outfit inside the shot (pillar and
   umbrella wipes). A frame-0 anchor fights that. `ic-lora --image` is repeatable with a frame index ("later indices
   act as soft keyframes") [verified: PIPELINES.md `--image`]: anchor a second photoreal keyframe on the first frame
   after each wipe. Also use a last-frame anchor on the match-cut pairs N13/N14 and N22/N23 so both sides are pinned.
5. **Static-shot cheap tier.** About 40 of the 62 shots are static-camera. For static shots with little subject
   motion (S02-S04, S08, S15-S18, S43-S47), a keyframe-painted plate propagated with Blender's own Vector/UV passes
   (or EbSynth) is flicker-free by construction for the set; only the characters need the video model. This can halve
   the night budget and removes background drift from the parents' kitchen scenes [inference].
6. **Local mouth repair exists.** `ltx-2-mlx lipdub` (DubIt IC-LoRA, Experimental, 2.3 only, validated at
   576x320x73 under `--low-ram`) can re-sync a mouth to the vocal stem locally [verified: PIPELINES.md `lipdub`;
   CLAUDE.md streaming notes]. The fal `sync-lipsync` repair is paid; this is the free analogue for N16/N21/N25.
7. **3DREAL vs Union for rain.** Depth and outline passes do not carry rain drops; the beauty pass does. For
   S01, N03-N11 (night rain) 3DREAL with the beauty render as control is structurally the better input, Union depth
   the worse one, so the A/B should be run on a rain shot, not only on N23 [inference].
8. **Keyframe tooling on this Mac.** FLUX.2 klein 9B edit and 9b-kv exist in mflux (`mflux-generate-flux2-edit`,
   multi-reference) [verified: src/mflux/models/flux2/README.md]; Qwen-Image 2.1 multi-reference edit exists but
   peaked at 31.5 GB in the 8-bit 2-reference test (MAC_RUNTIMES §7). Plan FLUX.2 9B quantized as the keyframe
   model; keep Qwen 2.1 as an A/B only if `--low-ram` brings it under ~24 GB.

### Risks not named, specific to this film
- **N10 "NEVER GIVE UP"**: the project rule is composite, never generate. The control pass should carry a blank card
  (or a tracked grey rectangle), and the text goes on after restyle through a tracked UV/ID matte; otherwise every
  model will invent letters [project CLAUDE.md; inference].
- **Singing close-ups and lip shapes**: the rig drives the jaw from the vocal stem [verified: blender/lib/anim.py
  header]. A depth pass carries jaw opening weakly; an outline/normal-edge pass carries lips. For N16, N21, N24, N25,
  S23, S28 feed outline + depth, use `--single-stage` or `--refine-steps`, and gate with a jaw-open vs vocal-RMS
  correlation, not only a face check.
- **Age progression as four different women**: hy17 / hy20 / hy23 / hy26 are four keyframe looks made by an image
  model from one MPFB face. Nothing in either route ties them together except the prompt invariants (mole, brows,
  eye tilt). Score cross-look identity in the benchmark (ArcFace cosine between hy17 and hy26 restyled crops) and
  accept that the "same person at 17 and 26" may need manual keyframe curation.
- **Top-down N01/N23**: half-res stage + control-blind refine can "correct" an overhead framing toward a trained
  eye-level prior; use `--single-stage` here.
- **Dolly zoom S27**: a normalized per-frame depth pass will show the walls' depth sliding while the face holds
  size; expect the model to read it as a camera move (correct) but to re-scale the subject slightly. Stretch shot.
- **Control-blind refine tail**: the Union discussion-4 tail blend was a ComfyUI guide-crop issue; verify the last
  16 frames of every ltx-2-mlx clip against the control in QA until a clean 62-shot pass shows it is not present.
- **Two-character shots** (S10, S14, N04, N05, N09, N10): only six, but they are the emotional centre. Identity
  cross-contamination (her face on him) is the documented failure mode for reference-driven models and the benchmark
  has none of these shots.
- **Audio side-effects**: LTX generates audio jointly and `--no-audio` is not available on `ic-lora`; the cost is
  small, but the clip's audio track must be stripped before conform so it never reaches the mux.
- **Thermal and watchdog on a fan-cooled mini**: covered in MAC_RUNTIMES §8; the report should carry
  `AGX_RELAX_CDM_CTXSTORE_TIMEOUT=1`, display sleep on, Spotlight exclusions and a resumable per-shot queue into the
  plan, since #75 shows a 100 % reproducible kill with the display on.

---

## 5. Arithmetic check (summary)

| Item | Report | Recount | Verdict |
|---|---|---|---|
| Cut frames / with handles | 5,154 / 5,982 | 5,154 / 5,982 | OK |
| LTX 8k+1 grid | 6,206 (258.6 s) | 6,206 from handles; 5,366 from cut | OK, convention unstated (S3) |
| H3 ≥124 padding | 7,943 (1.54x) | 7,943 | OK |
| Shots > 81 / > 121 / < 124 | 32 / 6 / 56 | 32 / 6 / 56 | OK |
| LTX disk | ~35-40 GB | 87.5 GB snapshot + 8.1 GB Gemma; ~30-58 GB selective | **Wrong** (M1) |
| H3 GGUF disk | 40-45 GB | 11.4 + 18.2 + 5.2 + 8.4 + 2.0 = 45.2 GB | OK |
| Night throughput | ~1 pass / night | 2 nights at 1x M2 Pro; 1 night needs ≥1.6x | Optimistic (S2) |
| 960x544 | A′ at 2 passes/night | not 64-divisible; floors to 512 | **Wrong** (M6) |
| H3 4-bit / INT8 on 32 GB | 24.7 fits / 32.2 does not | matches yshenaw table | OK, M3 Ultra-measured (S5) |
| Memory ceiling | 26.8 GB | 26,800,603,136 B measured | OK |

---

## 6. Revised benchmark (one evening of setup, one night of runs, zero cost)

**Step 0, before any DiT download (≈ 1 h).** VAE round-trip test (option 1 above) on one frame each of N16, N05,
S50, N23 through the LTX-2.3 VAE at 1280x704 and 1536x832 and through the H3 VAE at 864x480 and 1344x768. Record
face-crop PSNR and a contact sheet. If the LTX round trip at 704p already loses the mole and brows on N05, route
class (c) shots away from LTX-704p before spending a night on them.

**Shots (four core, two stretch).**
| Shot | Why | Frames (cut → grid) |
|---|---|---|
| N16 | frontal singing close-up, hy26, lip shapes | 57 → 65 (LTX), 124 (H3) |
| N05 | **two characters**, hai + hy17club, medium, rain, streetlamp; the hard class | 92 → 97 / 124 |
| S50 | longest shot (208 → 209), crane up, memory stress for M4; mother at window | 208 → 209 / 209 |
| N23 | shortest, top-down, tiny figure, singing; structure-only test | 35 → 41 / 124 |
| S27 (stretch) | dolly zoom, falter singing | 120 → 121 / 124 |
| N12 (stretch) | mid-shot age/outfit change; multi-anchor test | 49 → 49 / 124 |

Drop S01: a crane over a set with no characters tests the least, and S50 is also a crane.

**Runs, in order.** (1) LTX Union, distilled default, 1280x704, depth + outline, frame-0 anchor. (2) Same in dev
mode (`--dev-transformer`) on N16 and N05 only. (3) 3DREAL Strong-v2 in dev mode with the beauty pass on N05 and
N23 (rain and top-down). (4) `--single-stage` on N16 and N23. (5) Only if N05 faces fail in 1-4: H3 Ref2VA + Fun
ControlNet 2.0 bf16 at 864x480 on N05, with the control-honoured check first (a deliberately wrong control video
must produce a visibly different clip). (6) Optional: Viggle on N16 (single character), not on N05.

**Record per clip.** Wall time and s/frame; `mx.get_peak_memory()` and physical footprint sampled every 3 s;
swap growth; frame count; edge-overlay score vs the Blender outline (per frame, report mean and worst); face
identity: ArcFace/InsightFace cosine of each restyled face crop vs the approved reference (mean and 5th percentile
over the clip) and across shots within a look; cross-contamination check on N05 (her reference vs his crop); mouth:
jaw-open vs vocal RMS correlation on N16; tail check: last 16 frames vs control; colour drift (mean chroma, first vs
last 8 frames); flicker on a static region (mean per-frame LPIPS).

**Pass thresholds (proposal).** Frame count exact; no black/NaN frames; peak footprint ≤ 25 GB with zero swap
growth; edge-overlay ≥ the skill's existing 17 dB anchor threshold (or IoU ≥ 0.6 on outlines); face cosine mean ≥ 0.5
and 5th percentile ≥ 0.35 vs reference (calibrate on the Step-0 round-trip as the ceiling); no cross-contamination on
N05; S50 completes; time per frame ≤ 2x the scaled estimate. A route passes a shot class only if every core shot in
that class passes.

**Decision gate.** Quote the film in nights per shot class, with the class (c) shots routed to whichever of LTX
dev / crop re-render / H3 passed, and a fallback list of shots to leave as EEVEE if nothing passes.

---

## 7. Recommended decision path

1. Correct M1-M8 in the report, then run Step 0 (VAE round trips) the same evening. It needs ~7 GB of downloads and
   answers the identity question the report leaves to the DiT runs.
2. Build the LTX route selectively (≈ 38 GB incl. Gemma; ≈ 58 GB with dev mode), run the four core shots overnight
   in both recipes, and read the contact sheet and metrics in the morning.
3. Decide per shot class, not per film: LTX for close-ups and face-less wides is very likely to pass; the medium
   shots with acting faces are the open question, and the answer may be "H3 for those 20 shots" or "crop re-render
   on LTX" or "keep EEVEE for the parents".
4. Run the H3 ControlNet test only if class (c) fails on LTX, and only after the control-honoured check; if the
   control is ignored on MPS, H3 is off the table on this Mac and the honest fallback is a borrowed CUDA night for
   those shots, which the user has ruled out for now.
5. Only then quote the film in nights. On the numbers above the realistic plan is two to four nights per full
   pass plus a keyframe afternoon, not "one night", and that is still free.
