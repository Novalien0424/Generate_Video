# Which H3 runtime for "Y sin embargo" on the M6 32 GB

Date: 2026-10-05. **Version 2, revised after Fable's review** (`REVIEW_FABLE_H3_RUNTIME.md`: 6 must-fix and 10
should-change items, all accepted). Two were re-checked independently:
- the frame recount: 5,699 grid frames, 7,943 with a ≥124 floor, 6 shots over 124, 28 over 90;
- vpipe #3: 365 s per step on a base M5 at 1376x768x124, with no reference clip.

The user's decision: **MiniMax H3-Base is the model.** They chose it from the watch-list videos, whose most
convincing Blender→real example is Mickmumpitz's mode (render as a reference video, no ControlNet) on CUDA at 768p.
Constraints: quality and memory first; run time is secondary but should be stated honestly in nights; nothing paid;
non-commercial POC.

Notes, all sourced and tagged in this folder: `NATIVE_RUNTIMES.md`, `MLX_RUNTIMES.md`,
`COMFY_MPS_AND_DRIVE_MODES.md`, plus the review. Machine: Mac mini M6 base, 32 GB (26.8 GB GPU ceiling),
macOS 27.0, 182 GB free. **No H3 run on an M6 exists, and no H3 ControlNet run on any Mac exists.**

---

## 1. Verdict

No Mac runtime gives all three of: frame-locked control, identity references, and full precision. The choices sit
on two axes.

| | **Frame-locked structure (Fun ControlNet)** | **Guidance only (render as reference video, Mickmumpitz mode)** |
|---|---|---|
| **Quantized, 864x480** | **Track A: ComfyUI on PyTorch MPS**, Ref2VA GGUF Q4_K/Q5_K_M + Fun ControlNet 2.0 + 3-6 reference pictures | (possible in ComfyUI too, but tokens double) |
| **Full precision (BF16 streamed)** | none today: would need a ControlNet port to vpipe/h3.c, or vpipe adding it | **Track B: vpipe** (C++/Metal), BF16 streamed, `i8_gemm` off |

1. **Track A is the likely film route, so test it first.**
   - It is the only Mac route that combines a frame-aligned structure lock (depth/pose from our exact Blender passes;
     frame-aligned by construction in the code, never shown on MPS) with identity references.
   - It is also the cheap track: ~50 GB of weights plus a torch environment.
   - It answers the pivotal unknown: does Fun ControlNet work on MPS under macOS 27?
   - Estimated **3.5-4.5 nights per pass** at 864x480, 20 steps, with each shot on its own frame grid; **4-6 nights**
     if every shot is padded to ≥124 frames.
2. **Track B (vpipe) is the quality hedge.**
   - It runs the full-precision model streamed from disk, has an active maintainer, picks the M6's fast paths by
     capability (not by name, unlike h3.c), and has no 90-frame cap.
   - At **864x480, with the clay clip at the same canvas: about 11-16 nights per pass.**
   - **Mickmumpitz mode at 768p for the whole film is about 25-45 nights**: the reference clip takes ~58% of the
     sequence, and attention cost grows with its square. Not recommended for the film.
   - Use it at 768p for the **14 close-ups** (about 2 extra nights), if N16 at 768p clearly beats N16 at 480p.
3. **h3.c is a one-shot cross-check, not a route.**
   - The 90-frame reference-video cap is in its text-encoder kernel and survives every fork.
   - "Clip plus two or more images" caused watchdog panics (#47), and that is exactly our recipe.
   - A Ref2VA noise report on macOS 27 is not fixed by the blocked-attention patch (#16).
   - A prompt-dependent noise report exists on a 32 GB M2 Max (#72).
4. **If Track A fails on macOS 27** (control ignored, or 17-frame jumps), Track B at 864x480 becomes the only route,
   with guidance-level structure.
   - Ask the vpipe maintainer for Fun ControlNet. Posting the request is an outward action and needs the user's OK.
     The maintainer fixed four H3 bugs in 1-3 days, and the engine already has a side-branch injection.
   - Porting it ourselves (an estimated 1-2 weeks) is the fallback, not the plan.
5. **Not for us:**
   - WeeTodd: its ControlNet is text-to-video only, and it is young.
   - mlx-serve: 4-bit only on 32 GB, where identity breaks.
   - Draw Things, sd.cpp, mere.run: no reference video, no control, or too big.
   - Argus: text-to-video only when low on memory.
   - Phosphene and the Swift ports: too big.
   - RobZombAI: hype.

---

## 2. Track A recipe (ComfyUI on PyTorch MPS; inferred, not yet run on any Mac)

- **Software**, in its own venv (never `.venv-mv`):
  - ComfyUI master ≥2d6b7328 (v0.38+, needed for ControlNet 2.0 and the H3 VAE fixes);
  - torch 2.13/2.14;
  - city96 ComfyUI-GGUF 6ea2651 + `gguf==0.18.0`;
  - ComfyUI-AppleSilicon-FP8 1.3.4 (mtlflashattn; its chip gate passes M6);
  - KJNodes; later FaceRefine and NativeAudioLock.
- **Weights:**
  - **Planned: Ref2VA-Pruned Q4_K (11.56 GB) + ControlNet 2.0 bf16 (8.38 GB)**, until Q5_K_M (14.07) + the int8
    patch (4.53) is shown to stay int8 on MPS. ComfyUI disables native INT8 on MPS; if the patch expands to bf16, the
    peak goes over the ceiling.
  - Text encoder: Qwen3-VL Q4_K_M GGUF (14.58), run in its own phase.
  - Video VAE fp16 5.21 GB; audio VAE 0.61 GB.
  - **Disk ≈ 47-50 GB + venv.**
- **Launch:** `--use-pytorch-cross-attention --cache-none --disable-smart-memory`, under `caffeinate -ims` with the
  display asleep. Never `--force-fp16`, `--fp16-*` or `--fast fp16_accumulation`.
- **Graph:**
  - GGUF Ref2VA → `MiniMaxH3FunControlNetApply` with depth (near = white, normalized once per shot) 0.8-1.0, end 0.6-0.8.
  - Plus pose ≤0.4 on dance and hands (summed strength ≈1). Optional Gray 0.3-0.5 for light and rain (untested
    anywhere).
  - `MiniMaxH3ReferenceToVideo` at 864x480, `ref_image_size=match`, 3-6 pictures: FLUX.2 Klein look plate,
    age-specific sheet, face close-up, Hai's sheet. **No `<Video 1>`.**
  - 20 steps, euler or res_multistep, no Turbo / EasyCache / Spectrum / sparse attention (sparse attention silently
    drops the ControlNet).
- **Estimated peak:** 23-26 GB at 864x480 for 124-209 frames. 1344x768x124 is borderline; 1344x768x209 is not
  realistic.
- **Upscale to 1080p, no plan yet:**
  - Baseline: Lanczos + mild sharpening (no shimmer).
  - The H3 latent upscaler v1 (242k downloads) only helps shots ≤124 frames on this Mac.
  - Per-frame restorers (SeedVR2, VOSR-2) shimmer. Measure flicker before choosing.
- **Medium shots:** FaceRefine (re-generates small faces on cropped canvases). Unproven on a Mac, and its inject node
  is the multi-frame encode that #16673 questions.
- **Singing shots:** NativeAudioLock with the vocal stem. H3's generated audio is discarded at the conform.

## 3. Track B recipe (vpipe)

- **Weights:** the BF16 Ref2VA Comfy repack, **123.6 GB**, run un-quantized and streamed. 8-bit preparation peaks at
  ~184 GB, more than the free disk: only possible on an external drive or after deleting Track A.
- **Settings:** **`i8_gemm: false`** (every shipped pipeline turns it on, and it is lossy); 20 steps, no Turbo, shifts
  12/3.
- **Traps:**
  - Raise `max_prompt_tokens` (16,384 default) to 65,536, or the encoder refuses the clip.
  - The queue script must check the MP4 exists: malformed references exit 0 with no output.
- **Reference clip:**
  - Workbench clay pre-scaled to the output canvas (`short_edge 0`) to halve tokens. The maintainer found this gives
    a *different* generation from the 768 default, so A/B it once.
  - Clay vs EEVEE beauty on N05: clay carries no rain or lamp light; beauty carries the CG face.
- **Prompt:** Mickmumpitz's template (`<Video 1>` "defines layout, staging and animation … give them material, colour
  and lighting"), a timeline that reaches the clip end, and "No on-screen text".
- **Audio:** the vocal stem as the clip's soundtrack or `<Audio 1>`.
- **Streaming cost:** up to ~1 min per step unhidden for BF16 from a slower drive (h3.c hides its reads behind
  prefetch; vpipe doesn't claim to).

---

## 4. Numbers (estimates unless tagged)

| | Track A (ComfyUI, 864x480, 20 steps) | Track B (vpipe BF16, 864x480, clip at canvas) | Track B at 1344x768 (Mick mode) |
|---|---|---|---|
| s/step on M6 | ≈110-170 (Bambushu M5 Pro anchor + ControlNet) | ≈300-450 | ≈700-1,200 (M5-base anchor 365 s/step without a clip) |
| Per 124-frame shot | ≈40-60 min | ≈1.7-2.5 h | ≈4-7 h |
| **Nights per pass** (10 h) | **3.5-4.5** own grid (5,699 frames); **4-6** with ≥124 floor (7,943) | **11-16** | **25-45** (film) / ≈2 (14 close-ups) |
| Peak memory | 23-26 GB (Q4 + bf16 CN planned) | ~10-20 GB streamed | ~15-20 GB streamed |
| Disk | ≈50 GB + venv | 123.6 GB | same |
| Precision | GGUF Q4/Q5 (no published H3 quant comparison) | BF16 | BF16 |

Frame-grid convention: 17k+5 per shot (5,699 frames; 6 shots >124, 28 >90). Padding every shot to ≥124 (+39%) rests
on one ComfyUI tooltip. Whether short clips (39-73 frames) look worse is **untested**, so it is a night-one test.

**Disk plan:** both tracks don't fit at once (50 + 124 > 182 GB). Run Track A first, then delete its DiT and text
encoder (28.6 GB, re-downloadable) before fetching the 124 GB repack. Or use an external drive, if the user already
owns one. Buying one is ruled out by "nothing paid".

---

## 5. Test plan (no cost)

**Night 0, ~1 hour, ~7 GB:** round-trip one frame each of N05, N16, S50 and N23 through the H3 VAE on MPS, at 864x480
and 1344x768. It bounds face detail per resolution, exercises the Mac pad-corruption path, and calibrates the
17-frame boundary metric on known-good frames.

**Evening 1, Track A, in order:**
1. Install. Download Q4_K and Q5_K_M, the ControlNet 2.0 bf16 and int8 patches, the text encoder and the VAEs.
2. **Measure the int8 ControlNet patch's resident size** on MPS with a 39-frame dummy. This decides Q5 vs Q4.
3. **Control honoured:** N23 at 39 frames with the right depth, then a wrong depth. The clips must differ.
4. **Frame floor:** N23 at 39 vs 124 frames; N16 at 73 vs 124.
5. N05 (107 frames) and N16 (73): 20 steps, depth (+ pose on N05), 3-6 references. Record peak footprint, s/step,
   frame count, NaN/black frames and the boundary ratio.
6. S50 at 209 frames (memory). If Q4 fails, S50 becomes a split-or-EEVEE shot.
7. Overnight: N05 with Gray 0.4; N05 with the fal Realism-People LoRA at 0.7.

**Evening 2, Track B (after deleting Track A's DiT and text encoder, or on an external drive):**
1. Fetch the BF16 repack. Set `i8_gemm` false, `max_prompt_tokens` 65,536, and an output-exists check.
2. N05 and N16 at 864x480 with the clay clip at the canvas, plus look plate and sheets.
3. N05 with the EEVEE beauty clip instead (leakage A/B).
4. N16 at 1344x768 (the close-up configuration, ≈3-5 h).
5. Optional: h3.c on N16 at 73 frames, clip plus one image, after a one-image sanity run. Stop at the first noise
   frame.

**Metrics, every clip, both tracks:**
- edge-overlay IoU vs the Blender outline (mean and worst frame);
- ArcFace vs the age sheet (mean, 5th percentile), and his crop vs her sheet on N05;
- CG leakage by eye on a contact sheet;
- 17-frame boundary ratio ≤1.3; static-region flicker; rain visible and stable;
- exact frame count; peak ≤25 GB with no swap growth; s/step; output exists.

**Decision gate:**
- **Track A passes** control-honoured, boundary and N05 identity: **Track A is the film route.** Add FaceRefine on
  medium shots, plus Track B at 768p for the 14 close-ups if that is visibly better.
- **Track A fails on macOS 27:** Track B at 864x480 (11-16 nights) with guidance-level structure, decided per shot.
  Raise the vpipe ControlNet request (with the user's OK).
- **Both fail on N05:** keep the two-character shots as EEVEE, or re-plan them. Don't spend a week on an h3.c port.

## 6. Draw Things and speed LoRAs (survey added 2026-10-05; details in `DRAW_THINGS.md`)

**Draw Things does not change the ranking: it cannot follow a Blender render.** Verified in source
(draw-things-community `e51089d`, 2026-10-04):
- H3 takes reference images and audio only, with **no reference-video input**.
- ControlNet is hard-disabled: `ControlModel.swift` calls `fatalError("MiniMax H3 does not support control
  models.")`.
- Strength <1 copies one canvas still across all frames; it is not video-to-video.
- Keyframes are first and last frame only. No checkpoint import (so no Viggle). No H3 LoRA training.
- Nothing on the roadmap changes this.

**What it does well:**
- 8-bit H3 on 32 GB without GGUF: the 26.6 GB text encoder streams from disk and the stages run in turn.
- Int8 Neural-Accelerator kernels gated on GPU family, so the M6 should qualify (unmeasured).
- Estimated ~20-30 min per 832x512x124 shot at 20 steps.
- The best Mac image workstation for our **look plates and age sheets**: FLUX.2 Klein 9B KV, Qwen Edit 2511, Qwen
  Image 2.1.

**Limits:**
- App 26.0924.0; no H3 code changes since 09-24.
- Weights: q8p 35.0 GB, i8x 34.4, q6p 30.2, i4x 25.9. No BF16. The 6-bit file was pulled after crash #130.
- The CLI is broken on M5-class GPUs and macOS 27 (#124, #132, #134 open). Automation would need the GUI's gRPC
  server, and audio references fail over gRPC (#131).
- Users report the 4th consecutive generation often fails.
- Sizes must be multiples of 64 (1024x576, not 864x480).
- Users report soft detail and flashing faces.

**Role in our plan:**
1. Install the free app as the **keyframe, look-plate and character-sheet tool** (replacing an mflux upgrade for
   that job).
2. **Night-0 add-on:** one GUI run of N16 Ref2VA at 1024x576x73, q8p vs i8x, recording s/step and peak memory. That
   would be the first real M6 H3 number from any engine, and an 8-bit identity reference to judge whether Track A's
   Q4/Q5 GGUF loses the face.
3. Optional "Track C" (first/last-frame keyframes) for low-motion close-ups only. Not the film route.

**Speed LoRAs** (Draw Things ships none; they are imported):
- **None reduces memory.** Step distillation cuts time, not peak RAM, and an unmerged LoRA adds 0.3-2.8 GB. Memory
  only falls with lower-bit weights, streaming, phased text encoding, AdaLN precompute or fewer tokens.
- **Quality cost is real.** 4-step runs mosaic; TaoMate 3-step "limits the expressiveness of the motion"; Turbo
  oversharpens and gives plastic skin; at 4 steps reference images can be "barely applied". That last one is fatal
  for our identity references.
- **Use:**
  - Drafts and previz: an 8-step LoRA. lightx2v FL2V 8-step for FL2VA; for Ref2VA, A/B lightx2v Ref2V 8-step against
    alibaba-pai Acc 8-step.
  - **Finals: no speed LoRA, 20+ steps.**
  - 20 → 8 steps saves ~50-55% of wall time, e.g. a Track A draft pass of about 2 nights instead of about 4.
  - In ComfyUI with a pruned GGUF, LoRAs need Bambushu's `H3AdaLNLoRAFix strip`. Check that a LoRA keeps the
    ControlNet honoured before trusting it.

## 7. Film-specific rules carried into both tracks
- **N10:** the control pass and the clay clip carry a **blank card**. "NEVER GIVE UP" is composited afterwards.
- **Rain:** it comes from the prompt in both tracks (depth and clay carry none). Gray control is the one experiment.
- **Identity:**
  - four age sheets from one face; score across shots within each look, and between the 17 and 26 looks;
  - two-character shots (N04, N05, N09, N10, S10, S14): check for cross-contamination.
- **Overnight:** one job at a time, display asleep, resumable per-shot queue, every clip QA-gated.
