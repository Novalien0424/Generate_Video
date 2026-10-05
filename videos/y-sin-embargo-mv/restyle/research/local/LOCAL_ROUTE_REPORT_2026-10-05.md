# Local photoreal restyle for "Y sin embargo": route report

Date: 2026-10-05. **Version 2, revised after Fable's review** (`REVIEW_FABLE_2026-10-05.md`: 8 must-fix and 10
should-change items, all accepted; the three largest were re-checked independently: the 87.5 GB LTX pack, the
README's "193 frames requires 64 GB+", and ltx-2-mlx issue #188 on the 32x VAE and faces).
Nothing has been downloaded, installed or run, apart from two read-only checks on this Mac (section 7).

Inputs: five notes in this folder, all sourced and tagged:
- `H3_OPEN_WEIGHTS.md`: the official MiniMax H3 release.
- `OPEN_V2V_MODELS.md`: other open models and community workflows.
- `MAC_RUNTIMES.md`: runtimes, benchmarks and memory on this Mac.
- `H3_COMMUNITY_TOOLS.md`: community H3 tools for continuity, video-to-video and low memory.
- `REVIEW_FABLE_2026-10-05.md`: the independent review.

YouTube examples of each finalist's output: `WATCHLIST_2026-10-05.md`.

Tags: [verified] read in a primary source; [reported] a third-party claim; [measured-local] read on this Mac;
[inference] reasoning.

Constraints (from the user, 2026-10-05):
- No budget for the fal film (~$41-101), so it runs locally and overnight. Time is not a problem.
- Non-commercial proof of concept: any licence is acceptable.
- Models must be current and community-proven.
- Big decisions are reviewed by Fable before the user decides.

The job:
- 62 shots, 5,154 frames (214.75 s), 1920x1080 at 24 fps, 35-208 frames per shot. Cuts are locked to the song.
- We own the Blender scenes. We can render exact depth, outline, normal, ID-matte and pose passes, add extra
  cameras, and extend any shot's action.

The machine [measured-local]:
- Mac mini Mac18,5: Apple M6 (base), 12-core GPU with Neural Accelerators, 32 GB unified memory.
- GPU working-set ceiling 26.8 GB, 182 GB free disk, macOS 27.0.
- No public run of any video model on an M6 exists yet, so every M6 time below is scaled from other Macs. The
  scaling rests on one LLM benchmark of this chip and press numbers, nothing from diffusion models.

---

## 1. Verdict

**This ranking is about runtime maturity, not picture quality.** It ranks what is most likely to produce a
frame-locked clip on this Mac. On expected picture and identity, the evidence points to H3:
- the leading creator in this niche moved from Wan to LTX to H3;
- H3 takes up to 9 reference images;
- its compressor keeps 4x more face detail (16x versus LTX's 32x);
- the hosted H3 ranks #2 for video editing.

So: **LTX is the floor we can build now; H3 is the ceiling, possibly reachable for some shots, if its Mac path
survives a one-shot test.**

1. **A free local route is plausible, but unproven on an M6.** Decide nothing about the whole film before the
   benchmark in section 5: one hour of tests with no model downloads, then one night of runs.
2. **First route: LTX-2.3 22B with a structure IC-LoRA (a control add-on), run natively in MLX
   (`dgrauet/ltx-2-mlx ic-lora`).**
   - **Control:** exact Blender depth and outline passes through Lightricks' Union-Control IC-LoRA. fal's 3DREAL
     IC-LoRA (render-to-real, with the beauty render as control) is the A/B, and the likely winner on rain shots,
     since depth and outline passes carry no rain. 3DREAL loads in ltx-2-mlx unchanged: its missing downscale key
     defaults to 1, which matches fal's own workflow [verified by Fable].
   - **Look and identity:** a photoreal anchor frame per shot. FLUX.2 klein 9B edit (in an upgraded mflux) makes it
     from the Blender frame plus fixed character reference sheets.
   - **Identity recipe:** use dev mode (`--dev-transformer`, the dev model plus the distilled LoRA at 0.5). It is
     what Lightricks' Union recipe and fal's 3DREAL workflow use. It costs about 1.5-2x the default distilled mode,
     which is what the published 15-minute timing measured.
   - **Why first:** it is the only structure-locked path with a published run on a 32 GB Mac (1280x704, 97 frames,
     about 15 minutes on an M2 Pro, distilled mode) [verified: PIPELINES.md]. Its frame counts are exact (8k+1:
     render from the handles, then trim). It avoids the PyTorch-on-Mac bugs.
   - **Not bug-free:** it is a one-maintainer project (125 stars). It had silent bugs this year (#34, #40, #52, #74,
     #75), now fixed. The M6's new matrix units run MLX in reduced precision (TF32) by default, which is untested
     here. Every clip still goes through a QA gate.
3. **Hard limit of the first route: faces in medium shots.** LTX's compressor shrinks each side of the image 32x.
   The project's minimum face (1/8 of frame height) is 88 px at 1280x704. That is 2.75 latent cells across, versus 6
   for H3 at 768p, and fine details (a mole, brows) can't survive that before the model even runs. The maintainer
   says a plain encode-then-decode "already changes small facial details" (#188, 2026-10-04). That makes **per-shot
   routing by face size** the plan, not one route for the whole film (section 3).
4. **Second route, for medium shots with acting faces only if LTX fails them: H3-Base Ref2VA with Fun ControlNet-Union
   2.0, in ComfyUI on PyTorch MPS.**
   - **Setup:** GGUF Q4 transformer (11.4 GB) and the bf16 ControlNet patch (8.4 GB). The INT8 patch depends on the
     INT8 path ComfyUI disables on Macs (#16458).
   - **Unproven on any Mac.** Two 32 GB MacBook Airs ran plain H3, but nobody has published a Mac run with the
     ControlNet. One user reports H3 video guides being silently ignored on MPS (#16673: one report, zero comments,
     a different node). So the first H3 step is a "control honoured?" test.
   - **Speed:** about 2 nights per pass at 480p for those shots. Days at its native 768p.
5. **Not for this Mac:**
   - **Wan 2.1/2.2 VACE and Fun Control:** silent corruption bugs on MPS, no MLX port. It is the best stack on a
     CUDA machine.
   - **Too big, or CUDA only:** Cosmos Transfer, SCAIL-2, Wan-Animate-2.
   - **Wrong job:** ID-V2V keeps the CG faces.
   - **Outdated, or no structure control:** Lucy-Edit, HunyuanVideo 1.5, Bernini, OmniWeaving and similar.
   - **Viggle-Animate:** a curiosity test on one single-character shot only. Its own card warns about multiple
     characters, close interaction and cuts.
6. **What is still unsolved on every route: one woman at four ages, plus Uncle Hai, across 62 separately made shots.**
   - A likeness LoRA is **not** an option on this Mac: the trainer needs 64 GB [verified: ltx-2-mlx and Phosphene
     docs].
   - Identity has to come from carefully curated keyframes, fixed reference sheets, verbatim prompt blocks, and a
     face-similarity gate with retakes.
   - Expect manual keyframe curation for the age looks.
7. **Time, honestly:**
   - About **2 nights per full pass** at M2 Pro speed. One night only if the M6 turns out ≥1.6x an M2 Pro (plausible,
     unmeasured).
   - Dev mode adds 1.5-2x.
   - Keyframes add an afternoon (62 shots x 3-4 candidates x ~1 min).
   - Realistic plan: **2-4 nights per full pass, plus retakes. Still free.**

---

## 2. Candidates side by side

| | **A. LTX-2.3 + Union-Control (MLX)** | **A'. LTX-2.3 + 3DREAL (MLX)** | **B. H3 Ref2VA + Fun ControlNet 2.0 (ComfyUI MPS)** | B'. Viggle-Animate | C. Wan VACE 14B |
|---|---|---|---|---|---|
| Structure lock | Exact depth + outline, frame-aligned | Beauty render as control, frame-aligned | Depth/pose/canny/gray, frame-aligned | Driving video | Depth/outline/pose |
| Identity source | Anchor frame(s); no LoRA training on 32 GB | Same | Up to 9 reference images + prompt | One repainted frame | Reference images |
| Face detail ceiling | 32x VAE: 2.75 cells for a 1/8-height face at 704p | Same | 16x VAE: 6 cells at 768p, 3.75 at 480p | 16x | 8x |
| Frame rule | 8k+1, trim | 8k+1, trim | 17k+5, trained ≥124 frames (56 shots need longer control renders) | 17k+5, node trims | 4n+1, 81-frame chunks |
| Long shots | No `--tile-frames` on `ic-lora`; README: 193 frames needs 64 GB+; S50 (209) must be tested | Same, plus a full-res reference | Fits on the grid up to 15 s | Chunked | Chunked |
| Mac runtime | ltx-2-mlx (MLX) | Same; loads unchanged | ComfyUI on MPS + leejet GGUF | ComfyUI MPS + GGUF; official node 404 | ComfyUI MPS, corruption bugs |
| Proven on 32 GB Mac | Yes (distilled, 97 frames) | No | Plain H3 yes; ControlNet no | No | No |
| Film time per pass (est.) | ~2 nights distilled; ~3-4 dev | ~1.5-2x A | ~2 nights at 480p for the ~20 medium shots | similar to B | 2-3.5 nights at 480p |
| Disk (selective) | ~38 GB distilled + Gemma; ~58 GB with dev mode | +LoRA | ~45 GB | ~12 GB + VAE | n/a |
| Main risk | Faces in medium shots; long-shot memory | Same + cost | MPS correctness; speed; 480p below training resolution | 404 node; cut and two-character warnings | Silent corruption |

---

## 3. Per-shot routing by face size (proposal, after Fable)

These classes come from the shot list; the review proposed them, and they still need a once-over:
- **(a) Close-ups and extreme close-ups, face ≥1/3 of the frame height** (S23, S28, S29, N06, N08, N10, N11, N16,
  N21, N24, N25, S43, S45, S49): LTX at 704p should hold faces.
- **(b) Wides with small or no faces** (S01, S05, S10, S14, S20, S22, N01, N09, N17, N20, N22, N23, S47, S50): LTX is
  fine, because structure carries the shot, not likeness.
- **(c) Mediums with acting faces** (S02-S04, S06-S09, S15-S18, N04, N05, N07, N09, N12-N14, S44, S46, S48, about a
  third of the film): the hard class. Options in order:
  1. LTX dev mode, if the VAE test says faces survive.
  2. **Crop re-render:** a second, tighter Blender camera on the characters (same move, 1.5-2x zoom). Restyle it with
     LTX and composite it back over the full-frame restyle through the ID matte.
  3. H3 at 480-768p.
  4. Keep the EEVEE shot.

Extra tools for specific shots:
- **Multiple anchor frames** (`--image` is repeatable with a frame index). For N12/N13, which change age and outfit
  mid-shot behind wipes, add a second keyframe after each wipe. On the match cuts N13/N14 and N22/N23, pin both sides.
- **Static-shot tier:** about 40 shots have a static camera. For static shots with little motion (S02-S04, S08,
  S15-S18, S43-S47), restyle the set once as a plate and spread it through the frames with Blender's vector passes.
  It can't flicker. Only the characters need the video model. This could halve the compute.
- **Mouth repair, local and free:** `ltx-2-mlx lipdub` (experimental) can re-sync mouths to the vocal stem on N16,
  N21 and N25.
- **N10's "NEVER GIVE UP" card:** the control pass carries a blank card, and the text is composited afterwards
  through a tracked matte. Never generated.
- **Upscaling to 1080p:** per-frame upscalers (Real-ESRGAN, SeedVR2 in mflux) shimmer on hair, rain and haze. The
  default is Lanczos plus mild sharpening, with a video-aware upscale tested on the benchmark.

---

## 4. Risks, ranked

1. **Identity** across 62 shots and four ages, with no LoRA training on this Mac. Watch for cross-contamination in
   two-character shots (her face on him). The four age looks may read as four different women.
2. **Face detail ceiling of LTX's 32x VAE** on medium shots (section 1.3).
3. **No M6 data:** times and memory are scaled estimates, and the long shot (S50) has no memory escape hatch on
   `ic-lora`.
4. **PyTorch-on-Mac correctness** for any H3 run (#16673, #16458, open VAE PR #15902), and MLX's own past bugs.
   Every clip passes a QA gate.
5. **Disk:**
   - The full LTX q8 snapshot is 87.5 GB; download selectively with `--include` (~38-58 GB).
   - The H3 stack is ~45 GB, the FLUX.2 editor 10-30 GB, and frames 10-15 GB per pass.
   - The full LTX snapshot and H3 can't both be on disk.
6. **Film-specific shots:**
   - Singing mouths (gate on jaw opening versus the vocal level).
   - Top-down N01/N23: use `--single-stage` so the refine doesn't drift to eye level.
   - The S27 dolly zoom.
   - Rain shots (3DREAL is the better control there).
   - Tail frames blending into the guide (check the last 16 frames of each clip).
   - LTX audio: always generated on `ic-lora`; strip it before the conform.
7. **Overnight stability on a fan-cooled Mac mini:**
   - The macOS GPU watchdog kills long jobs with the display on (#75): let the display sleep.
   - Set `AGX_RELAX_CDM_CTXSTORE_TIMEOUT=1`.
   - Exclude the model and output folders from Spotlight.
   - Run a resumable per-shot queue, with nothing else open (4 GB of swap was in use during the check).

---

## 5. Benchmark (Fable's revised plan, adopted)

### Step 0: identity floor, about 1 hour, ~7 GB of VAE downloads, no model downloads
Encode and decode one Blender frame of N16, N05, S50 and N23:
- through the LTX-2.3 VAE at 1280x704 and 1536x832;
- through the H3 VAE at 864x480 and 1344x768.

Record face-crop PSNR/SSIM on a contact sheet, and look at the mole and brows. This bounds what each route can ever
return on faces. It also exercises the Mac VAE-corruption path. If LTX at 704p already loses N05's faces, class (c)
moves away from LTX-704p before any night is spent.

### Core shots (plus two stretch shots)

| Shot | Why | Frames (cut → LTX / H3) |
|---|---|---|
| N16 | Frontal singing close-up, hy26, lip shapes | 57 → 65 / 124 |
| N05 | **Two characters** (Hai + hy17 in the club dress), medium, rain, streetlamp: the hard class | 92 → 97 / 124 |
| S50 | Longest shot (208 → 209), crane: the memory stress test | 208 → 209 / 209 |
| N23 | Shortest, top-down, tiny figure, singing: structure only | 35 → 41 / 124 |
| S27 (stretch) | Dolly zoom | 120 → 121 / 124 |
| N12 (stretch) | Age and outfit change mid-shot: multi-anchor test | 49 → 49 / 124 |

### Runs, in order
1. LTX Union, distilled, 1280x704, depth + outline, frame-0 anchor, on all core shots.
2. The same in dev mode on N16 and N05.
3. 3DREAL Strong-v2 in dev mode with the beauty pass on N05 and N23.
4. `--single-stage` on N16 and N23.
5. Only if N05's faces fail in runs 1-4: H3 Ref2VA + Fun ControlNet 2.0 (bf16 patch) at 864x480 on N05. First, a
   control-honoured check: a deliberately wrong control video must change the clip.
6. Optional: Viggle on N16.

### Record per clip
- wall time, seconds per frame, peak memory and swap growth;
- exact frame count;
- edge overlay against the Blender outline (mean and worst frame);
- face similarity to the approved reference (ArcFace cosine, mean and 5th percentile), and across shots;
- a cross-contamination check on N05;
- jaw opening versus vocal level on N16;
- the last 16 frames versus the control;
- colour drift, and flicker on a static region.

### Pass thresholds (proposal; calibrate the face numbers against Step 0)
- exact frame count; no black or NaN frames;
- peak memory ≤25 GB with no swap growth;
- edge overlay ≥ the skill's 17 dB anchor threshold;
- face cosine mean ≥0.5 and 5th percentile ≥0.35;
- no cross-contamination; S50 completes;
- time ≤2x the estimate.

A route passes a shot class only if every core shot in that class passes.

### Decision gate
Quote the film in nights per shot class. List which class (c) shots go to LTX dev, a crop re-render, or H3, and
which stay EEVEE if nothing passes.

### Downloads
- Step 0: ~7 GB.
- LTX: ~38 GB distilled + Gemma, ~58 GB with dev mode.
- FLUX.2 klein 9B, quantized: 10-30 GB.
- H3 stack: ~45 GB, only if run 5 is needed (delete or skip the parts of LTX that aren't needed first).
- All from Hugging Face, which is fast on this network.

---

## 6. How the first route would run per shot (after the benchmark)

1. Blender renders the passes (beauty, normalized depth, outline; sizes divisible by 64) to the next 8k+1 length,
   from the shot's own handles. Then the clip is trimmed back to the cut.
2. FLUX.2 makes 3-4 keyframe candidates. Pick by edge overlay against the Blender frame.
3. Run `ltx-2-mlx ic-lora --dev-transformer --lora <Union or 3DREAL> 1.0 --video-conditioning <pass>.mp4 1.0
   --image key0.png 0 1.0 [--image keyN.png N s] -W 1280 -H 704 -f <8k+1> --frame-rate 24 --low-ram` under
   `caffeinate -ims` (display allowed to sleep).
4. QA gate: the render-to-real skill's `qa.py` and `qa_face.py`, pointed at local output.
5. Strip the audio, conform, upscale, then `assemble.py --src restyled` and `verify.py`.

The render-to-real skill's segmentation, prompts (`bible.json`, `beats.json`), QA and conform carry over. Only the
job runner changes, from fal HTTP calls to a local queue. That skill change comes after the user's decision.

---

## 7. Conflicts between the notes, and how they were settled

| Topic | Settled |
|---|---|
| H3 speed (15-18 h vs 3-7 h per pass) | Both are right for different setups: ComfyUI MPS with ControlNet and shots padded to ≥124 frames, versus MLX 4-bit without dense control. The structure-locked H3 route is the slow one. |
| H3 in ComfyUI on a Mac ("no reports") | Wrong: two 32 GB MacBook Air runs exist (#15967: 352x608, 3 s, 11 min 53 s; MiniMax #56: 1 h 32 min). Neither used ControlNet. |
| INT8 on MPS ("fixed by PR #16286") | PR #16286 closed **unmerged**. #16458 (native INT8 disabled on MPS) is open. Use GGUF and the bf16 ControlNet patch. |
| Mac VAE pad corruption (PyTorch #194922, ComfyUI PR #15902 open) | Not reproduced on this Mac: 0% bad values in fp32/fp16/bf16 up to 1344x768 on M6 / macOS 27.0 / torch 2.8 [measured-local]. Newer torch untested. Step 0 re-tests it. |
| LTX disk (~26 GB) | The repo snapshot is 87.5 GB [verified: HF API]; selective download is ~30-58 GB. |
| 960x544 as a faster size | Not legal: sizes must be divisible by 64. Use 1024x576. |
| `--tile-frames` for long shots | Not available on `ic-lora`; the README says 193 frames needs 64 GB+. S50 goes in the benchmark. |
| Likeness LoRA as identity fallback | Not trainable on 32 GB (needs 64 GB). Dropped. |
