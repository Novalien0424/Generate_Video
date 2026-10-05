# Open-weight video-to-video restyle (render to photoreal) for "Y sin embargo", local route

Captured 2026-10-05 (all HF/GitHub/Civitai numbers read that day through their public APIs).
Scope: open-weight models and community workflows other than MiniMax H3 (another agent covers H3) and
other than Mac runtimes in depth (a third agent covers those; runtime facts below are only what decides the ranking).
Target box: Apple M6 base (12-core GPU), 32 GB unified memory, macOS 27, 182 GB free disk.
Job: 62 shots, 1920x1080, 24 fps, 1.46-8.66 s (35-208 frames), 214.75 s = 5,154 frames. Blender can render exact
depth, normals, ID masks, rig pose, flow and edges, and every shot keeps 12-frame handles (CLAUDE.md build rules).

Tags: [verified: URL] = read in the primary source today; [reported: URL] = a third party says so;
[inference] = my reasoning, not checked. License is noted in one line per model; per the user it is a
non-commercial proof of concept, so licenses are not blockers.

---

## 0. Ranked shortlist for a 32 GB Mac

| Rank | Route | Why | Main risk |
|---|---|---|---|
| 1 | **LTX-2.3 22B + fal "3DREAL" IC-LoRA (Strong v2), run with `ltx-2-mlx ic-lora` (native MLX)** | Purpose-built for Blender/CG render to photoreal; the render itself is the control; keeps camera, layout and timing; first-frame image anchors the look. Most visible render-to-real release of 2026 (fal post 1.2k likes / ~210k views, 258 HF likes, Civitai workflow, YouTube tutorials). The only candidate with a maintained native Mac runtime that already does IC-LoRA on 32 GB. | 3DREAL on MLX is untested by anyone I could find; it carries no `reference_downscale_factor` (full-res reference, so about 2x the tokens of Union-Control). Faces and identity come only from the first frame. |
| 2 | **LTX-2.3 + official Union-Control IC-LoRA (depth + canny + pose), fed with Blender's own depth and outline passes, plus a restyled first frame** | Official Lightricks control LoRA; users confirm pre-rendered Z-depth works; Mickmumpitz built a full CG-to-film pipeline on it (June 2026, 60k views). Same Mac runtime as #1, with a published 32 GB timing (1280x704, 97 frames, about 15 min on M2 Pro q8). Exact passes remove depth-estimation error. | Prompt and first frame carry all of the look; more drift in occluded/new areas than 3DREAL; tail-of-clip artefact if the guide latents are not cropped. |
| 3 | **LTX-2.5 22B + official Layout-To-Render IC-LoRA (Lightricks, 22 Sep 2026; "beta" launch 1 Oct)** | Newest and official: playblast + reference first frame (+ optional keyframes), 1920x1088 two-stage. The natural successor to #1 and #2. | Days old: about 995 downloads, two open "how do keyframes / reference work" threads, model card says "not designed for character animation precision". `ltx-2-mlx` does not run 2.5 IC-LoRAs yet; ComfyUI on MPS has open LTX-2.x black-frame (NaN) bugs. A/B it once the runtime is there. |
| 4 | **Wan 2.1 VACE 14B (or Wan2.2 VACE-Fun A14B) with Blender depth/outline/pose + reference images; community "AI Renderer 2.0" merge with SkyReels-V3 R2V** | The most battle-tested open structure-control stack (VACE 14B GGUF: 565k all-time downloads; dozens of Civitai workflows; Mickmumpitz "AI Render Engine" 175k views). Multi-reference identity is better than LTX's first-frame-only. | On Apple MPS, Wan has open silent-corruption bugs (M4 Pro and macOS 27 reports), 16 fps / 81-frame training (32 of our 62 shots exceed 81 frames, so they need chunking), roughly 11.6 GB Q4 DiT + 11 GB UMT5, slow (about 39 s/step for the 5B at 832x480x121 on an M4 Max). No MLX port of VACE. Better on a borrowed CUDA box. |
| 5 | **Ditto `ditto_sim2real` LoRA on Wan 2.1 VACE-14B** (prompt "Turn it into the real domain") | The only open checkpoint trained specifically for sim-to-real video editing; 832x480x73 needs about 11 GB on CUDA. | Thin community evidence (76 HF likes, 630 stars), 480p, CC BY-NC-SA, same Wan-on-MPS risk as #4. Worth one test shot only. |

Not recommended for this job (details in section 2): Cosmos-Transfer2.5 / Cosmos3 transfer (CUDA, 36-65 GB, robotics/driving domain),
SCAIL-2 and Wan-Animate-2 (good identity replacement but 70-76 GB on MLX / multi-A800 defaults), ID-V2V (keeps the source
subject's pixels, so the CG characters would stay CG), JoyAI-Video-Edit (CUDA real-time stack), Bernini (instruction
editor, no pass-level control; MLX port exists, untested for render-to-real), Lucy-Edit, OmniWeaving, HunyuanVideo 1.5,
SkyReels V3, Kandinsky 5, Mochi, Step-Video, CogVideoX (no structure control or outdated), Wan 2.5-3.0 (API only).

Community trend to know about: the most-followed creator in this niche (Mickmumpitz) went Wan VACE + SkyReels merge (Feb 2026)
-> LTX-2.3 depth/outline IC-LoRA (Jun 2026) -> MiniMax H3 with playblast + reference images and no ControlNets (Aug 2026)
[verified: YouTube metadata/transcripts, section 4]. So H3 (other agent) is the current community favourite; within non-H3 open
models, the LTX IC-LoRA family is where the 2026 activity is.

---

## 1. Key facts per candidate

### 1.1 LTX family (Lightricks) — the strongest non-H3 option

**Base models**

| | LTX-2.3 | LTX-2.5 |
|---|---|---|
| Released | 2026-03-04 (HF repo created) [verified: https://huggingface.co/api/models/Lightricks/LTX-2.3] | 2026-07-23 [verified: https://huggingface.co/api/models/Lightricks/LTX-2.5] |
| Params | 22B audio+video DiT; text encoder Gemma 3 12B [verified: https://huggingface.co/Lightricks/LTX-2.3] | 22B; Gemma 4 12B text encoder; new DiffVAE decoder; multishot; duration head [verified: https://huggingface.co/Lightricks/LTX-2.5] |
| License | LTX-2 Community License: free under US$10M revenue; derivatives and outputs allowed; keep AI-disclosure/provenance features [verified: https://github.com/Lightricks/LTX-2/blob/main/LICENSE-2_x] | same (LTX-2.x Community License) |
| Frame rule | width/height divisible by 32, **frames = 8k+1**; otherwise pad and crop [verified: LTX-2.3 card] | `num_frames % 8 == 1` [verified: LTX-2.5 card via WebFetch] |
| Length | fal exposes 9-481 frames; about 6 s at 720p per request there [verified: ../MODELS_2026-10-04.md, fal schema] | 121 frames documented in card examples |
| Native res | multiscale two-stage (half res, 2x latent upsampler, refine); 720p-1080p | 1920x1088 in examples, 4K mode 3840x2176 |
| Weights on disk | dev/distilled bf16 46 GB each; fp8 29 GB; nvfp4; distilled LoRA 7.6 GB [verified: HF tree] | bf16 transformer 42 GB, comfy int8 21.5 GB, nvfp4 18.7 GB; Gemma 4 TE 26 GB (int8 15 GB) [verified: HF tree] |
| GGUF | QuantStack/LTX-2.3-GGUF: Q4_K_M 17.8 GB, Q8_0 25.5 GB (395k all-time dl) [verified] | vantagewithai/LTX-2.5-GGUF: Q4_K_M 15.7 GB, Q8_0 23.6 GB [verified] |
| MLX | dgrauet/ltx-2.3-mlx (bf16 transformer 38 GB), -q8 (20.6 GB), -q4 (11.3 GB) [verified] | mlx-community/ltx-2.5-mlx (bf16), 4-bit packs (36 GB incl. TE) [verified] |
| Adoption | 12.5M all-time downloads, 1.9k likes | 3.1M all-time downloads, 6.3k likes |

**Mac runtime that matters: `dgrauet/ltx-2-mlx`** (MIT, 125 stars, release 0.16.0 on 2026-10-04, very active)
[verified: https://github.com/dgrauet/ltx-2-mlx]
- `ic-lora` subcommand: "control-conditioned video from a control clip (canny, depth, pose, motion tracks) plus an official
  Lightricks IC-LoRA"; flags `--lora PATH STRENGTH`, `--video-conditioning PATH STRENGTH`, `--image` (first frame), `--frames`,
  `--single-stage` (tracks control most tightly), `--refine-steps` (control-aware refine). **2.3 packs only** today
  [verified: https://github.com/dgrauet/ltx-2-mlx/blob/main/docs/PIPELINES.md].
- Measured: "M2 Pro 32 GB, q8, `--low-ram`: 1280 x 704, 97 frames ≈ 15 min" for ic-lora; `--low-ram` streams blocks so
  "bf16 fits 32 GB Macs" [verified: same docs and README].
- 2.5 packs: "`ic-lora`, `lipdub`: not yet supported (no official 2.5 task IC-LoRAs published yet)" (README text predates
  Layout-To-Render; no issue/PR for it as of 2026-10-04) [verified: README + commit list].
- Also does LoRA training (T2V and V2V strategies) natively, which matters for character likeness LoRAs [verified: README].
- PyTorch/ComfyUI alternative on MPS has open bugs: random all-NaN attention giving black LTX-2.x videos with bf16
  (19/26 runs on an M5 Max; workaround `--use-split-cross-attention`) [verified: https://github.com/Comfy-Org/ComfyUI/issues/15804,
  https://github.com/Comfy-Org/ComfyUI/issues/15818].
- Draw Things supports LTX-2.3 (Mar 2026) but its release notes never mention IC-LoRA or video input [verified: https://drawthings.ai/downloads/].

**IC-LoRAs relevant to render-to-real**

| IC-LoRA | Date | What it takes | Evidence / notes |
|---|---|---|---|
| **fal/LTX-2.3-3DREAL-LoRA** (Light rank 16, Strong rank 32, **Strong v2** rank 32; trigger `3DREAL`) | Light/Strong 2026-06-26; Strong v2 2026-07-13 | The raw CG render as the guide (no depth/canny needed) + optional photoreal first frame; prompt must start with `3DREAL` and describe the action | License field "other", no text given; derivative of LTX-2.3 so the LTX-2 Community License applies [verified: https://huggingface.co/fal/LTX-2.3-3DREAL-LoRA]. Workflow note: "Frame count must be 8k+1 (17, 33, 41, 81, 97…), 24 fps"; two-stage base -> 2x spatial upsampler -> refine; dev checkpoint + distilled LoRA 384 at 0.5 [verified: repo `workflows/3DREAL-strong-v2-comfyui-workflow.json`]. Safetensors header has **no `reference_downscale_factor`** (Union-Control has `2`), so the guide runs at full output resolution [verified: header read by HTTP range, no weights downloaded]. Strong v2 claims multi-scene coherence and better talking faces [verified: card]. fal's own film used 720p, 8k+1 clips, detail refine 0.9, 3-4 seeds per keyframe, Nano Banana Pro keyframes, 132 renders for 33 shots [verified: https://blog.fal.ai/from-clay-3d-render-to-a-real-action-short-a-3d-to-ai-pipeline-with-total-control/]. Adoption: 258 HF likes (HF does not count downloads for this repo), fal launch post 1,192 likes / ~210k views, Lovis Odin v2 post 446 likes [verified: X search 2026-10-05]; Civitai workflow 249 downloads / 16 thumbs-up [verified: https://civitai.com/models/2803304]; tutorial 6.9k views [verified: https://youtu.be/hSGRHqjmKbc]. User issues: one user got 6 s / 9 s output from a 73-frame guide (73 is not 8k+1) [verified: https://huggingface.co/fal/LTX-2.3-3DREAL-LoRA/discussions/1]; "Does it work with LTX-2.5?" unanswered [verified: discussions/6]. No independent face-quality comparison found. |
| **Lightricks/LTX-2.3-22b-IC-LoRA-Union-Control** (ref0.5, rank 64) | 2026-03-05 | Canny + depth + pose in one LoRA; reference at half resolution; works with an initial image | Lightricks says to load with `LTXICLoRALoaderModelOnly` + `LTXAddVideoICLoRAGuide` [verified: https://huggingface.co/Lightricks/LTX-2.3-22b-IC-LoRA-Union-Control]. Pre-rendered depth works: a Redshift Z-pass user got correct structure but a blended tail until he cropped the guide latents (`LTXVCropGuides`) [verified: discussions/4]; Lightricks staff: depth video must be divisible by 64 when bypassing DepthCrafter [verified: discussions/1]. Used for a whole CG short (depth + outline passes, FLUX.2 Klein 9B reference frame with up to 4 refs) by Mickmumpitz [verified: https://youtu.be/7J7hi-Hxpac, 60k views]. Also the example LoRA in `ltx-2-mlx ic-lora`. 110 likes. |
| LTX-2.3 Motion-Track-Control, Detailer (LTX-2), Relight, Clean-Plate etc. | 2026 | Single-purpose | Detailer is the usual last pass for sharpness (Civitai "LTX2 IC LORA DETAILER" 3.3k downloads) [verified: Civitai API]. |
| **Lightricks/LTX-2.5-22b-IC-LoRA-Layout-To-Render** (rank 128, 1.31 GB, gated auto-approve) | 2026-09-22; "beta" launch 2026-10-01 | Grey clay viewport or blocky playblast + reference image (first frame) + optional keyframes | "Frame count is snapped to 8×k+1"; W/H divisible by 64, 1920x1088 recommended; stage 1 960x544 8 steps, stage 2 1920x1088 3 steps; CFG 1; prefer 24 fps; "Do not use grey clay frames as the reference image"; avoid the words clay/3D/Unreal in prompts; limitation "Not designed for character animation precision" [verified: https://huggingface.co/Lightricks/LTX-2.5-22b-IC-LoRA-Layout-To-Render via WebFetch]. Adoption so far: 995 downloads, 32 likes [verified: HF API]; X coverage is announcements only (SD_Tutorial 152 likes / 8.3k views) [verified: X search]; 23k-view install tutorial [verified: https://youtu.be/dqeK4GD2Bd8]. Users report the reference appearing only near the end of a 120-frame clip and no documented way to add keyframes [verified: discussions/5 and /6]. |

Other 2.5 IC-LoRAs published in Sep 2026 that could serve as finishing passes: Refine-Details, Restore, SDR-To-HDR,
Pixel-Spatial-Upscaler (x2/x4), Relight (2.3), Day-To-Night [verified: HF author listing].

### 1.2 Wan family (Alibaba / alibaba-pai)

What is actually open today: Wan 2.1 and Wan 2.2 only. Wan 2.5, 2.6, 2.7 and 3.0 are API-only; no weights on the Wan-AI HF org,
Wan-Video GitHub or ModelScope (Wan 3.0 API beta since 2026-08-06) [verified: HF author listing shows nothing newer than
Wan2.2-Animate-2 / Wan-Dancer; reported: https://www.atlascloud.ai/blog/tips/is-wan-3.0-open-source,
https://localaimaster.com/blog/wan-2-7-open-source]. Some blogs claim Apache-2.0 Wan 2.7 weights; nothing on HF backs that.

| Model | Date | Params | Control inputs | Frames / fps | Res | Quantized | Adoption | Mac |
|---|---|---|---|---|---|---|---|---|
| Wan2.1-VACE-14B / 1.3B (Apache-2.0) | 2025-05-13 | 14B / 1.3B | depth, pose, canny, gray, flow, masks (inpaint/outpaint), reference images, first/last frame | 81 frames, 16 fps; **4n+1** | 14B: 480p+720p; 1.3B: 480p | GGUF 14B Q4_K_M 11.6 GB, Q8 18.7 GB; 1.3B Q4 1.5 GB | 14B 242k all-time dl, GGUF 565k; VACE repo 3.96k stars | Draw Things: VACE only as subject reference [verified]; ComfyUI MPS: see risks |
| Wan2.2-VACE-Fun-A14B (alibaba-pai, Apache-2.0) | 2025-09-10 | 2x14B MoE (high/low noise) | canny, depth, pose, MLSD, trajectory, subject reference | 81 frames 16 fps (A14B Fun models trained so) | 512-1024 multi-res | GGUF Q4_K_M 11.6 GB per expert | 37k + GGUF 213k all-time | as above |
| Wan2.2-Fun-A14B-Control / 5B-Control (Apache-2.0) | 2025-08 | 14B MoE / 5B | canny, depth, pose, MLSD, trajectory + reference image | A14B 81f@16 fps; **5B 121f@24 fps** | 512-1024 | 5B GGUF Q4 3.4 GB | modest (32k / 14k) | 5B is the size that fits easily, but see MPS bug #16644 |
| Wan2.1-FLF2V-14B-720P (Apache-2.0) | 2025-04-17 | 14B | first + last frame (Chinese prompts recommended) | 81f | 720p | GGUF | 11k/month | keyframe chaining tool, no structure control |
| Wan2.2-Animate-14B (Apache-2.0) | 2025-09-19 | 14B | driving video + character image; **replacement mode** relights the new character into the source video | clips at 1280x720 area | 720p | GGUF (QuantStack 147k/month) | 503k all-time, 1.3k likes; many Civitai workflows | heavy on Mac [inference] |
| Wan2.2-Animate-2-14B (Apache-2.0) | weights 2026-08-07 | 14B (base + 10-step distill) | driving video consumed end-to-end (no pose extractor), reference image, text viewpoint control | 24 fps output in examples | defaults tuned for 8x A800 at 720p, 480p tested on 2x A800 | none found | 294 likes, 334 stars, Civitai simple workflow 498 dl | unknown |

Notes:
- Frame exactness: VACE outputs exactly as many frames as the control video (4n+1). For 24 fps Blender passes the model just
  sees more frames per second than it was trained on; timing stays locked to the passes [inference]. Shots over 81 frames
  (32 of our 62 shots; 6 exceed 121 frames; per `../sources/shot_frames.csv`) need chunking with overlap. Mickmumpitz's AI Renderer 2.0 runs 81-frame
  iterations reusing the last 11 frames as start frames for the next [verified: transcript of https://youtu.be/0WkixvqnPXw].
- Mickmumpitz on VACE alone: "Vase's reference feature is just not as good… when the camera moves to a new area… not able to
  generate new detail… that matches the style"; the merge with SkyReels-V3 R2V "completely fixes that"; outline pass gives
  freedom, depth pass follows geometry more precisely [verified: same transcript]. RunComfy's write-up of the same workflow:
  "Wan 2.1 VACE 14B (SkyReels V3 R2V merge)", depth / canny / pose, up to 3 extra reference images, 4n+1 rule
  [verified: https://www.runcomfy.com/comfyui-workflows/blender-to-comfyui-ai-renderer-2-0-workflow-cinematic-video-output].
- Independent comparison: Wan 2.1 + depth/canny ControlNet beat Kling, Seedance, Weavy and Higgsfield on an abstract
  3D object turntable (cloud models flickered and lost volume) [reported: https://youtu.be/hPclUYdm_uo, 7k views].
- Identity variants built on VACE: Phantom-Wan (Apache-2.0, 1.5k stars), MAGREF (multi-subject reference, 299 stars),
  community VACE+Phantom merges (e.g. orabazes/wan-14B_vace_phantom_v2_GGUF) [verified: HF/GitHub API]. Civitai
  "VaceSwap" face swapping 3k downloads [verified: Civitai API].
- MLX: Wan2.2 T2V/I2V/TI2V ports exist (SceneWorks, Anes1032, mlx-video), **no VACE / Fun Control port found** [verified: HF search].

### 1.3 NVIDIA Cosmos

| Model | Date | Size | Controls | Frames | Memory | License | Mac |
|---|---|---|---|---|---|---|---|
| Cosmos-Transfer2.5-2B | 2025-10-06 (repo frozen, "no longer under active development") | 2B multi-ControlNet; checkpoints 4.7-5.5 GB per control | edge, blur, depth, segmentation (up to 4 combined), auto-extract edge/blur | 93-frame chunks, 720p 16 fps in benchmarks; autoregressive sliding window for longer | **65.4 GB VRAM single GPU** | NVIDIA Open Model License (commercial OK) | CUDA only; only a bnb-int4 community quant |
| Cosmos3-Nano (16B) transfer mode | Cosmos 3 May/Jun 2026 | 16B omnimodal; Super 64B, Edge 4B | edge, blur, depth, seg, world-scenario map ("Transfer V2V… video-only") | e.g. 121 frames 720p | ~50 GB peak at 720p, ~36 GB with fp8 | OpenMDW-1.1 (permissive) | MLX port does T2V/I2V only, no transfer; tested 720p in ~10 min on an M4 Max 128 GB |

Sources: [verified: https://github.com/nvidia-cosmos/cosmos-transfer2.5 README and docs/inference.md;
https://github.com/nvidia/cosmos README; https://github.com/vllm-project/vllm-omni/blob/main/recipes/cosmos3/Cosmos3-Nano.md;
https://huggingface.co/BasinShapers/Cosmos3-Nano-MLX]. The MLX port's card warns Cosmos 3 "does not generalize well" off its
physical-AI distribution (robots, driving, factories). Verdict: built for sim-to-real but for robotics/AV scenes, no
reference-image identity, and too big for 32 GB. Not a fit for faces in a music video.

### 1.4 Other 2026 open video editors and character models

| Model | Date / license | What it does | Why it is or isn't useful here | Adoption | Mac |
|---|---|---|---|---|---|
| **Bernini-R / Bernini v2** (ByteDance) | R: 2026-06-01; full v2 with Qwen2.5-VL planner 2026-08-13; Apache-2.0 | Wan2.2-A14B renderer: t2v, v2v (source video injected), rv2v (reference + video), r2v; default 480p/16 fps, rv2v example 720p/24 fps/121 frames | Instruction-based restyle with reference images; no explicit depth/pose input. Untested for render-to-real. | Comfy-Org repack 264k all-time dl; GitHub 1.3k stars | MLX ports: Bernini-R int4 8.4 GB per expert + 11 GB UMT5; Bernini-v2 int4 [verified: https://huggingface.co/mlx-community/Bernini-R-int4] |
| **SCAIL-2** (Zhipu/zai-org) | 2026-06-09, MIT | End-to-end character animation and cross-identity **replacement** from reference image + driving video; zero-shot SAM3D-Body mesh renders as control (a rig render would work the same way [inference]) | Strong identity tool, 512p/704p | Comfy-Org repack 950k all-time dl; many Civitai workflows | MLX ports exist but measured **~70-76 GB** footprint at 832x480 / 81 frames; SceneWorks gates it to 96 GB Macs [verified: https://huggingface.co/SceneWorks/scail2-mlx] |
| **ID-V2V** (Eyeline Labs, SIGGRAPH Asia 2026) | 2026-07-15, Apache-2.0 | Wan2.1-I2V-14B + VACE; restyles scene and lighting from a stylized keyframe while keeping the **source subject's identity, expression and motion** (SAM3 foreground-on-gray; variant adds normals + depth) | Opposite of what we need for characters: it would preserve the CG faces. Could restyle backgrounds around a composited plate [inference]. | 17 likes, 280 stars | 77.8 GB fp32 checkpoints; Kijai int8 20 GB; Mac unknown |
| **JoyAI-Video-Edit** (JD) | 2026-08-04, Apache-2.0 | 16B autoregressive streaming editor, reference-guided edits, style transfer; real-time 840x480 on an RTX 5090 | Instruction editing, not pass-controlled | 10.6k dl, 1.9k stars | CUDA deployment only; unknown |
| HY-OmniWeaving (Tencent, on HunyuanVideo 1.5 8.3B) | 2026-03-31, Tencent Hunyuan Community (excludes EU/UK/KR; Taiwan OK) | i2v, keyframes, instruction v2v editing, text-image-video-to-video | No structure passes; low adoption (4.2k dl) | | GGUF/FP8 community quants; Mac unknown |
| Ditto / Editto (HKUST et al.) | 2025-10-20 (models updated 2026-06), CC BY-NC-SA 4.0 | Wan2.1 VACE-14B LoRAs: global, global_style, local, **sim2real** | See rank 5 | 76 likes, 630 stars | via ComfyUI only |
| Lucy-Edit-1.1-Dev (Decart) | 2025-11, non-commercial license | Wan2.2-5B instruction editor, 832x480x81 | Not built for photoreal re-rendering | 27 likes | GGUF 5B |
| SkyReels-V3 (R2V 14B, V2V 14B, A2V 19B) | 2026-01-29, Skywork license | R2V = 1-4 reference images to video (identity); V2V = **video extension**, not restyle | R2V matters only as the merge partner in the VACE renderer | low on HF | none |
| HunyuanVideo 1.5 | 2025-11, Tencent Hunyuan Community | 8.3B t2v/i2v, 480p/720p, 121 frames, 14 GB min with offload | No structure control | | |
| Kandinsky 5 (MIT), Mochi 1 (Apache), Step-Video (MIT), CogVideoX(-Fun) | 2024-2025 | t2v/i2v; CogVideoX-Fun has old control models | Outdated or no control | | |
| MiniMax-H3-Fun-Controlnet-Union 2.0 (alibaba-pai), Viggle-Animate, Viggle Meridian | Aug-Sep 2026, MiniMax H3 Community License | H3 add-ons: union ControlNet, character replacement from one repainted frame, re-camera | Covered by the H3 agent; listed so the cross-reference is not lost | H3-Fun-CN 2.0: 15k dl/month | |

---

## 2. Community workflows that work (2026)

1. **Keyframe first, then propagate with an IC-LoRA (LTX).** Restyle frame 1 of each shot with an image model that takes
   the Blender frame as geometry truth plus identity references, then run 3DREAL or Union-Control (or Layout-To-Render)
   with that image as the first frame. fal: Nano Banana Pro edit with "Image 1 is the ONLY source of truth for geometry…
   Repaint surfaces only", 20-40 candidates per shot scored by edge PSNR, 50 % overlay checks
   [verified: fal blog]. Mickmumpitz: FLUX.2 Klein 9B with depth + up to 4 references [verified: transcript of
   https://youtu.be/7J7hi-Hxpac]. Cross-shot identity comes from reusing the same reference images and a verbatim style
   block in every prompt [verified: fal blog]. Local image side on this Mac: mflux (already installed) for FLUX-family
   models [inference: check FLUX.2 Klein support in mflux].
2. **VACE / Fun Control with exact passes + reference images (Wan).** Outline pass for freedom, depth for precision,
   blend both; 81-frame chunks with 11-frame overlap for long shots; SkyReels-R2V merge for reference adherence
   [verified: Mickmumpitz Feb 2026 transcript; RunComfy page].
3. **First-last-frame chaining (FLF2V / LTX keyframes).** Restyle first and last frames, interpolate with structure
   control. Useful for long shots; LTX `keyframe` mode exists in ltx-2-mlx [verified: README]. Layout-To-Render
   supports optional keyframes but users cannot yet find how to wire them [verified: discussions/6].
4. **Likeness LoRA + structure IC-LoRA.** Train a character LoRA per actor (LTX trainer: "likeness… can take less than
   an hour" on CUDA [verified: LTX-2.3 card]; ltx-2-mlx has native LoRA training [verified: README]) and stack it with
   the control IC-LoRA. Whether 3DREAL and a likeness LoRA stack cleanly is untested [inference].
5. **EbSynth-style propagation** (paint keyframes, propagate by flow) is still used for stylised looks, but it cannot
   create new photoreal detail under camera moves; no 2026 open model replaces it for this purpose [inference].

---

## 3. Frame-exact timing (requirement 1)

- LTX (all routes 1-3): frames must be 8k+1. For a shot of N frames, render the control clip with M = the smallest 8k+1 ≥ N,
  taking the extra (at most 7) frames from the existing 12-frame handles, generate M frames, then trim back to the exact
  N cut frames. Our extremes: 35 -> 41, 208 -> 209 [inference from the rule]. Do not feed off-grid counts (the 73-frame
  report above produced the wrong length) [verified: 3DREAL discussions/1]. Crop guide latents (`LTXVCropGuides`)
  in ComfyUI or the reference frames bleed into the tail [verified: Union-Control discussions/4].
- Wan (routes 4-5): 4n+1; 81-frame windows for the 14B models (121 for the 5B), so chunk with overlap and cross-fade
  inside the overlap; conform by trimming handles the same way [inference].
- Throughput guess for the whole film with route 2 at 1280x704 on this Mac: 5,154 frames / 97 x ~15 min (M2 Pro 32 GB
  figure) ≈ 13 h per pass; route 1 costs more because its reference is full resolution [inference: M6-base speed vs
  M2 Pro is unknown; benchmark one shot first].

## 4. Biggest risks

1. **PyTorch MPS correctness, not speed.** Open ComfyUI issues: Wan 2.1/2.2 "silent progressive output corruption",
   silicon-generation dependent (M3 Pro clean, M4 Pro corrupt) [verified: https://github.com/Comfy-Org/ComfyUI/issues/15793];
   Wan 2.2 5B on macOS 27.0 / torch 2.13 produces garbage after frame 0 with no error [verified:
   https://github.com/Comfy-Org/ComfyUI/issues/16644]; LTX-2.x bf16 random NaN black videos [verified: #15804]. M6 is
   untested in all of them. This is why the MLX route (ltx-2-mlx) ranks first; verify every output, not just the first frame.
2. **Faces and identity.** No open route here has proven photoreal identity for two specific people across 62 shots.
   LTX routes carry identity only from the first frame (plus an optional likeness LoRA); Layout-To-Render says it is not
   built for character animation precision. Expect drift on head turns and occlusions; plan per-shot keyframes and seeds.
3. **3DREAL on MLX is unproven** (full-res reference doubles tokens; memory on 32 GB unmeasured). Fallback is the same
   pipeline with Union-Control.
4. **Layout-To-Render is days old** and not yet in the MLX runtime; wait for support or test via ComfyUI with the
   split-attention workaround.
5. Wan routes need chunking at 16 fps-trained models and have no MLX VACE port; realistic only on a CUDA machine.
6. HF shows 0 downloads for several LoRA repos (3DREAL, Union-Control, Ditto, Animate-2) because HF does not count them;
   use likes, Civitai and video stats as adoption evidence instead.

---

## 5. Unverified / not found

- Any side-by-side of 3DREAL vs Union-Control vs Layout-To-Render on human faces (none found on HF, X, YouTube, Civitai).
- Reddit evidence: reddit.com blocked this session (403 from API, Jina reader and headless browser); X was searched instead.
- M6 base timings for any video model.
- Whether ltx-2-mlx loads 3DREAL (no `reference_downscale_factor` metadata) without changes.
- Wan2.2-Animate-2 ComfyUI/GGUF memory on 32 GB.

## 6. Sources (all read 2026-10-05)

Primary model cards and repos
- https://huggingface.co/fal/LTX-2.3-3DREAL-LoRA (+ /discussions/1, /4, /6; workflows/3DREAL-strong-v2-comfyui-workflow.json)
- https://blog.fal.ai/from-clay-3d-render-to-a-real-action-short-a-3d-to-ai-pipeline-with-total-control/
- https://huggingface.co/Lightricks/LTX-2.3 ; https://huggingface.co/Lightricks/LTX-2.5 ; https://huggingface.co/Lightricks/LTX-2.3-fp8
- https://huggingface.co/Lightricks/LTX-2.3-22b-IC-LoRA-Union-Control (+ /discussions/1, /4)
- https://huggingface.co/Lightricks/LTX-2.5-22b-IC-LoRA-Layout-To-Render (+ /discussions/5, /6)
- https://github.com/Lightricks/LTX-2/blob/main/LICENSE-2_x
- https://github.com/dgrauet/ltx-2-mlx (README, docs/PIPELINES.md, commits) ; https://huggingface.co/dgrauet/ltx-2.3-mlx-q8 ; https://huggingface.co/mlx-community/ltx-2.5-mlx ; https://huggingface.co/notapalindrome/ltx25-mlx ; https://huggingface.co/ddalcu/LTX-2.5-MLX-Serve-4bit
- https://huggingface.co/QuantStack/LTX-2.3-GGUF ; https://huggingface.co/vantagewithai/LTX-2.5-GGUF
- https://huggingface.co/Wan-AI/Wan2.1-VACE-14B ; https://huggingface.co/alibaba-pai/Wan2.2-VACE-Fun-A14B ; https://huggingface.co/alibaba-pai/Wan2.2-Fun-A14B-Control ; https://huggingface.co/alibaba-pai/Wan2.2-Fun-5B-Control ; https://huggingface.co/QuantStack/Wan2.1_14B_VACE-GGUF ; https://huggingface.co/QuantStack/Wan2.2-VACE-Fun-A14B-GGUF
- https://huggingface.co/Wan-AI/Wan2.2-Animate-14B ; https://huggingface.co/Wan-AI/Wan2.2-Animate-2-14B ; https://huggingface.co/Wan-AI/Wan2.1-FLF2V-14B-720P
- https://github.com/nvidia-cosmos/cosmos-transfer2.5 ; https://huggingface.co/nvidia/Cosmos-Transfer2.5-2B ; https://github.com/nvidia/cosmos ; https://huggingface.co/nvidia/Cosmos3-Nano ; https://github.com/vllm-project/vllm-omni/blob/main/recipes/cosmos3/Cosmos3-Nano.md ; https://huggingface.co/BasinShapers/Cosmos3-Nano-MLX
- https://huggingface.co/ByteDance/Bernini-R ; https://huggingface.co/ByteDance/Bernini-Diffusers-v2 ; https://huggingface.co/Comfy-Org/Bernini-R ; https://huggingface.co/mlx-community/Bernini-R-int4
- https://huggingface.co/zai-org/SCAIL-2 ; https://huggingface.co/Comfy-Org/SCAIL-2 ; https://huggingface.co/SceneWorks/scail2-mlx
- https://huggingface.co/Eyeline-Labs/ID-V2V ; https://huggingface.co/jdopensource/JoyAI-Video-Edit ; https://huggingface.co/tencent/HY-OmniWeaving ; https://huggingface.co/tencent/HunyuanVideo-1.5 (+ LICENSE)
- https://huggingface.co/QingyanBai/Ditto_models ; https://github.com/EzioBy/Ditto ; https://huggingface.co/decart-ai/Lucy-Edit-1.1-Dev ; https://huggingface.co/Skywork/SkyReels-V3-V2V-14B
- https://huggingface.co/alibaba-pai/MiniMax-H3-Fun-Controlnet-Union-2.0 ; https://huggingface.co/Viggle/Viggle-Animate ; https://huggingface.co/Viggle/Meridian

Runtime bugs
- https://github.com/Comfy-Org/ComfyUI/issues/15793 ; https://github.com/Comfy-Org/ComfyUI/issues/16644 ; https://github.com/Comfy-Org/ComfyUI/issues/15804 ; https://github.com/Comfy-Org/ComfyUI/issues/15818 ; https://drawthings.ai/downloads/ ; https://wiki.drawthings.ai/wiki/Wan_2.2

Community evidence
- X: https://x.com/fal/status/2070523006770630813 ; https://x.com/OdinLovis/status/2076641056347869680 ; https://x.com/SD_Tutorial/status/2106243093443838058
- YouTube: https://youtu.be/0WkixvqnPXw (Mickmumpitz, Wan VACE+SkyReels renderer, 2026-02-25, 176k views) ; https://youtu.be/7J7hi-Hxpac (LTX-2.3 CG pipeline, 2026-06-19, 60k) ; https://youtu.be/Q2oVBVQNQ_U (MiniMax H3 renderer, 2026-08-12, 55k) ; https://youtu.be/_n0ir5V5tX4 (local VFX pipeline, 195k) ; https://youtu.be/hSGRHqjmKbc (3DREAL tutorial, 6.9k) ; https://youtu.be/dqeK4GD2Bd8 (Layout to Render, 2026-10-02, 23k) ; https://youtu.be/hPclUYdm_uo (Wan vs cloud render battle, 7k)
- Civitai API: https://civitai.com/models/2803304 (3DREAL workflow) ; VACE / Fun Control / IC-LoRA / Wan Animate / SCAIL workflow counts via https://civitai.com/api/v1/models?query=…
- https://www.runcomfy.com/comfyui-workflows/blender-to-comfyui-ai-renderer-2-0-workflow-cinematic-video-output
- Wan open-weight status: https://www.atlascloud.ai/blog/tips/is-wan-3.0-open-source ; https://localaimaster.com/blog/wan-2-7-open-source
