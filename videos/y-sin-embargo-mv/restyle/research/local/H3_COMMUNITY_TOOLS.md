# MiniMax H3: community tooling for continuity, structure-preserving V2V, low memory and Mac

Research date: 2026-10-05. Scope: community repos and model repacks around MiniMax H3 (open-sourced 2026-08-03),
judged for our job: restyling 62 locked Blender/EEVEE shots (35–208 frames, 24 fps, 5,154 frames) into photoreal
video locally on an M6 base / 32 GB unified memory Mac, with frame counts locked and two consistent characters.
Nothing was downloaded, installed or run. Evidence comes from READMEs, source files, issues and HF model cards,
read through `gh`, the HF API and raw URLs.

Tags: **[verified: URL]** = I read it in source/README/model card at that URL. **[reported: URL]** = a claim by
the author or a user that I could not reproduce (benchmarks, quality claims). **[inference]** = my own reasoning.
Star counts and dates are from the GitHub API on 2026-10-05 (pushed = last push).

Priority note from the user (mid-task): non-commercial proof of concept, so license is not a blocker. Weight toward
maintained tools with shown results. Hype or unproven repos are flagged in §7.

---

## 0. TL;DR for our job

1. **A Blender render can drive H3 with frame-exact timing, through four community-proven routes.** All of them
   generate on H3's `17k+5` frame grid, so you generate the next grid length and trim:
   - **Fun ControlNet-Union (depth/pose/canny) + Ref2VA reference images.** This is the strongest structural lock and
     ships natively in ComfyUI ≥0.35 (`MiniMaxH3FunControlNetApply`). We can render exact depth and pose passes.
   - **Viggle-Animate.** Takes a driving video plus one repainted frame, needs no text encoder, and Viggle says it
     keeps motion, camera and timing. Its ComfyUI node trims back to the source frame count.
   - **seitanism's "V2V Latent Motion Transfer".** A 0.9995 fractional-denoise residue of the source latent, combined
     with `<Video 1>` as a Ref2VA reference.
   - **Plain Ref2VA "v2v/rv2v" with the render as `<Video 1>`.** Used by AIMixer Director, tritant Extender, MacroSony
     and the Civitai character-replace workflows.

   Nobody has published a community recreation of the hosted "3d-to-video" mode. The closest thing is one
   greybox-previz showcase.
2. **Motion Context chaining is for continuing a shot, not for hard cuts.** It pins the previous clip's last frames
   into the head of the next clip. Across a cut it either merges both framings or needs a held "airlock". For
   cross-shot identity and continuity, the community uses shared reference images (up to 9 per clip),
   `subject_definitions` prompt blocks, per-scene asset libraries and colour-carry nodes.
3. **Memory floor.**
   - CUDA users run H3 with 8 GB VRAM + 16 GB RAM (FreeVideo, or the 8 GB laptop workflows) and with 12 GB VRAM +
     32 GB RAM (`--lowvram`, int8 DiT, NVFP4 text encoder, Turbo 4-step).
   - On Macs, people have actually run H3 in 32 GB only with **antirez/h3.c** plus `--ssd-streaming`: DiT about
     2 GiB resident, VAE peak 9.45 GiB. Reported on an M5 base MacBook Air 32 GB and an M1 Max 32 GB
     (1344×768×124 f in 92 min, 12.7 GB peak).
   - ComfyUI-on-MPS H3 has no success or failure report anywhere I could find.
4. **Mac blockers.**
   - Every recommended quant format (`int8_convrot`, `fp8_scaled`, `nvfp4`, W4A8, NF4/bitsandbytes) depends on CUDA
     kernels or dtypes. On a Mac only GGUF (leejet/ComfyUI-GGUF, added H3 2026-08-30) or bf16 remain.
   - SageAttention, SolAttn/Triton, comfy-kitchen attention and NVENC/RTX-VSR appear in many example graphs. They must
     be swapped for PyTorch SDPA (the packs fall back cleanly; only NVIDIA-specific paths call `.cuda()`).
   - h3.c's Metal text encoder fails with long reference videos (about 90–120 frames cap) — this hits our 35–208-frame
     shots.
   - The H3 latent upscaler only runs on CUDA, ROCm or CPU.

---

## 1. H3 facts the tools depend on

- **Frame grid.** Clip length must be `17k+5` (5, 22, 39, 56, 73, 90, 107, 124, 141, 158, 175, 192, 209…). Latent
  steps alternate 1,4,4,4,4 frames, so a clip is `5k+2` latent steps. Native 24 fps; audio latent at 40 Hz; output
  audio is 32 kHz.
  [verified: https://github.com/NikoDemon80/ComfyUI-H3-Motion-Context/blob/HEAD/nodes.py ;
  https://github.com/leejet/stable-diffusion.cpp/blob/master/docs/minimax_h3.md]
  - Our shots map to 39…209. The 208-frame shot needs a 209 render with 1 frame trimmed; a 35-frame shot needs 39
    with 4 trimmed [inference]. Real handles can be rendered in Blender instead of padding: the project
    CLAUDE.md already keeps action and camera moving through ±0.5 s (12-frame handles), so most shots can be
    rendered straight to the grid length [inference].
- **Canvas.** Width and height in multiples of 32; short side ≤768; area ≤768×1344. `MiniMaxH3ReferenceToVideo`
  adapts reference video to the canvas internally, which is 1344×768 for 16:9.
  [reported: https://github.com/FlowForgeLabAi/MiniMax-H3-8GB-Workflows ;
  https://github.com/MacroSony/minimax-h3-chained-character-swap/blob/main/references/RECIPE.md]
  - 1920×1080 output therefore needs an upscale step [inference].
- **Text encoder is Qwen3-VL-32B,** truncated to 50 layers with its vision tower. It also reads reference
  images and videos; videos are sampled at 2 fps for Qwen while the full 24 fps latents condition the DiT.
  [verified: https://github.com/leejet/stable-diffusion.cpp/blob/master/docs/minimax_h3.md]
- **Packed sequence size.** Measured 37,966 rows for a 5 s 1344×768 clip.
  [reported: https://github.com/mrbizarro/minimax-h3-mlx]
  - By the same arithmetic our longest shot is about 63k rows at 1344×768 and about 25k at 864×480 [inference].
- **Two DiT checkpoints.** `fl2va` handles text, first frame and last frame; `ref2va` handles up to 9 pictures,
  3 videos and 3 audio references. They are separate checkpoints.
  [verified: https://huggingface.co/unsloth/MiniMax-H3-GGUF ;
  https://github.com/tritant/ComfyUI_MiniMax_H3_Extender]

---

## 2. Continuity (Q1)

### 2.1 How Motion Context chaining works

Main repo: **NikoDemon80/ComfyUI-H3-Motion-Context** (1,163★, GPL-3.0, pushed 2026-09-06, needs ComfyUI ≥0.34)
— https://github.com/NikoDemon80/ComfyUI-H3-Motion-Context

- **What gets pinned.** The last N frames of clip A (N = 5/22/39/56; 22 is recommended) are sliced straight out of
  clip A's AV latent. A Save/Load Latent pair carries it across runs. The frames are pinned as keyframe blocks at
  the **head** of clip B, and a Trim node removes those N frames (and the matching audio) after decoding.
  [verified: README + nodes.py]
- **Why the latent path matters.** It avoids a decode/re-encode round trip; the README calls that round trip the
  source of colour drift and softening down a chain. A lossy `context_frames` path still exists.
  [verified: same]
- **Audio.** Pinned audio is re-timed onto clip B's timeline so the track continues rather than being imitated.
  Seam correlation rose from about 0.45 to 0.95+.
  [reported: same]
- **Resolution** cannot change mid-chain on the latent path [verified: same]. Workaround: the
  `shisa84/ComfyUI-H3MotionContextResize` node (5★, pushed 2026-09-20) bislerp-resizes a saved context latent; its
  pinned frames are never re-denoised [verified: https://github.com/shisa84/ComfyUI-H3MotionContextResize].

### 2.2 Limits

- **Quality decays down a chain.**
  - Audio dulls first; picture holds better. Turbo LoRAs and Spectrum step-skipping make it worse.
    [reported: Niko README]
  - Users see "contrast increases with every new join" (6 clips). Niko's view: this is generic to video models,
    unsolved. [reported: https://github.com/NikoDemon80/ComfyUI-H3-Motion-Context/issues/27]
  - A colour-shift issue is still open; the maintainer plans to integrate ethanfel's latent colour carry.
    [reported: https://github.com/NikoDemon80/ComfyUI-H3-Motion-Context/issues/44]
  - seitanism: "you cannot fully prevent degradation/drift/burn-in" on long extensions. Mitigations: chain 3–4 clips
    at most, add cuts or camera movement, join chains with the AV Bridge.
    [reported: https://github.com/seitanism/ComfyUI-H3-Motion-Context-MultiRef/issues/14]
- **Colour residue at seams.**
  - **beijinren/ComfyUI-H3-Context-Noise** (18★, single commit 2026-08-18) injects tapered noise into the pinned
    context (22 f; 0.45 flat, tapering to 0.10 over the last 3 frames). This forces re-synthesis from the
    references instead of copying the previous clip's colours. The recipe comes from MacroSony's character-swap
    POC. [verified: https://github.com/beijinren/ComfyUI-H3-Context-Noise]
  - MacroSony measured sharpness at 0.792 with a clean context, 0.865 with constant noise (which leaks at the
    boundary), and 0.855 with the taper.
    [reported: https://github.com/MacroSony/minimax-h3-chained-character-swap/blob/main/references/LIMITATIONS.md]
- **Texture ratchet** (waxy skin, invented detail across a chain).
  - **dntpi/ComfyUI-H3-Refine** (4★, one commit 2026-09-24, marked "beta") adds a 2-step low-denoise refine pass
    after each chain link, plus "H3 Chain Tone" compensation. It is extracted from dntpi/ComfyUI-Hand-Tie-Clips
    (10★). [verified: https://github.com/dntpi/ComfyUI-H3-Refine]
  - Low adoption; treat it as experimental.
- **Other drift and colour tools.**
  - MAINodes `H3 Drift Control` / `H3 Delta Color Carry` (alpha) [verified: https://github.com/matlowai/ComfyUI-MAINodes].
  - ethanfel `latent_color_carry.py` / `drift_control.py`; Niko calls the colour carry "a genuine solution" and the
    drift control "fragile".
    [reported: https://github.com/NikoDemon80/ComfyUI-H3-Motion-Context/issues/44 ;
    https://github.com/ethanfel/ComfyUI-MiniMaxH3-Context-Loop]
  - tritant's per-clip colour editor (non-destructive saturation, contrast and brightness after decode)
    [verified: https://github.com/tritant/ComfyUI_MiniMax_H3_Extender].

### 2.3 Can Motion Context carry continuity across hard cuts? Mostly no.

- **The model merges contradictions.** If clip N ends on a close-up of A and clip N+1's prompt asks for a two-shot of
  B and C, "you get all three". The fix is an "airlock": hold clip N's framing for about 2 s, then cut inside clip
  N+1. Joins that skip the airlock "measure like two different rooms spliced together".
  [reported: Niko README, "Writing prompts for a chain"]
- **Cuts inside the source break Ref2VA replacement.** After a cut, identity reverts to the source and the
  background can collapse. One `[Shot N] At MM:SS.mmm` paragraph per cut helps; "frequent cuts" are listed as
  out of scope.
  [reported: https://github.com/MacroSony/minimax-h3-chained-character-swap/blob/main/references/GOTCHAS.md]
- **Character-swap LoRA and Viggle-Animate have the same weakness.** The LoRA card says "hard cuts can become zooms
  or gradual repositioning" [reported: https://huggingface.co/akatz-ai/MiniMax-H3-Character-Swap-LoRA]. Viggle says
  quality drops on "shots that cut" [reported: https://huggingface.co/Viggle/Viggle-Animate].
- **Implication for us.** Generate each locked shot independently, at most one generation per shot (208 f < 15 s).
  Carry continuity through shared references and colour matching, not Motion Context. Motion Context is only
  useful if a shot is longer than one generation or must butt seamlessly against the next shot of the same take.
  [inference]

### 2.4 Per-shot queues with shared references (identity lock)

| Tool | ★ / pushed | What it gives us | Evidence |
|---|---|---|---|
| **tritant/ComfyUI_MiniMax_H3_Extender** | 293★ / 2026-10-04, Apache-2.0 | Clip cards; **Motion Context ON/OFF** (OFF means independent shots that can be re-rendered in any order); global refs (≤9 pictures, ≤3 videos, ≤3 audio) plus per-clip local refs; "Choose Ref" grabs any frame as a `<Picture N>`; disk latent cache; Full-Batch interrupt and resume; `.ext` project save that embeds refs; per-clip LoRA and colour editor; auto-resamples ref video fps to 24; optional latent refine/upscale (auto-downloads the LBH upscaler from HF with a SHA-256 check). Author says it is the "final feature release". | [verified: README + source https://github.com/tritant/ComfyUI_MiniMax_H3_Extender]; active issue tracker (#83 has 22 comments) |
| **AIMixer/ComfyUI_MiniMaxH3_Director** | 2,167★ / 2026-09-30, 162 open issues | Single-node timeline with modes t2v/i2v/fl2v/r2v/**v2v/rv2v**; "Common params" shared refs and prompt across groups; smart shot-split of an uploaded video (PySceneDetect); run-select per segment; optional segment continuity (Niko's approach); refine/upscale; pack import/export (zip of timeline and media). | [verified: https://github.com/AIMixer/ComfyUI_MiniMaxH3_Director/blob/main/README_EN.md]. Its prompt-enhancer templates are copied from ByteDance **Bernini**, not from H3 (`lib/official_pe_templates.py`), so H3 may not honour their "depth-to-video" or "stylization" task phrasing [verified file header; inference] |
| **ethanfel/ComfyUI-MiniMaxH3-Context-Loop** | 497★ / 2026-10-03 | Multi-scene project: one reusable sampler body; per-scene review, retake, checkpoint and resume; Project Asset Carousel of tagged pictures; per-scene generation profile (carry motion or not); masked editing; deferred upscaling; latent colour carry. | [verified: https://github.com/ethanfel/ComfyUI-MiniMaxH3-Context-Loop] |
| **seitanism/ComfyUI-H3-Motion-Context-MultiRef** | 252★ / 2026-09-05, Update 9 | "Music Video" workflow: up to 20 clips around one master song with shared reference images; AV Bridge; custom keyframes; masked inserts. | [verified: https://github.com/seitanism/ComfyUI-H3-Motion-Context-MultiRef] |
| z532610647/ComfyUI-H3ShotQueue | 2★ / 2026-10-03 (two days old) | Sequential shot queue replacing `MiniMaxH3ReferenceToVideo`: shared asset library, ≤7 pictures per shot, JSON/ZIP import with scene/shot numbers. **README states no real H3 GPU generation was run for this release.** Unproven. | [verified: https://github.com/z532610647/ComfyUI-H3ShotQueue] |
| Ltamann/…Auto-Chain-addon | 45★ / 2026-09-01 | Audio-split auto-chain; reuses the previous clip's final frame as the next image ref; ships a "Character replacement from Video + Subject Image" workflow. Committed `__pycache__`. | [verified: https://github.com/Ltamann/ComfyUI-H3-Motion-Context-Auto-Chain-addon] |
| AraneaQwQ/ComfyUI-H3-ClipStream | 14★ / 2026-10-04 | Clip bin plus Motion Context chaining. | [verified metadata only] |
| Luisacaotica/ComfyUI-MiniMaxH3Mod ("RefMod") | 316★ / 2026-09-29, "under construction" | Pre-encodes and saves reference latents (optionally token-compressed) into reusable `.safetensors` bundles. Cuts re-encoding and reference tokens across many shots; README admits identity, clothing and background "can still mix". | [verified: https://github.com/Luisacaotica/ComfyUI-MiniMaxH3Mod] |

**Identity-lock recipe the community converges on.**
- Put a `subject_definitions:` block at the **start of every clip prompt** that maps `<Picture N>` to `<Subject N>`.
  A reference can also define the environment.
  [reported: tritant README; MacroSony six-section prompt template
  https://github.com/MacroSony/minimax-h3-chained-character-swap/blob/main/references/GOTCHAS.md]
- Use `ref_image_size = max` for better identity at a higher compute cost.
  [reported: https://www.runcomfy.com/comfyui-workflows/minimax-h3-fun-control-in-comfyui-depth-and-pose-video]
- Add a **face close-up reference**; close-ups fail with only a full-body sheet.
  [reported: MacroSony LIMITATIONS]
- Expect a **seed lottery**: some seeds return output equal to the source (no replacement), so run several seeds per
  segment. [reported: same]
- **Character LoRAs** are trainable with ostris/ai-toolkit's Ref2VA training adapter. Example: akatz trained a swap
  LoRA on a 32 GB RTX PRO 4500 overnight.
  [reported: https://huggingface.co/akatz-ai/MiniMax-H3-Character-Swap-LoRA]
  - Not realistic on our Mac [inference].

---

## 3. Structure-preserving V2V (Q2)

### 3.1 seitanism "V2V Latent Motion Transfer" (the "v2v motion transfer" in the repo description)

Source: `h3_v2v_fractional.py` and `example_workflows/NEW - V2V Latent Motion Transfer (with upscale and de-rope).json`
[verified: https://github.com/seitanism/ComfyUI-H3-Motion-Context-MultiRef]

- **Mechanism.**
  - It does **not** use pose, depth or masks by default. The source video (and its audio) is VAE-encoded **into the
    target latent**. A near-1 denoise mask (`global_strength` default 0.9995, useful range 0.995–0.9997) leaves a
    faint residue of the source latent; the scheduler stays at denoise 1.0.
  - The same source clip is also wired as `<Video 1>` into `MiniMaxH3ReferenceToVideo`. Two `<Picture N>` refs
    supply new identities, and the prompt states that `<Video 1>` provides "choreography, body motion… camera
    framing, camera movement, perspective, pacing".
  - The masks are quantised on a 1/4096 grid (0.9998 rounds to 1.0) and patched to FP32 transport.
  - `mode = spatial` with `source_mask` gives separate inside and outside strengths [verified: node inputs]. Blender
    can render character mattes for this [inference].
- **Settings in the example.**
  - Pass 1: `fl2va_pruned_int8_convrot` UNet, 1280×704, 107 frames, 20 steps, er_sde/beta.
  - Pass 2: de-rope (MAINodes TimeSmear), 1.5× latent upscale (LBH), and refine at 1920×1056 for 6 steps at denoise
    0.4 with a 768p turbo 8-step LoRA, plus KJNodes ChunkFeedForward/LowVRAMAttention.
  - "Memory-heavy… can easily push large runs into OOM… even on a 5090."
  - [verified: workflow JSON and notes]
- **Frame count and camera.**
  - Target length must be on the grid and the source must have at least that many frames (`source_fit`
    start/center/end; it errors otherwise).
  - `H3ExactRecover` restores the 24 fps timeline after de-rope by frame selection, not resampling. So the output
    frame count is the chosen grid length, and the time base is exact.
    [verified: source + https://github.com/matlowai/ComfyUI-MAINodes README]
  - Camera following is "guidance", not a hard lock; no metrics are published [inference].
- **Could a Blender render drive it?** Yes, mechanically: render each shot (with handles) to the next grid length at
  constant 24 fps and use it as the source [inference]. Open risk: the 0.9995 residue was tuned on live footage. With
  EEVEE colours and shading the residue may pull the look back toward CG, which would argue for a higher
  `global_strength`, depth ControlNet or Viggle instead. Untested [inference].

### 3.2 Plain Ref2VA edit with `<Video 1>` (character replacement and "v2v")

- **AIMixer Director `v2v`/`rv2v`.** Each segment of an uploaded source is bound as `ref_video_0` (`<Video 1>`) in
  stock `MiniMaxH3ReferenceToVideo`; rv2v adds ≤9 pictures and ≤3 audios. There is no latent residue and no
  ControlNet. Frame counts are rounded up to `17k+5`, then output is trimmed to the target (`pad_or_trim_frames`).
  [verified: `director/executor_core.py`, `director/frame_align.py`]
- **tritant Extender video refs.** Pitched for "character replacement, motion transfer, pose and body-performance
  transfer, camera-motion transfer, timing preservation", and aligns reference video to `17k+5` automatically.
  [verified README]
- **MacroSony/minimax-h3-chained-character-swap** (29★, 2026-08-15). An agent skill with a guarded runner and seam
  audits. "Video 1 owns every output timestamp's motion, framing and environment". Acceptance rule: "every delivered
  frame maps to a unique source timestamp". Works for slow-to-medium motion; does not give "hard pose/keypoint
  control". [verified: https://github.com/MacroSony/minimax-h3-chained-character-swap]
- **Civitai "mini max character replace – turbo LoRA 4 steps"** (v1.1). Ref2VA plus pruned Turbo, 4 steps.
  [reported: https://civitai.com/models/2843905/mini-max-character-replace-with-turbo-lora-4-steps]
  - RunComfy hosts a "Character Replacement (SAM3 + Ref2VA)" variant.
    [reported: https://www.runcomfy.com/comfyui-workflows/minimax-h3-character-replacement-comfyui-sam3-ref2va]
- **BiggerFishy/comfyui-minimax-h3-studio** (10★, 2026-10-03, no license). A ZIP release of a workflow plus two
  custom-node packs: SAM3/rectangle/full-frame masked inpainting and character replacement. Tested on an RTX 4090
  24 GB with 32 GB RAM: 3 s at 0.8 MP, 8 steps, 4 m 14 s. It monkey-patches ComfyUI's safetensors reader at startup
  and its launcher rejects Sage/Flash/Kitchen. **It says it requires PyTorch/CUDA.** Reference-to-video and
  first-to-last-frame (FL2V) modes are "experimental and may not work well".
  [verified: https://github.com/BiggerFishy/comfyui-minimax-h3-studio]
  - An unlicensed mirror exists at vivi-gomez/minimax-h3-character-replacement-SIMPLE.
- **akatz-ai/MiniMax-H3-Character-Swap-LoRA** (15.8k downloads, 292 likes). Ref2VA LoRA trained on 94 image-edit
  triplets; "often preserved the background more closely than the base model". 4–5 s shots are better than 14 s;
  drifts on long windows and cuts. [reported: https://huggingface.co/akatz-ai/MiniMax-H3-Character-Swap-LoRA]
- **Masking helpers.**
  - drozbay/MaskVidExperiments (211★, 2026-09-11): stable subject crop/uncrop and latent-space masks; pure ComfyUI,
    no deps. [verified: https://github.com/drozbay/MaskVidExperiments]
  - Used by LeonQ8/ComfyUI-ALLinONE-MinimaxH3 (339★, 2026-09-27) "Mask" mode with SAM3.1.
    [verified: https://github.com/LeonQ8/ComfyUI-ALLinONE-MinimaxH3]
- **Does it keep frame count and camera?** Output length is the requested grid length and the tools trim to the
  source, so yes for frame count. The camera is followed from `<Video 1>` "not guaranteed" style; the hosted fal
  3d-to-video documents the same caveat (see the user's render-to-real skill notes) [inference].

### 3.3 Viggle-Animate: a Ref2VA fine-tune for edit propagation (the most relevant new find)

Model: Viggle/Viggle-Animate (20.3k downloads, 279 likes, created 2026-08-31), a 33.1 B full fine-tune of H3 `ref2va`
with a DMD-distilled LoRA for 3 forward passes.
[verified: https://huggingface.co/Viggle/Viggle-Animate]

- **Inputs.**
  - A driving video plus **one of its own frames repainted** in any image editor. It need not be the first frame;
    the still has no frame index.
  - **No text encoder at runtime**: a frozen 362-token embedding ships with the weights. That removes the 32 B Qwen
    from memory.
  - Viggle says "motion, camera and timing untouched" and "accurate pose transfer on fast motion".
    [reported: same]
- **Limits.** Several characters, close interaction and shots that cut reduce quality. bf16 needs ≥96 GB; there is a
  `--offload` path (~12 GB resident).
  [reported: same]
- **Quants.**
  - ComfyUI repack by drbaph: pruned int8_convrot 21 GB, DMD LoRA r64 0.94 GB.
    [verified: https://huggingface.co/drbaph/Viggle-Animate-ComfyUI]
  - **Abiray pruned GGUF: Q3_K_M 8.9 GB, Q4_K_M 11.6 GB, Q5_K_M 14.1 GB, Q6_K 16.7 GB.**
    [verified: https://huggingface.co/Abiray/Viggle-Animate-pruned-GGUF]
- **ComfyUI nodes.**
  - The official link (Saganaki22/ComfyUI-Viggle-Animate-H3) now returns **404**. An unofficial mirror is
    goofyrodent/comfyui-viggle-animate-h3 (0★, 2026-10-02).
  - The mirror shows: "Single-shot `length` is a maximum: a 56-frame input automatically generates 56 frames.
    Off-grid inputs round up to the next 17k+5"; "Chunked Sampler trims decoded grid padding to the loaded source
    frame count". It also has windowed 124-frame chunks with a 22-frame overlap.
  - No CUDA-only calls in the node source.
  - [verified: https://github.com/goofyrodent/comfyui-viggle-animate-h3]
  - Other node repos: aireet/viggle-animate-workflow (2★) and Tablaski/VK-Viggle-Animate-Swapping-Nodes (0★,
    "identity drift" fixes).
- **Fit for us.** Render the shot in Blender, photoreal-repaint one frame (both characters and the set) with an image
  model, then propagate.
  - Frame count is locked and there is no text encoder, which makes it the most memory-friendly H3 V2V path.
  - Whether a **whole-frame** CG→photoreal repaint propagates as well as a character swap is untested; Viggle only
    advertises character replacement.
  - [inference]

### 3.4 Fun ControlNet-Union (depth/pose/canny from Blender passes) plus Ref2VA identity

- **Weights.** alibaba-pai v1 (5 conditions) and v2.0 (8 conditions: Canny, Depth, HED, MLSD, Pose, Scribble, Layout,
  Gray; plus inpaint). Guidance-distilled at cfg 1.0. Output frames "snap down to the largest 17n+5… capped at 15 s",
  aspect from the control video.
  [verified: https://huggingface.co/alibaba-pai/MiniMax-H3-Fun-Controlnet-Union-2.0]
- **ComfyUI.**
  - Core ≥0.35 has `MiniMaxH3FunControlNetApply` + `ModelPatchLoader` (PR #15975).
  - The official template wires it with `MiniMaxH3ReferenceToVideo` (ref2va), so **reference images for identity
    work on top of the control**.
  - Control longer than the target is trimmed; shorter control holds its last frame; length can be linked to the
    control video's batch size.
  - [verified: https://github.com/Comfy-Org/workflow_templates/blob/main/templates/video_minimax_h3_fun_controlnet_union.json]
  - Repacked weights: v1 pruned bf16 4.22 GB / int8 2.30 GB; v2.0 pruned bf16 8.38 GB / int8 4.53 GB.
    [verified: https://huggingface.co/Comfy-Org/MiniMax-H3]
- **Community.**
  - wyzborrero/ComfyUI-H3-FunControl (43★, 2026-09-15) was the first working node; its README explicitly mentions
    "a depth or pose pass out of a 3D package" and documents silent-failure traps. Core now converges with it.
    [verified: https://github.com/wyzborrero/ComfyUI-H3-FunControl]
  - T8mars has an advanced apply node.
- **Behaviour reports.**
  - Depth 0.6–1.0; with depth+pose keep the total strength ≤1.0; control end around 0.6.
    [reported: https://www.runcomfy.com/comfyui-workflows/minimax-h3-fun-control-in-comfyui-depth-and-pose-video]
  - A search snippet attributed to an InstaSD guide said depth alone let the figure drift in distance while pose held
    scale. The page returned 403 to me, so this is only a search-result summary.
- **Fit for us.** This is the tightest frame-by-frame structure lock among the community tools. Blender gives exact
  depth (and pose, if we draw a DWPose-style skeleton from the rig) [inference]. It costs +4–8 GB weights and needs a
  ref2va-compatible stack.

### 3.5 Other structure tools

- **matlowai/ComfyUI-MAINodes** (213★, 2026-09-21). "De-rope" fixes fast-motion smearing by time-dilating hot spans,
  re-generating with V2V init, then `H3ExactRecover` (frame selection, so timing is preserved). It also has a
  repair-a-few-frames node.
  - Three open issues report breakage on newer ComfyUI (#4, #5, #7): fragile.
  - [verified: https://github.com/matlowai/ComfyUI-MAINodes ; issues]
  - MATLOWAI/MiniMax-H3-Motion-Adapter LoRA supports it.
    [reported: https://huggingface.co/MATLOWAI/MiniMax-H3-Motion-Adapter]
- **Cseti CrossView-Warp Ref2VA LoRA.** Depth-warp (MoGe) as an `Add Guide` at frame 0 plus the source as Ref2VA
  video: a precedent for "geometry from one input, appearance from another".
  [verified: https://huggingface.co/Cseti/MiniMax-H3_Ref2VA-LoRA-CrossView-Warp_v1]
- **T8mars "Meridian"** (in the 1,158★ T8 mega-pack): image/video camera re-moves using a VGGT-Omega geometry model;
  source-time editing. [verified README: https://github.com/T8mars/comfyui-minimax-h3-audio-T8]
- **Community recreation of hosted "3d-to-video"** (fal `minimax/h3-max/3d-to-video`): **none found.**
  - GitHub repo search for "3d2v", "3d-to-video", "render-to-real", "blender minimax" and "h3 白模" gave nothing.
  - The only greybox example is zakkaart88-debug/auvra-showcase (0★): a showcase (not code) of "Blender 白模预演 → H3"
    using greybox geometry as a reference video, with one comparison MP4.
    [verified: https://github.com/zakkaart88-debug/auvra-showcase]
  - SilenWang notes that H3-Context-IR and the 2K regeneration are cloud-only.
    [reported: https://github.com/SilenWang/comfy-h3-container]

### 3.6 Suggested local test matrix for one shot [inference]

| | input from Blender | identity | timing | memory (Mac) | risk |
|---|---|---|---|---|---|
| A | depth (+pose) pass → Fun ControlNet; prompt + 2–4 photoreal refs (Ref2VA) | refs | exact (grid + trim) | DiT Q4 GGUF 10.6 GB + CN 4–8 GB + TE phase | depth-only drift; ControlNet bf16 size |
| B | EEVEE beauty → Viggle-Animate + one frame repainted photoreal | the repainted frame | exact (node trims) | GGUF Q4 11.6 GB, no TE | whole-frame restyle unproven |
| C | EEVEE beauty → Ref2VA `<Video 1>` (+refs), optional seitanism 0.9995 residue | refs | exact | DiT Q4 + TE phase | CG look leaking back; seed lottery |

---

## 4. Memory (Q3)

### 4.1 Weight sizes (what must fit)

- **Comfy-Org/MiniMax-H3 repack** [verified: https://huggingface.co/Comfy-Org/MiniMax-H3]
  - DiT (fl2va or ref2va):
    - bf16 66.3 GB; int8_convrot 34.0 GB
    - pruned: bf16 40.2 GB, fp8_scaled 21.0 GB, int8_convrot 21.0 GB, w6a8 16.0 GB
  - Qwen3-VL-32B text encoder: bf16 51.5 GB, int8_convrot 27.1 GB, nvfp4_awq 15.7 GB
  - VAEs: video fp16 5.21 GB (int8 2.81 GB); audio fp32 0.61 GB
  - Turbo LoRAs 1.96 GB each
  - "Prefer int8_convrot if you can use pytorch with cu130"; nvfp4 "does not require Blackwell".
- **GGUF, unsloth** (pruned DiT): Q2_K 6.7 GB, UD-Q2_K_XL 8.1, Q3_K 8.8, Q4_K 11.4, Q5_0 13.9, Q6_K 16.6, Q8_0 21.4.
  Text encoder Q2_K_M 13.1 GB, Q4_K_M 18.2 GB. Demo: UD-Q2_K_XL at 960×544×124 f, 8 steps. Its example uses
  `sd-cli --backend te=cpu --offload-to-cpu`.
  [verified: https://huggingface.co/unsloth/MiniMax-H3-GGUF]
- **Other GGUF sources**
  - leejet (sd.cpp author): pruned Q4_K_M 11.4, Q2_K_M 6.7 (ref2va), TE Q4/Q2 [verified:
    https://huggingface.co/leejet/MiniMax-H3-GGUF].
  - Abiray: pruned Q3_K_M…Q8_0 8.9–21.6 GB; TE Q4_K_M 13.6 GB [verified:
    https://huggingface.co/Abiray/MiniMax-H3-Pruned-GGUF ; https://github.com/wildminder/awesome-minimax-H3].
  - IQ1 pruned 3.8–4.2 GB (MarxistLeninist) [reported: awesome list].
- **GGUF loader:** **leejet/ComfyUI-GGUF** (166★, pushed 2026-09-25): "feat: add minimax support" (2026-08-30) and
  "load and map Qwen3-VL mmproj weights" (2026-09-25). leejet says use this fork, not city96's, for H3.
  [verified: commits https://github.com/leejet/ComfyUI-GGUF ; https://huggingface.co/leejet/MiniMax-H3-GGUF]
- **Other formats.**
  - NF4 (DiffSynth-Studio/MiniMax-H3-NF4, "≥8 GB VRAM") needs bitsandbytes [reported: awesome list;
    https://github.com/wxhior/minimax-h3-nf4-fl2va].
  - W4A8 ConvRot (Winnougan/koongrizzly) and NVFP4 (coolthor, rockerBOO) target CUDA kernels [reported: HF listings].
  - fp8 VAE 2.6 GB (dummy9996); TensorRT VAE (lihaoyun6) [reported: awesome list].
- **Token-refiner offload.** isichan-ai "norefiner" checkpoint (−1.44 GiB) and
  supermind-poster/ComfyUI-MiniMaxH3TokenRefinerOffload (0★) keep the 1.4 GiB refiner off the GPU.
  [reported: https://github.com/supermind-poster/ComfyUI-MiniMaxH3TokenRefinerOffload]

### 4.2 Techniques and where they live

- **Block streaming and offload.**
  - ComfyUI `--lowvram` plus dynamic VRAM (default since 0.33): the core 12 GB recipe
    [verified: https://github.com/SilenWang/comfy-h3-container Dockerfile/compose].
  - Zironic/H3-Optimizations "AIMDO residency limiter" (0 blocks resident = maximum offload)
    [verified: https://github.com/Zironic/H3-Optimizations].
  - h3.c `--ssd-streaming` keeps 2 DiT blocks resident and reads the next from SSD
    [verified: https://github.com/antirez/h3.c].
  - FreeVideo "weight streaming, async prefetch, chunked compute" [reported: https://github.com/FlashML-org/FreeVideo].
- **Activation chunking.**
  - KJNodes `MiniMaxChunkFeedForward` / `MiniMaxLowVRAMAttention` (head groups). Pure PyTorch, no CUDA calls, so
    they should be device-agnostic; they live in KJNodes, not core.
    [verified: https://github.com/kijai/ComfyUI-KJNodes/blob/main/nodes/minimax_nodes.py]
  - T8 equivalents (`head_chunks=4`, `chunks=2, seq_threshold=4096`)
    [verified: https://github.com/T8mars/comfyui-minimax-h3-audio-T8/blob/main/docs/H3_MEMORY_NODES_EXP.md].
  - H3-Optimizations "H3 Memory Optimization" (MLP chunking, QKV streaming, earlier tensor release; detects an MPS
    backend) [verified: source `h3_optimizations/environment.py`].
- **Text encoder handling.**
  - Encode in a separate phase and evict: MAINodes `H3 Evict Text Encoder`
    [verified: https://github.com/matlowai/ComfyUI-MAINodes/blob/main/HARDWARE.md].
  - Cache identical prompt and ref encodes: linjian-ufo `MiniMax H3 Text Encoder Cache` (13★)
    [verified README: https://github.com/linjian-ufo/comfyui-speed-minimaxH3].
  - sd.cpp `--backend te=cpu` [verified: unsloth card].
  - Viggle needs no text encoder.
- **VAE.**
  - Two-pass sample, then decode separately: enrand22/ComfyUI-H3-LatentAV (1★) says 5 s took ~13–15 min instead of
    ~60 min on 8 GB [reported: https://github.com/enrand22/ComfyUI-H3-LatentAV].
  - TAE encoder (Kijai/MiniMax-H3-TAE, core PR #15695) for cheap encodes [reported: MAINodes HARDWARE.md].
- **Temporal or spatial tiling of sampling.** ehsrzv/comfyui-h3_temporal_sampler (1★, 2 days old) uses overlapping
  time segments [verified README: https://github.com/ehsrzv/comfyui-h3_temporal_sampler]. AIMixer has
  `spatial_tiled_sampling.py` [verified file list].
- **Caching and step skipping.**
  - Core EasyCache: useful only with 4-step Turbo; 3× slower at 20 steps under offload
    [reported: https://github.com/shiqikuangsan31/MiniMax-H3-12GB-ComfyUI-Guide].
  - linjian residual cache + auto SageAttention [verified README].
  - HELPMEEADICE/TE-Speed-MiniMaxH3-OSS (329★, single push 2026-08-03): "doesn't trigger at low step counts; OOM in
    combination" on 12 GB [reported: shiqikuangsan31].
  - Spectrum is lossy and hurts audio [reported: Niko README].
  - h3.c `--reuse N` extrapolates skipped denoiser evaluations [verified: h3.c README].
- **Step distillation.**
  - lightx2v Turbo 4/8-step (in Comfy-Org repack).
  - larryvrh Turbo v4 step600: 0.78 GB, 590★ node repo; "plastic skin / over-sharp grain" failure modes
    [reported: https://huggingface.co/ddalcu/MiniMax-H3-FL2VA-MLX-Serve-8bit quoting larryvrh].
  - FastH3 DMD2 4-step (FastVideo).
  - alibaba-pai Acc LoRAs.
  - OpenVDN VDN-H3 8-step hybrid attention: FL2VA family; 577★ code repo, 2026-10-02
    [verified: https://huggingface.co/OpenVDN/vdn-minimax-h3].
  - Viggle DMD LoRA (3 passes).
  - Turbo costs audio quality, which we don't need [reported: Niko README].
- **Sparse attention** (speed, not memory): Zironic H3 Sparse Attention (default 15% budget), Veda, SLA (PlagueKind).
  These are CUDA/Triton kernels [verified: H3-Optimizations README; awesome list].

### 4.3 Measured memory floors

| Setup | Resolution × frames | Memory | Time | Source |
|---|---|---|---|---|
| RTX 3060 12 GB, 32 GB RAM min (64 rec.), `--lowvram`, fl2va pruned int8_convrot + nvfp4 TE + VAE fp16, Turbo v4-600 4-step + EasyCache | 512×288 × 107 f | **VRAM peak 11.5 GB** | 136 s | [reported: https://github.com/SilenWang/comfy-h3-container] (4★; settings verified in Dockerfile and compose: `--listen 0.0.0.0 --lowvram`, torch 2.13 cu126, xformers removed) |
| 12 GB VRAM, `--lowvram --disable-mmap`, comfy-kitchen 0.2.28 | 1280×736 × 5 s | fits | 420 s (Turbo 4 + EasyCache); 1006 s at 20 steps | [reported: https://github.com/shiqikuangsan31/MiniMax-H3-12GB-ComfyUI-Guide] (5★, one commit) |
| 8 GB laptop GPU, 16 GB RAM, `--disable-pinned-memory`, int8 DiT + nvfp4 TE + int8 VAE | 768×1024 × 10 s | fits | 14.3 min at 8 steps | [reported: https://github.com/FlowForgeLabAi/MiniMax-H3-8GB-Workflows] (13★). README wrongly calls the KJNodes chunk nodes "built-in". |
| 8 GB VRAM + 16 GB RAM, VDN-H3 FP8 | n/a | "as little as" | n/a | [reported: https://github.com/FlashML-org/FreeVideo] (721★; Windows .exe launcher + Quark offline packs; CUDA-only) |
| 16 GB VRAM, 32 GB RAM, W4A8 + NVFP4 TE (VRAM-fenced test on RTX PRO 6000) | 1376×768 × 702 dilated frames (~217k tokens) | **15.5 GiB VRAM, 27.4 GB RSS** | 316 s/step | [reported: https://github.com/matlowai/ComfyUI-MAINodes/blob/main/HARDWARE.md] |
| **M5 base MacBook Air 32 GB**, h3.c bf16 | 512² × 22 f, 20 steps | DiT peak 17.05 GiB (no streaming) / **1.97 GiB with `--ssd-streaming`**; VAE peak 9.45 GiB | 101 s / 157 s | [reported: https://github.com/antirez/h3.c/issues/30] |
| **M1 Max 32 GB**, h3.c + `--ssd-streaming`, 6-step Turbo-folded weights | 864×480 × 124 f / 1344×768 × 124 f | 1344×768: **peak 12.71 GB, 0 swap** | ≈23 min / ≈92 min (~12 s per frame) | [reported: https://github.com/cuijfboy/minimax_h3_on_m1_max] (0★, 2026-10-04) |
| M3 Ultra, minimax-h3-mlx bf16 | 1344×768 × 5 s / 15 s | peak activations 9.3 / 24.4 GB (plus weights) | 8.8 min per step (!) | [reported: https://github.com/mrbizarro/minimax-h3-mlx] |

**Mapping to our 32 GB unified Mac [inference].** There is no separate VRAM, so weights, activations, the text
encoder and decoded frames share one 32 GB pool with macOS (expect about 6–8 GB used by the OS).

- **Proven pattern (h3.c).** Run three phases: text encoder (Qwen) → DiT with SSD streaming (~2 GiB) → VAE
  (~9.5 GiB). That fits easily and has been run on 32 GB machines.
  - h3.c offers T2V/FL2V/**Ref2VA with `--ref-silent-video`**, but no fractional V2V, no ControlNet and no masks.
  - The Metal Qwen encoder caps reference video at about 90 frames once references are added (issue #47) — see §5.
- **ComfyUI-MPS pattern (unproven).** Load the GGUF Q4_K pruned ref2va DiT (~10.6 GiB), optionally Fun ControlNet
  bf16 (+4.2/8.4 GB), plus activations: ~25k rows at 864×480×209 f, or ~63k rows at 1344×768. Tiled VAE decode
  (5.2 GB weights) follows. That is about 20–28 GB while sampling, if the Qwen TE (Q4_K_M 17 GiB or Q2_K_M 12.2 GiB)
  runs in its own phase and is evicted with cached conditioning.
  - 480p (864×480) looks feasible.
  - 768p×209 f is borderline and depends on MPS SDPA not materialising S×S (see the h3.c #67 numbers).
  - Shorter windows plus Motion Context, or temporal tiling, are the fallback.
- **Viggle-Animate GGUF Q4_K_M (11.6 GB) with no TE** is the lightest structure-preserving option on paper.

---

## 5. Mac / Apple Silicon (Q4)

### 5.1 Grep of pack source

Non-test `.py` files fetched raw; counts are matching lines.

| Pack | cuda | mps | triton | flash_attn | sage | bnb | hard `.cuda()` / `device("cuda")` | binaries | verdict |
|---|---|---|---|---|---|---|---|---|---|
| NikoDemon80 Motion Context | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | device-agnostic (relies on core) |
| seitanism MultiRef | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | agnostic; **example graphs** use comfy-kitchen attention, SolAttn_triton (2MP example) and the CUDA latent upscaler |
| tritant Extender | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | agnostic; NVENC probe falls back to libx264; latent upscaler `cuda else cpu` |
| AIMixer Director | 15 | 0 | 2 (comments) | 0 | 0 | 0 | 2 | 0 | agnostic except the NVIDIA RTX-VSR refine path (`frames.cuda()`) |
| Context-Noise / H3-Refine / ShotQueue / Ltamann / ClipStream / ALLinONE / larryvrh Turbo / MacroSony | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | agnostic |
| drozbay MaskVidExperiments | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | agnostic |
| KJNodes `minimax_nodes.py` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | agnostic |
| LBH latent upscaler | 14 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | device menu offers cuda/rocm/cpu only; **CPU on Mac** |
| shisa84 Resize | 9 | 0 | 0 | 0 | 0 | 0 | 1 (default `cuda`, falls back to CPU) | 0 | OK |
| matlowai MAINodes | 54 | 0 | 0 | 0 | 21 (sageattn3, optional) | 0 | 1 (tool script) | 0 | mostly agnostic; streamed-blocks path breaks on new ComfyUI (issues #4/#5/#7) |
| linjian speed | 7 | 0 | 0 | 0 | 21 (auto, falls back) | 0 | 0 | 0 | falls back to default attention |
| Zironic H3-Optimizations | 703 | 5 | 520 | 2 | 92 | 0 | 13 | **4** (.dll/.so INT8 attention, HIP) | Memory-Optimization node has an MPS branch (`BACKEND_MPS`); sparse and INT8 kernels are CUDA/ROCm only |
| T8mars mega-pack (partial fetch) | 476 | 6 | 70 | 19 | 82 | 0 | 24 | 0 (TRT scripts) | heavy CUDA/TensorRT/DLSS/NVENC usage |
| BiggerFishy studio | (release ZIP, not in repo) | | | | | | | | README: "PyTorch/CUDA environment is required" |
| FreeVideo | (not grepped) | | | | | | | | FP8 compute paths per NVIDIA arch; Windows .exe |

Sources: the fetched trees of each repo listed above (raw.githubusercontent.com), 2026-10-05.

**No ComfyUI H3 pack mentions MPS or macOS in its README or issues.** GitHub issue search for minimax/h3 with
mps/mac/macos in Comfy-Org/ComfyUI, leejet/ComfyUI-GGUF and leejet/stable-diffusion.cpp returned nothing. Reddit
could not be queried (JSON endpoint blocked; web search returned no reddit.com hits). **ComfyUI-on-MPS H3 is
untested territory.**

### 5.2 Real Mac blockers

1. **Quant formats** [inference from verified READMEs]
   - `int8_convrot` and the INT8 VAE need comfy-kitchen kernels, with cu130 recommended.
   - fp8_scaled needs float8 dtypes that MPS lacks.
   - nvfp4_awq, W4A8 and NVFP4 have no Metal kernels.
   - NF4 needs bitsandbytes.
   - What remains on a Mac: **GGUF** (leejet/ComfyUI-GGUF dequantises in PyTorch) or bf16 pruned at 40 GB (too big).
   - For GGUF on macOS, city96's README pins a specific torch due to an "M1 buffer is not large enough" error
     [verified: https://github.com/leejet/ComfyUI-GGUF README].
2. **Attention backends.** Example workflows hard-select `ModelAttentionBackend: comfy kitchen attention`, SolAttn
   (Triton) or SageAttention; replace them with PyTorch SDPA. H3 computes in bf16; "`--fast`/`--fp16-unet` gives
   black frames". [reported: FlowForge README]
3. **CUDA-only post nodes.** LBH latent upscaler (CPU on Mac), RTX VSR, DLSS, TensorRT VAE and NVENC. Use
   Real-ESRGAN, SeedVR2 or pixel upscalers instead [inference].
4. **h3.c (Metal engine) limits.** antirez/h3.c: 2,817★, **last commit 2026-08-11**, 64 open issues.
   - #47: the Metal Qwen encoder fails when reference video plus refs exceed ~7,700 tokens (≥120 frames). Workaround:
     cap at **90 frames** with a ref video and avoid video+multi-image refs (they caused watchdog panics).
     [reported: https://github.com/antirez/h3.c/issues/47]
   - #67: on an M3 Max (no Metal 4 TensorOps), materialised attention crashes above S≈9–12k and silently corrupts
     latents at S≈6.5–9k. M5 dispatches large sequences differently.
     [reported: https://github.com/antirez/h3.c/issues/67]
   - Our M6 base has Metal 4, so it should take the M5 path [inference].
   - #36: Ref2VA requires a specific checkpoint folder layout [reported].
5. **Wrappers.** Wild H3C (skaiy/wild-h3c-comfyui, 6★, 2026-09-24) wraps h3.c as ComfyUI nodes (T2V and Ref2VA with
   ≤9 images + 1 audio; no video ref listed). Tested only on a 128 GB MacBook Pro.
   [reported: https://huggingface.co/MiniMaxAI/MiniMax-H3/discussions/109]
6. **Other Mac engines** (covered in depth by the Mac-runtimes note): mrbizarro/minimax-h3-mlx (27★), ddalcu/mlx-serve
   8-bit pack (1,749★ app), TensorFold H3 family (drowzeys; M5 Ultra), RobZombAI/H3MLX (24★, see flags),
   sd.cpp (Metal backend; H3 incl. Ref2VA video refs, GGUF) [verified READMEs].
   - None of them implement fractional V2V, ControlNet or Viggle [inference from READMEs].

---

## 6. Wan 2.2 / LTX-2 comparison (Q5)

[mostly inference from prior knowledge; star and date data verified]

The Wan ecosystem is older and has the parts H3's still lacks:
- kijai/ComfyUI-WanVideoWrapper (6,721★, pushed 2026-05-24) has configurable **block swap** (LoRAs swap with their
  blocks) and **context windows** for long V2V [verified README mentions].
- city96/leejet GGUF quants run on 12 GB.
- **VACE** gives depth/pose/mask control and **Wan-Animate** gives character replacement (Viggle benchmarks itself
  against Wan2.2-Animate-14B: 6.1× faster per clip) [reported: Viggle card].
- **Stable-Video-Infinity** LoRAs (vita-epfl, 2,580★, pushed 2026-09-17) address error accumulation in infinite-length
  extension.
- FramePack (lllyasviel, 17k★, last push 2025-10-16) is a Hunyuan-based next-frame packer for 6 GB GPUs; it is image
  to video and does not fit V2V.

LTX-2 (Lightricks/ComfyUI-LTXVideo, 4,169★, 2026-10-01) has its own looping/extend sampler, IC-LoRAs for depth/pose
(Cseti's CrossView-Warp started there) and smaller weights, so its memory floor is lower. On Mac, Wan and LTX run in
ComfyUI-MPS more often than H3 does, because their GGUF paths are older [inference].

The trade-off: Wan/LTX have more mature continuity and control tooling and smaller models; H3 has stronger
identity-from-references and a native Ref2VA edit mode, but its Mac path is thin.

---

## 7. Quality flags (hype, unproven, risky)

- **RobZombAI/H3MLX** (24★): marketing-heavy README ("Master Optics 4K", celebrity-likeness demo prompts, symplectic
  solver claims) with little reproducible evidence. Treat as hype.
- **romancestarrysky/ComfyUI-MiniMaxH3** (2★, single day): claims core ComfyUI "only loads full-precision BF16
  (~240 GB)", which is false given the Comfy-Org int8/fp8 repack. NF4/bitsandbytes too. Avoid.
- **z532610647/ComfyUI-H3ShotQueue** (2★): no GPU generation was run, per its own README.
- **FreeVideo**: credible team and paper (VDN, arXiv 2609.20744), but the primary install is a Windows `.exe`
  (downloads binaries and models) and it is CUDA-oriented. Not for Mac.
- **BiggerFishy studio**: ZIP release with launcher scripts that monkey-patch ComfyUI's safetensors reader at
  startup; no license; CUDA required.
- **Zironic/H3-Optimizations** ships prebuilt `.dll`/`.so` kernels (INT8 attention, HIP). Fine on CUDA, irrelevant on
  Mac.
- **The Viggle-Animate official ComfyUI node repo is 404.** Only an unofficial 0★ mirror remains; check its code
  before use. (I read the README; source has no network or CUDA calls.)
- **tritant Extender** auto-downloads a 690 MB upscaler from HF on first refine use (SHA-256 checked). Benign but
  automatic.
- **AIMixer Director** pushes a commercial ecosystem (comfyit.cn packs) and reuses ByteDance Bernini prompt
  templates; its 162 open issues show heavy use and churn.
- **seitanism** example workflows ship a 13.9 MB WAV and PNGs (repo 20 MB); harmless.
- **SilenWang container** (4★): Docker+NVIDIA only. The "12 GB" claim is from one run (512×288).
- **h3.c**: high adoption (2.8k★) but stale since 2026-08-11 with 64 open issues; community forks (h3.c-studio,
  H3MLX) carry fixes.
- Many H3 repos are days old with 0–5★ (ehsrzv temporal sampler, enrand22, supermind, dntpi Refine, Context-Noise).
  Use them for ideas, not as foundations.

**Best-evidenced building blocks** (adoption plus maintenance plus shown outputs):
- NikoDemon80 Motion Context (1.1k★; measured seams; tests)
- seitanism MultiRef (252★; Update 9; issues)
- tritant Extender (293★; active)
- AIMixer Director (2.2k★)
- ethanfel Context-Loop (497★)
- KJNodes memory nodes
- Comfy-Org repack + core Fun ControlNet
- unsloth/leejet GGUF
- Viggle-Animate (20k downloads, public demo)
- antirez h3.c (proven on 32 GB Macs)

---

## 8. Gaps / not verified

- Reddit r/StableDiffusion and r/comfyui threads were not reachable (blocked JSON; no search hits).
- I did not open Civitai pages or the InstaSD guide (403); their claims above are tagged reported.
- No source-level check of ComfyUI core's `comfy/ldm/minimax/*` for MPS-unsafe ops. This is the next thing to read
  before a Mac attempt [inference].
- Whole-frame CG→photoreal propagation (Viggle) and EEVEE-source fractional V2V are both untested by anyone public.

## 9. URL index

- Motion Context: https://github.com/NikoDemon80/ComfyUI-H3-Motion-Context
- MultiRef / V2V: https://github.com/seitanism/ComfyUI-H3-Motion-Context-MultiRef
- Extender: https://github.com/tritant/ComfyUI_MiniMax_H3_Extender
- Director: https://github.com/AIMixer/ComfyUI_MiniMaxH3_Director
- Context-Loop: https://github.com/ethanfel/ComfyUI-MiniMaxH3-Context-Loop
- Context-Noise: https://github.com/beijinren/ComfyUI-H3-Context-Noise
- H3-Refine: https://github.com/dntpi/ComfyUI-H3-Refine
- MotionContextResize: https://github.com/shisa84/ComfyUI-H3MotionContextResize
- Auto-Chain: https://github.com/Ltamann/ComfyUI-H3-Motion-Context-Auto-Chain-addon
- ClipStream: https://github.com/AraneaQwQ/ComfyUI-H3-ClipStream
- ShotQueue: https://github.com/z532610647/ComfyUI-H3ShotQueue
- ALLinONE: https://github.com/LeonQ8/ComfyUI-ALLinONE-MinimaxH3
- H3 Studio (char replacement): https://github.com/BiggerFishy/comfyui-minimax-h3-studio
- Chained character swap: https://github.com/MacroSony/minimax-h3-chained-character-swap
- MaskVidExperiments: https://github.com/drozbay/MaskVidExperiments
- MAINodes: https://github.com/matlowai/ComfyUI-MAINodes
- H3-Continuous: https://github.com/loopforge0/ComfyUI-H3-Continuous
- RefMod: https://github.com/Luisacaotica/ComfyUI-MiniMaxH3Mod
- FunControl node: https://github.com/wyzborrero/ComfyUI-H3-FunControl
- Fun ControlNet 2.0: https://huggingface.co/alibaba-pai/MiniMax-H3-Fun-Controlnet-Union-2.0
- Core template: https://github.com/Comfy-Org/workflow_templates/blob/main/templates/video_minimax_h3_fun_controlnet_union.json
- Comfy-Org repack: https://huggingface.co/Comfy-Org/MiniMax-H3
- Viggle-Animate: https://huggingface.co/Viggle/Viggle-Animate ; https://huggingface.co/drbaph/Viggle-Animate-ComfyUI ;
  https://huggingface.co/Abiray/Viggle-Animate-pruned-GGUF ; https://github.com/goofyrodent/comfyui-viggle-animate-h3
- Character-Swap LoRA: https://huggingface.co/akatz-ai/MiniMax-H3-Character-Swap-LoRA
- CrossView-Warp: https://huggingface.co/Cseti/MiniMax-H3_Ref2VA-LoRA-CrossView-Warp_v1
- GGUF: https://huggingface.co/unsloth/MiniMax-H3-GGUF ; https://huggingface.co/leejet/MiniMax-H3-GGUF ;
  https://huggingface.co/Abiray/MiniMax-H3-Pruned-GGUF ; https://github.com/leejet/ComfyUI-GGUF
- sd.cpp H3 doc: https://github.com/leejet/stable-diffusion.cpp/blob/master/docs/minimax_h3.md
- 12 GB container: https://github.com/SilenWang/comfy-h3-container
- 12 GB guide: https://github.com/shiqikuangsan31/MiniMax-H3-12GB-ComfyUI-Guide
- 8 GB workflows: https://github.com/FlowForgeLabAi/MiniMax-H3-8GB-Workflows
- FreeVideo / VDN: https://github.com/FlashML-org/FreeVideo ; https://huggingface.co/OpenVDN/vdn-minimax-h3
- H3-Optimizations: https://github.com/Zironic/H3-Optimizations
- KJNodes MiniMax nodes: https://github.com/kijai/ComfyUI-KJNodes/blob/main/nodes/minimax_nodes.py
- T8 pack: https://github.com/T8mars/comfyui-minimax-h3-audio-T8
- speed cache: https://github.com/linjian-ufo/comfyui-speed-minimaxH3
- temporal sampler: https://github.com/ehsrzv/comfyui-h3_temporal_sampler
- LatentAV: https://github.com/enrand22/ComfyUI-H3-LatentAV
- Token refiner offload: https://github.com/supermind-poster/ComfyUI-MiniMaxH3TokenRefinerOffload
- Turbo: https://github.com/Larryvrh/ComfyUI-MiniMax-H3-Turbo ; https://huggingface.co/larryvrh/MiniMax-H3-Turbo-Lora
- Latent upscaler: https://github.com/LBH-123-AI/Comfyui_Minimax_h3_latent_Upscaler
- BSAI: https://github.com/xm6018924/BSAI-H3-MotionFix ; https://github.com/xm6018924/BSAI-H3-upscale-4K
- Mac: https://github.com/antirez/h3.c (issues 30, 47, 67) ; https://github.com/cuijfboy/minimax_h3_on_m1_max ;
  https://huggingface.co/MiniMaxAI/MiniMax-H3/discussions/109 ; https://github.com/mrbizarro/minimax-h3-mlx ;
  https://huggingface.co/ddalcu/MiniMax-H3-FL2VA-MLX-Serve-8bit ; https://github.com/drowzeys/keys-Mac-TensorFold-MiniMax-H3-MLX
- Greybox previz showcase: https://github.com/zakkaart88-debug/auvra-showcase
- Awesome list: https://github.com/wildminder/awesome-minimax-H3
- Wan/LTX: https://github.com/kijai/ComfyUI-WanVideoWrapper ; https://github.com/vita-epfl/Stable-Video-Infinity ;
  https://github.com/lllyasviel/FramePack ; https://github.com/Lightricks/ComfyUI-LTXVideo
