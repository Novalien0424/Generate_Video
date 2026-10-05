# MiniMax H3 open weights (H3-Base FL2VA / Ref2VA): can they restyle our film locally?

Captured 2026-10-05, 02:15 to 02:45 UTC. Read only: nothing downloaded except text/config files (READMEs, JSON configs, LICENSE, source files under 1 MB) into the session scratchpad.
Tags: **[verified: URL]** = I read it in the primary source. **[reported: URL]** = a third party says so; I did not reproduce it. **[inference]** = my own reasoning or arithmetic.
Scope note: a separate agent covers the community ComfyUI node packs (Motion-Context, MultiRef v2v, character swap, memory nodes, GGUF). Those are listed in section 9 but not analyzed here.

---

## 0. Verdict for this project (short)

- **What the official H3-Base can do:** with ComfyUI's native H3 nodes plus the native "Fun ControlNet Union" patch, it can follow a Blender depth, pose, canny or gray-level video frame by frame. It can also use reference images for character identity in the same run. This is the closest the open weights get to the hosted "3d-to-video". The hosted fal "H3 Max 3d-to-video" route itself cannot be reproduced: H3 Max is fal's closed post-train, and the shot-planning pipeline around it is hosted only.
- **Frame-exact output is possible, but not natively for our shot lengths.** Output lengths snap to a 17k+5 frame grid (5, 22, 39, 56, 73, 90, 107, 124, 141 ...), and the trained range is about 124 to 362 frames (5.2 to 15.1 s). 56 of our 62 shots are shorter than 124 frames. They need longer control renders (camera and action extended in Blender), with the shot's frames then cut out. Because control frame i drives output frame i, that cut is exact.
- **On a base M6 with 32 GB (no reported runs on this chip) it is not an overnight job at native 768p.** By my arithmetic the film costs about 200 PFLOP per denoising step at 1344x768. Measured Macs reach about 4 TFLOPS effective (ComfyUI on MPS) to about 15 TFLOPS (MLX on an M5 Pro). That works out to several days at 768p. At 832x480 with a 4-step turbo LoRA it is roughly 1 to 3 nights, at reduced quality. The ControlNet route exists only in ComfyUI, and ComfyUI on MPS has known breakages: the INT8 ConvRot op fails on MPS, a silent VAE corruption bug on Mac is still unmerged, and fp8 is not usable. In practice it needs community quant nodes to fit in 32 GB.
- **Licence:** Taiwan is inside the licensed territory. Use is free, commercial use included, below USD 20M yearly revenue. Two catches: published AI output must be disclosed as machine-generated, and the licence also bars *displaying outputs* in the US, EU, UK and South Korea. That does not matter for a non-commercial proof of concept viewed in Taiwan.

---

## 1. Official repos, files, sizes, precisions

### 1.1 `MiniMaxAI/MiniMax-H3` (the only official weight repo)
Source: HF API `https://huggingface.co/api/models/MiniMaxAI/MiniMax-H3?blobs=true` (sha 42ed227e, created 2026-07-28, last modified 2026-08-13, 3,562,175 downloads, not gated, usedStorage 354.0 GB) **[verified]**. Commit history: init 2026-08-03; LICENSE has not changed since init **[verified: https://huggingface.co/api/models/MiniMaxAI/MiniMax-H3/commits/main]**.

The repo holds the same model twice: the original layout (`FL2VA/`, `Ref2VA/`) and a diffusers layout (root). Sizes below are summed from the API **[verified]**:

| Component | Original layout (per checkpoint) | Diffusers layout | Precision |
|---|---|---|---|
| Omni-Transformer (DiT) | `FL2VA/transformer` 13 shards = **66.28 GB** (61.73 GiB); same for `Ref2VA/transformer` | `transformer/` (FL2VA) and `transformer_ref/` (Ref2VA), 14 shards each = 66.28 GB | BF16 (README table says "Precision: BF16") |
| Text encoder (Qwen3-VL-32B, full weights; H3 reads the hidden state after layer 50) | `*/text_encoder` 14 shards = **66.71 GB** (62.13 GiB) | `text_encoder/` 66.71 GB | BF16 |
| Video VAE (f16t4d24, causal CNN encoder + 36-layer ViT decoder) | `*/video_vae/source/model.safetensors` **10.42 GB** | `vae/` 10.42 GB | FP32 |
| Audio VAE (DAC encoder + BigVGAN, 32 kHz stereo, 40 latents/s) | `*/audio_vae/model.safetensors` **0.61 GB** | `audio_vae/` 0.61 GB | FP32 |
| Tokenizer/processor, 2 schedulers (video shift 12, audio shift 3) | small | small | |

- Only BF16 (DiT, encoder) and FP32 (VAEs) are released officially. **No official fp8, INT8, INT4 or GGUF** **[verified: file list + README]**.
- Download for one task family (FL2VA only): about 66.3 + 66.7 + 10.4 + 0.6 = **~144 GB** **[verified sum]**.
- Architecture: 33B dense single-stream DiT, 50 layers, hidden 5376, 56 heads, FFN 14336 (gated). **About 13B of the 33B parameters are AdaLN branches that "can be precomputed and cached, these parameters do not need to be loaded for inference-only deployment"** **[verified: README https://huggingface.co/MiniMaxAI/MiniMax-H3]**. In the weight index there are 50 `blocks.N.adaln_proj` tensors of 2688x96768 each **[verified: FL2VA/transformer/model.safetensors.index.json]**. So the active DiT is about 20B parameters.
- Both checkpoints are **"CFG-distilled"**: one forward pass per step, no negative prompt, no guidance scale **[verified: README; diffusers doc]**.
- **Not released:** H3-Context-IR (the hosted prompt and context rewriter, "critical to the quality of the final output"), H3-Regenerate-2K, and the sparse-attention kernels. Open inference is **768p, full dense attention only** **[verified: README; https://www.minimax.io/news/minimax-h3-open-source dated 2026-08-03]**. The MiniMax team said in a Reddit AMA that Regenerate-2K is planned for open release **[reported: https://x.com/MiniMax_AI/status/2086253065657790895]**.
- The official GitHub `MiniMax-AI/MiniMax-H3` (9,546 stars, 709 forks, last push 2026-08-15) holds configs, docs and prompt skills only. **It has no inference code**: inference is delegated to SGLang, vLLM, diffusers and ComfyUI **[verified: gh API tree]**. Its `requirements.txt` came from a community PR (#10), not from MiniMax **[verified]**.

### 1.2 `Comfy-Org/MiniMax-H3`: ComfyUI's official repack
Source: HF API (2026-07-30 to 2026-09-29, 23.26M downloads, 2,135 likes) **[verified: https://huggingface.co/Comfy-Org/MiniMax-H3]**

| File | Size |
|---|---|
| `minimax_h3_{fl2va,ref2va}_bf16` | 66.28 GB each |
| `..._int8_convrot` | 34.04 GB |
| `..._pruned_bf16` ("pruned" = AdaLN branch replaced by a small curve table, no LoRA-adaln merge) | 40.23 GB |
| `..._pruned_fp8_scaled` | 20.96 GB |
| `..._pruned_int8_convrot` (what the templates load) | **20.97 GB** |
| `..._pruned_w6a8` | 15.98 GB |
| `qwen3vl_32b_minimax_h3_bf16` / `_int8_convrot` / `_nvfp4_awq` | 51.51 / 27.14 / **15.69 GB** |
| `minimax_h3_video_vae_fp16` / `_int8_convrot` | 5.21 / 2.81 GB |
| `minimax_h3_audio_vae_fp32` | 0.61 GB |
| Turbo LoRAs `fl2v_turbo_4step_v1.0_768p`, `fl2v_turbo_8step_v1.0`, `ref2v_turbo_4step_v0.1` (from lightx2v) | 1.96 GB each |
| Fun ControlNet Union patches: v2.0 pruned bf16 / int8; v1 pruned bf16 / int8 | 8.38 / 4.53; 4.22 / 2.30 GB |

The README says "For diffusion models prefer `int8_convrot` if you are able to use pytorch with cu130", which is a CUDA-centric recommendation **[verified]**.
So the "20.97 GB pruned INT8 to 66.28 GB bf16" numbers from the search results are the **Comfy-Org repack** (pruned int8) and the **official BF16** respectively **[verified]**.

### 1.3 Memory needed, per official docs
- diffusers doc: "The transformer alone is 61.7 GB in bfloat16 and the Qwen3-VL conditioner is another 62.1 GB." On 24 to 32 GB cards it recommends int8 (torchao) plus block-level group offload, and says to "expect the weights to live in host RAM: around 75 GB of it at int8". 960x544 runs "about 2.3x faster per step" than 1344x768. `enable_auto_cpu_offload(device="mps")` is listed as an option **[verified: https://github.com/huggingface/diffusers/blob/main/docs/source/en/api/pipelines/minimax_h3.md]**. On unified memory, "offload to host RAM" frees nothing, so on a 32 GB Mac this recipe does not fit **[inference]**.
- SGLang cookbook: DiT 61.7 GB; consumer cards stream weights per layer from host RAM or NVMe. **RTX 5090 (32 GB VRAM, 64 GB host), 480P, 124 frames, 20 steps: 5.14 to 5.17 s/step, about 112 s per request.** Apple is not listed **[reported via fetch: https://docs.sglang.io/cookbook/diffusion/MiniMax/MiniMax-H3]**.
- vLLM recipes: single GPU at 24 to 32 GB needs CPU offload; DGX Spark 128 GB needs FP8. **4xB300: 86.96 s end to end for FL2VA at 1248x768, 8.7 s of video**; 4xMI300X: 267 s. No Apple support **[reported via fetch: https://recipes.vllm.ai/MiniMaxAI/MiniMax-H3]**.
- Fun ControlNet v1 card: "the transformer (about 62 GB) plus the Qwen3-VL text encoder (about 62 GB) do not fit one 80 GB GPU fully loaded; use model_group_offload" **[verified: https://huggingface.co/alibaba-pai/MiniMax-H3-Fun-Controlnet-Union]**.
- ComfyUI docs give no VRAM numbers **[verified: https://docs.comfy.org/tutorials/video/minimax/minimax-h3]**.

---

## 2. What each checkpoint can do (official limits)

| | FL2VA | Ref2VA |
|---|---|---|
| Inputs | Text; 0, 1 or 2 images (first and/or last frame). ComfyUI's native `MiniMaxH3AddGuide` (PR #15439, 2026-08-13) anchors an image, **a short clip** or audio **at any frame index** | ≤9 images, ≤3 videos (each 2 to 15 s, total ≤15 s), ≤3 audio clips (not as the only input), ≤12 files |
| Output | 24 fps, about 768p short edge (canvas cap 768x1344, multiples of 32), 4 to 15 s, 32 kHz stereo audio | same |
Sources: README; minimax.io news; ComfyUI `comfy_extras/nodes_minimax_h3.py` **[verified]**.

### 2.1 Is there a video-to-video / structure-preserving mode?
- **Ref2VA "video editing" (in context, not pixel-aligned).** The official prompt guide defines the task type `video editing`: "An existing source video is directly modified". It also defines `<Video N>` as a source for "Editing an original video ... Referencing the original video's camera movement, cuts, rhythm, or temporal structure". The official Ref2VA demo is an edit in which "the original camera framing ... [is] maintained" **[verified: docs/VIDEO_PROMPT_WRITING_GUIDE_ref_en.md; scripts/readme/reproducible-768p-ref2va-request.sh]**. ComfyUI: "To restyle an existing clip ... supply it as a reference video in the Reference to Video workflow" **[verified: https://docs.comfy.org/tutorials/video/minimax/minimax-h3-native]**.
  - **But the reference video is not spatially or temporally bound to the output.** In ComfyUI's packing code, the reference rows are placed on the RoPE time axis *before* the target ("refs pack between text and the targets, so the target timeline starts after their spans") **[verified: comfy/ldm/minimax/model.py PackedLayout]**. diffusers: "references do not bind the generated geometry: they are encoded at their own resolution" **[verified: diffusers doc]**. Any structure match is learned behaviour, not a constraint.
  - Community evidence: a dance test (RTX 4070, 704x1280, 124 frames, turbo 4-step) found ControlNet and Ref2VA "equally well" at mimicking the motion, with Ref2VA closer in overall appearance **[reported: https://note.com/sepiablue/n/n890e5b6cfdfd, 2026-08-31]**. Official issue #69: "动作迁移效果不好 ... 动作好像也不是很一致" ("motion transfer works poorly, and the motion isn't very consistent"); a 7.5 s source came out 8 s, which is the 17k+5 snap at work **[reported: https://github.com/MiniMax-AI/MiniMax-H3/issues/69]**. Issue #84 reports a Ref2VA reference-fidelity regression in local ComfyUI ("geometry and proportions changing") **[reported: https://github.com/MiniMax-AI/MiniMax-H3/issues/84, open]**. A Blender-to-real guide says "Treat the playblast as strong guidance, not a motion-capture guarantee" (advice, not a test) **[reported: https://www.seedance.tv/blog/minimax-h3-blender-animation-to-realistic-video]**. The integration index under the MiniMax org: "FL2VA ... typically yields better raw output. Ref2VA ... has lower base quality" **[reported: https://github.com/MiniMax-AI/awesome-minimax-h3-integration]**.
- **Fun ControlNet Union (alibaba-pai, natively supported in ComfyUI core; frame-aligned).** v1 (2026-08-24): Canny, Depth, HED, MLSD, Pose, plus inpainting; control blocks at layers 0/10/20/30/40; 6.81 GB. **v2.0 (2026-09-22): adds Scribble, Layout and Gray (luminance)**; 10 control blocks (every 5th layer); 13.55 GB full / 8.38 GB pruned bf16; `control_apply_audio=false`; guidance-distilled (cfg 1) **[verified: https://huggingface.co/alibaba-pai/MiniMax-H3-Fun-Controlnet-Union-2.0]**. In ComfyUI core it is a model patch (`MiniMaxH3FunControlNetApply`, commits d3eaf6ad 2026-08-31, 02aa7078 "Allow using references with MiniMax-H3 Fun Union" 2026-09-01, 95539f56 "support union cn 2.0" 2026-09-22). The control video is VAE-encoded **to the exact target latent shape** and added to the target video rows; audio rows are zeroed **[verified: comfy_extras/nodes_minimax_h3.py]**. "It works with both the fl2va and ref2va transformer files"; the official template uses Ref2VA + ControlNet + turbo 4-step **[verified: https://docs.comfy.org/tutorials/video/minimax/minimax-h3-fun-controlnet]**.
  - What this means for us **[inference]**: render depth (or depth + gray) from Blender, use pose for the dancers, give the two characters' photoreal reference sheets as Ref2VA `<Picture N>` images, and add one prompt per shot. That is the open-weight analogue of 3d-to-video, and it is architecturally frame-aligned.
  - Known control behaviour: with depth alone a small figure drifted toward the camera, while pose held size, because a figure about 100 px tall is only about 3 tokens high on H3's 32x token grid **[reported via search snippet: https://github.com/wyzborrero/ComfyUI-H3-FunControl]**. A user found ControlNet reproduces glitches in the control input literally **[reported: same]**.
- **Latent noise masks (ComfyUI PR #15375)** allow inpainting and extension; "Anchoring a guide is not video-to-video" **[verified: ComfyUI native doc]**. There is no official denoise<1 (SDEdit-style) workflow **[verified: absent from docs]**.

### 2.2 Hosted "3d-to-video": reproducible locally?
**No.** fal's endpoint `minimax/h3-max/3d-to-video` runs **H3 Max**, "a post-trained version of MiniMax H3 developed by fal Research" (2026-08-26) **[reported: https://fal.ai/learn/devs/introducing-h3-max-by-fal]**. "The endpoint plans the source shots, generates opening references when needed, renders each shot, and assembles the final video" **[reported: search summary of https://fal.ai/models/minimax/h3-max/3d-to-video]**. Integration index: "Closed weights ... hosted only, post-trained by fal ... No quant, LoRA or acceleration node listed here will load against them" **[reported: awesome-minimax-h3-integration]**. No H3 Max weights or 3d-to-video adapter exist on HF (search "h3-max", "fal/" on 2026-10-05) **[verified]**. The nearest local substitute is Fun ControlNet + Ref2VA (above).

### 2.3 Frame count
- **Grid: 17k+5 frames** (5, 22, 39, 56, 73, 90, 107, **124**, 141, 158, 175, 192, 209, ... 362), **not 4n+1**. Latent frames = 2 if n ≤ 5, otherwise ((n−5)/17)·5+2 **[verified: ComfyUI `align_frame_count`, diffusers `align_num_frames`]**. ComfyUI snaps *up*; ControlNet and Ref2VA reference videos snap *down*.
- Trained range: "trained range is ~124-362, longer is untested" (ComfyUI node tooltip) **[verified]**. README says 4 to 15 s; diffusers says "5 to 15 seconds"; the ControlNet doc says "5 to 15 seconds on the 17n+5 frame grid" **[verified]**. Code minimum is 5 frames (ComfyUI) or 1 frame (diffusers, then aligned). h3.c runs 22 frames but calls those sizes "mechanical limits, not a promise" **[verified: https://github.com/antirez/h3.c README]**.
- ControlNet timing: "A control video longer than the target is trimmed to its first frames; a shorter one holds its last frame" **[verified: ComfyUI ControlNet doc]**. Control frame i maps to output frame i, so **a frame-exact conform is a plain index cut** **[inference from code: `_fit_frames` uses arange(frame_count)]**.
- **Our film**: 62 shots, 5,157 frames. 56 shots are shorter than 124 frames. Padding each shot to ≥124 frames on the 17k+5 grid means generating **7,943 frames (1.54x)** **[inference: computed from story/SHOTLIST.json]**. The project's 12-frame handles are not enough, so the padding has to come from extended Blender control renders. A riskier alternative: one 5 to 15 s control video spanning several consecutive shots, with the cuts inside it. H3 does native multi-shot, but a cut that is not on a 4-frame latent boundary may blend over 1 to 3 frames. **Untested** **[inference]**.

### 2.4 Audio
- It cannot be switched off: video and audio are denoised jointly in one sequence, with no official flag **[verified: README; ComfyUI and diffusers code always allocate the audio latent]**. Audio adds only about 2x40 rows per second (≈400 rows for 5 s) against ≈37k video rows at 768p, so **skipping it would save about 1%**. Just discard the track **[inference]**. The ControlNet does not act on audio (`control_apply_audio=false`) **[verified]**.

### 2.5 Steps and distillation
- Official base: CFG-distilled, no step-distilled variant from MiniMax **[verified]**. ComfyUI default is 20 steps (`res_multistep`, `simple`). Turbo LoRA (lightx2v, Apache-2.0): **8 steps for T2V/I2V, 4 steps for Ref2VA/ControlNet**. "At 4 steps a reference can end up barely applied ... leave ... off and run the base 20-step schedule" when a shot must follow a reference **[verified: ComfyUI overview doc]**. Fine detail (patterns) keeps improving up to about 50 steps, and turbo shows "unstable triangular grid artifacts" first **[verified: same]**.
- lightx2v/Minimax-h3-Turbo: FL2V 4-step v0.1 to v1.2, 8-step v1.0; Ref2V 4-step v0.1, 8-step v1.0 768p; 1.38 GB (diffusers) / 1.96 GB (Comfy); 1.53M downloads **[verified: https://huggingface.co/lightx2v/Minimax-h3-Turbo]**.
- Others seen (not analyzed): alibaba-pai/MiniMax-H3-Acc-LoRAs (PDD 8-step), FastVideo FastH3 (4-step, VSA sparse), larryvrh Turbo LoRA, Iwannapose PDMD 2/4-NFE, Sol-attention sparse (CUDA only).
- Render-to-real / CG-to-photoreal LoRAs for H3: none found by name. Nearest: `fal/MiniMax-H3-Realism-People-LoRA` (76k downloads, "natural-looking people", T2V/I2V/R2V), `RunningHubAI/rh-minimax-h3-digicam-realism-improve-lora`, `LiseTY/Minimax-H3-ref2v_Anime_2_Realism`, `prithivMLmods/MiniMax-H3-Facial-Realism-CloseUp`. **Not evaluated** **[verified exist via HF search]**.

---

## 3. Licence (MiniMax H3 Community License, dated 2026-08-02, unchanged since)
Source: https://huggingface.co/MiniMaxAI/MiniMax-H3/blob/main/LICENSE **[verified]**
- §I.3 and I.5: "'Applicable Territory' means worldwide, excluding the Excluded Territories." / "'Excluded Territories' means the European Union, the United Kingdom, the Republic of Korea and the United States of America." So **Taiwan is inside the Applicable Territory** **[verified]**.
- §II: "Solely within the Applicable Territory, we grant you a non-exclusive, non-transferable, royalty-free, limited license to use, reproduce, distribute, create derivative works ..."
- §IV.1: written authorization is needed "if your commercial products and services generate more than 20 million US dollars ... in yearly revenue." §IV.2: "You shall prominently display 'MiniMax H3' on the user interface of commercial product or service that uses MiniMax H3."
- §V.4: "You may not use, reproduce, modify, distribute, or display the MiniMax H3 Works **or any of their Outputs** or results outside the Applicable Territory." §V.3: no using outputs to improve other AI models.
- §VI.4: "MiniMax claims no rights over the Outputs you generate."
- Exhibit A #1: no "Use outside the Applicable Territory". #12: no disseminating content "in or to any public environment ... without clearly and prominently disclosing that such information and/or content is machine-generated". #13: no impersonation without consent.
- §III.3 *encourages* (does not require) a "Powered by MiniMax H3" notice and an AI-generation identifier. §III.4: a NOTICE file is required when redistributing the Works (not outputs).
- The License Q&A says the US/EU/UK/KR exclusion means "'not yet', not 'not ever'" **[verified: docs/QA-about-License.md]**.
- **Conflicting note**: ComfyUI's tutorial says "Commercial use of locally generated outputs requires a MiniMax commercial license ... available through Comfy" **[verified: docs.comfy.org overview]**. But Comfy's own licence page Q&A says "The H3 Community License generally permits commercial use, provided your commercial products and services generate no more than $20 million in yearly revenue" and that the paid licence (from $5,000/month) is needed for the US, EU, UK and KR **[verified: https://comfy.org/minimax/license]**. The LICENSE text supports the second reading.
- One line for the PoC: **Taiwan is licensed; non-commercial or small-commercial use is free; label the output as AI-generated; and note that a public online release viewable in the US/EU is technically "display outside the territory" under §V.4.**

---

## 4. Apple Silicon

### 4.1 Official
- **No official Apple/MPS/MLX support** from MiniMax, SGLang or vLLM **[verified: README; reported: SGLang and vLLM recipe pages]**. diffusers lists `"mps"` as an offload or VAE device in code comments, but that is not a tested recipe **[verified: diffusers doc]**.
- ComfyUI core runs H3 natively, and its Fun ControlNet is the only native control route. The official issue tracker has an **open MPS bug**: stock ComfyUI 0.33.0 + PyTorch 2.13 on an **M2 Ultra 64 GB**, `fl2va_pruned_int8_convrot` + `nvfp4_awq` text encoder, 608x352, 124 frames: "NotImplementedError: The operator 'aten::_int_mm' is not currently implemented for the MPS device" at step 0. The text encoder (14,960 MB) and DiT (19,996 MB) loaded fine **[reported: https://github.com/MiniMax-AI/MiniMax-H3/issues/56, 2026-08-15]**.
- **Silent VAE corruption on MPS**: on Apple MPS, `F.pad(mode="constant")` along the temporal axis of large 5D tensors corrupts values silently, so above about 224x480 the H3 VAE encoder yields flat or "tan" video. pytorch#194922 is closed; **the ComfyUI fix PR #15902 is still OPEN** as of 2026-10-05 **[verified: gh pr view 15902; gh issue view pytorch#194922]**. This hits every path that VAE-encodes on MPS: reference images and videos, keyframes, **and ControlNet control videos** **[inference]**.
- fp8 checkpoints: as far as I know PyTorch MPS has no float8 dtype support, so `pruned_fp8_scaled` is not a native option; a community "ComfyUI-AppleSilicon-FP8" node exists to work around it **[unverified/inference; node name reported in issue #56]**. `pruned_bf16` (40.23 GB) does not fit in 32 GB **[inference]**.

### 4.2 Reported Mac runs (all community; none on an M6 or a base chip)
| Machine | Stack | Settings | Result | Source |
|---|---|---|---|---|
| **MacBook Air, 32 GB** (chip not stated) | ComfyUI 0.34.2, PyTorch 2.12.1 + ComfyUI-AppleSilicon-FP8 + ComfyUI-GGUF; `ref2va_pruned_int8_convrot` + Qwen3VL Q4_K_M GGUF; fp16 video VAE | Ref2VA, 1 ref image, 20 steps, res_multistep; **resolution and frames not stated** | **Sampling 1:28:51, total 1:32:07, no OOM**; "INT8 Metal kernel unavailable; using comfy's int8 path" | [reported: issue #56 comment by Atsushi888, 2026-08-28](https://github.com/MiniMax-AI/MiniMax-H3/issues/56) |
| Mac mini M4 Pro, 64 GB | ComfyUI 0.30.1, PyTorch 2.14 nightly; official INT8 ConvRot + NVFP4 (conflicts with issue #56); also GGUF Q3/Q2 | 608x352, 5 s, 10 steps | **about 18 min** (≈108 s/step); "quality is very high"; GGUF faster but worse | [reported: https://note.com/joh_luck/n/n93791ea89a2e, 2026-08-05] |
| M4 Max, 64 GB ("68.7 GB") | MLX 8-bit (MrMofer) | 768x448, 5 s, 16 steps | **33.9 min (119 s/step), peak RSS 24.7 GB**, no swap | [reported: https://huggingface.co/MrMofer/MiniMax-H3-MLX-8bit] |
| same | MLX 4-bit + turbo | **1344x768, 8 steps** | **about 2 h 3 min (996 s/step), peak about 57 GB + compressed memory** | same |
| M5 Pro, 48 GB | mlx-serve 4-bit pack + turbo LoRA | **832x480, 124 frames, 4 steps** | **247 s total**; "~15 TFLOPS effective"; needs High Power Mode (otherwise ~2.5x slower) | [reported: https://huggingface.co/uetuluk2/minimax-h3-mlx-rebuild] |
| M4 Max, 128 GB | mere.run (Swift/MLX) Q4 FL2VA | 512x512, 56 frames, full schedule | 18:54, peak 27.8 GB | [reported: https://huggingface.co/Sawfwair/MiniMax-H3-FL2VA-MLX-4bit] |
| M3 Ultra | pipenetwork MLX 4-bit | 1344x768, 5 s (37,966 rows) / 15 s | **8.8 min per step / 1.04 h per step**; "Choose a quant to *fit* H3 on your machine, not to make it quick" | [reported: https://huggingface.co/pipenetwork/MiniMax-H3-MLX-4bit] |
| M5 Max, 128 GB | antirez/h3.c (C + Metal, MIT, 2,817 stars, last push 2026-08-11) | 512x512, 22 frames | 4 steps ≈3.5 s; 20-step baseline ≈16.7 s; peak tensor storage 25.9 GiB (int8) / 36.4 GiB (BF16); **`--ssd-streaming` streams the BF16 DiT from SSD (resident ≈2 GiB, 26 to 84% slower)**; Qwen encoder is streamed per layer; T2VA/FL2VA/Ref2VA incl. `--ref-video`; **no ControlNet** | [verified: https://github.com/antirez/h3.c README] |
| 32 GB Mac | mlx-serve, 2-bit text encoder + 4-bit DiT | — | "a 32 GB Mac needs `--skip-mem-preflight`" (no timing) | [reported: https://huggingface.co/antocorr/MiniMax-H3-FL2VA-MLX-Serve-2bit-text-encoder] |
| any | Vayden paged MLX (4-block window) | 640x384, 4 evaluations | "Complete-process peak was 14.951 GB" | [reported: https://huggingface.co/Vayden/MiniMax-H3-MLX-q8-extended-paged] |

- Draw Things supports H3 (FL2VA, Ref2VA, LoRAs, TeaCache) from v26.0910.1 (2026-09-11), added Sol Attention and a 4-bit SpinQuant low-RAM variant in v26.0924.0. Its model repo `drawthingsai/MiniMax-H3` has 6-bit DiTs of 27 to 30 GB and an 8-bit text encoder of 26.6 GB. A YouTube test covers an M4 Pro with 24 GB. Whether it supports Fun ControlNet for H3 is **unverified** **[reported: search results; verified file sizes via HF API]**. Open bug: Ref2VA audio refs return empty over gRPC (draw-things-community #131).
- MLX quant quality (pipenetwork, teacher-forced, 256x256): 8-bit PSNR 27.6 dB vs bf16 ("near-identical"); **4-bit 22.0 dB ("subject intact; artifacts visible")**; 3-bit "subject destroyed". At 1344x768, though, 4-bit is "photorealistic" **[reported]**. Sawfwair: "Eight-bit is the lowest published Ref2VA precision because lower precision did not meet the visual quality bar" **[reported]**.

### 4.3 Is 32 GB plausible? (inference)
- Weights that must be resident during denoising: the active DiT core (AdaLN precomputed) is about 20B parameters, so ≈11.5 GB at 4-bit (pipenetwork "resident 11.45 GB") or ≈21.5 GB at 8-bit. Add the ControlNet patch (v2.0 pruned int8 4.5 GB, bf16 8.4 GB; v1 int8 2.3 GB). The text encoder and VAEs run in separate phases if the runtime unloads between them. Activations at 768p, 124 frames (~39k rows): ≈0.4 GB per hidden state and ≈2.2 GB for the MLP intermediate, plus attention, which is fine with a fused SDPA kernel and huge without one.
- macOS caps GPU wired memory by default at well below 32 GB (it can be raised with `sysctl iogpu.wired_limit_mb`).
- **So: a 4-bit DiT (or h3.c BF16 SSD streaming) at 480p to 768p fits 32 GB. An 8-bit DiT plus ControlNet plus activations is borderline. The stock ComfyUI int8 route fails on MPS. The MacBook Air run shows Ref2VA can complete on 32 GB with community nodes.**

### 4.4 Time for our film (inference)
FLOPs per forward pass ≈ 2·17.3e9·N + 4·N²·5376·50, with N = packed rows. This model matched three Mac reports: M3 Ultra ≈5.4 TFLOPS effective, M4 Max MLX ≈6, M5 Pro ≈15 (as claimed). ComfyUI MPS on M4 Pro ≈4.
- Per denoising step over all 62 shots, padded per shot (7,943 frames): **1344x768 ≈ 197 PFLOP; 960x544 ≈ 77; 832x480 ≈ 55; 640x384 ≈ 32.** ControlNet v2.0 adds roughly 20%.
- At 4 TFLOPS (ComfyUI on MPS, the only native ControlNet path): 832x480 with 4 steps ≈ 15 h (+20% for ControlNet ≈ 18 h); with 8 steps ≈ 37 h; 768p with 20 steps ≈ 11 days.
- At 10 to 15 TFLOPS (MLX or h3.c-class, but **no ControlNet**): 832x480 with 4 steps ≈ 4 to 6 h; 768p with 8 steps ≈ 29 to 44 h.
- A base M6 has a 12-core GPU, fewer cores than the M4 Pro, M5 Pro or Max chips above, so expect the low end of each band. Add per-shot text encoding (≈1 to 2 min) and VAE decode. **Bottom line: one overnight run is only realistic at ≈480p with turbo 4 to 8 steps, which is off H3's ~1 MP training distribution, with soft faces and turbo artifacts. Native 768p is a multi-day job on this machine.**

---

## 5. Community quality and adoption (official paths only)
- Adoption: official repo 3.56M downloads; Comfy-Org repack 23.3M downloads and 2,135 likes; GitHub 9.5k stars; antirez/h3.c 2.8k stars **[verified]**.
- **Artificial Analysis "AA-Video-Editing v1.0" (captured 2026-10-05): MiniMax H3 ranks #2, Elo 1132 (±6, 12,043 samples)**, behind Wan 3.0 (1188) and ahead of Gemini Omni Flash (1125). Kling 3.0 Omni is the anchor at 1000. Priced at $7.80/min, so this is the **hosted API** (with Context-IR and 2K), not local H3-Base **[verified: https://artificialanalysis.ai/video/leaderboard/video-editing via headless browser]**.
- FloyoAI compared H3, LTX 2.3 and Wan 2.2 and found H3 has "the best motion quality of the three" **[reported: https://x.com/FloyoAI/status/2085756969034580267]**.
- Two characters from reference sheets in one 10 s shot (RTX 5090, 1344x768, 243 frames, 14 steps, 437 s): "no contamination", but "a `<Subject 1>` label carries no identity, so restate the full appearance in every shot or the model invents a person" **[reported: https://ai-muninn.com/en/blog/minimax-h3-ref2va-two-characters, 2026-09-06]**.
- Open failure modes in the official tracker: Ref2VA reference-fidelity regression locally (#84; possibly fp16 accumulation); garment penetration and object duplication (#82); blur in high-motion shots even at 50 steps (#74); all spoken lines sung (#68); pops at the start of audio (#50); multi-subject voice bleed (#17); a request for non-CFG-distilled weights (#75) **[verified titles: gh issue list MiniMax-AI/MiniMax-H3]**.
- The ComfyUI docs warn that INT8 Sage attention causes "morphing near the end of a clip or garbled on-screen text" **[verified]**.

---

## 6. Recommended shape if we try it (inference, not tested)
1. Proof-of-concept on 2 to 3 shots only: ComfyUI with native `MiniMaxH3ReferenceToVideo` + `MiniMaxH3FunControlNetApply` (v2.0). Control from Blender depth, or gray + pose for dancers. Two character reference sheets as `<Picture 1/2>`. Restate each character's full appearance in every prompt. Use 124-frame control renders with extended camera and action, and cut the shot frames by index.
2. Apply the PR #15902 VAE fix locally first. The other agent's nodes (GGUF/FP8-on-MPS) are needed to fit 32 GB.
3. Measure s/step at 832x480 and 1344x768 on the M6 before committing to the film. If ControlNet is not essential, h3.c (Ref2VA `--ref-video` + `--ssd-streaming` BF16) is the fastest and most faithful Mac runtime, but its structure adherence is only in-context.

---

## 7. Sources read (primary unless noted)
- https://huggingface.co/MiniMaxAI/MiniMax-H3 (README, LICENSE, docs/QA-about-License.md, docs/VIDEO_PROMPT_WRITING_GUIDE_{base,ref}_en.md, scripts/readme/*.sh, configs; API `?blobs=true`, `/commits/main`)
- https://github.com/MiniMax-AI/MiniMax-H3 (tree, README, requirements.txt, issues #16 #56 #69 #75 #84)
- https://www.minimax.io/news/minimax-h3-open-source (2026-08-03)
- https://huggingface.co/Comfy-Org/MiniMax-H3 (file list, README)
- https://github.com/Comfy-Org/ComfyUI: `comfy_extras/nodes_minimax_h3.py`, `comfy/ldm/minimax/model.py`, commit log; PR #15902
- https://docs.comfy.org/tutorials/video/minimax/minimax-h3 (+ `-native`, `-fun-controlnet`, `.md` variants)
- https://comfy.org/minimax/license
- https://github.com/huggingface/diffusers/blob/main/docs/source/en/api/pipelines/minimax_h3.md; `src/diffusers/modular_pipelines/minimax_h3/modular_pipeline.py`
- https://docs.sglang.io/cookbook/diffusion/MiniMax/MiniMax-H3 (via WebFetch summary); https://recipes.vllm.ai/MiniMaxAI/MiniMax-H3 (via WebFetch summary)
- https://huggingface.co/alibaba-pai/MiniMax-H3-Fun-Controlnet-Union and `-2.0`; https://huggingface.co/lightx2v/Minimax-h3-Turbo
- https://github.com/antirez/h3.c; https://github.com/MiniMax-AI/awesome-minimax-h3-integration
- https://pytorch.org issue https://github.com/pytorch/pytorch/issues/194922
- fal: https://fal.ai/learn/devs/introducing-h3-max-by-fal, https://fal.ai/models/minimax/h3-max/3d-to-video (via WebFetch summary); https://morphic.com/resources/models/minimax-h3-max (secondary)
- https://artificialanalysis.ai/video/leaderboard/video-editing (headless browser, 2026-10-05 02:26 UTC)
- Secondary/community: note.com/joh_luck, note.com/sepiablue, ai-muninn.com, seedance.tv blog, explainx.ai (h3.c article), MLX model cards listed in 4.2, drawthingsai/MiniMax-H3

## 8. Not verified / open questions
- The SGLang and vLLM pages were read only through WebFetch summaries, so their numbers are second-hand.
- Whether Draw Things exposes Fun ControlNet for H3; whether any MLX runtime supports Fun ControlNet (none of the cards I read mention it).
- Real s/step on an M6 base 12-core GPU (no reports exist); whether the PyTorch build has added `aten::_int_mm` for MPS since August.
- Cut fidelity when one control video spans several shots.

## 9. Community repos seen but not analyzed (other agent's scope)
unsloth/MiniMax-H3-GGUF, Abiray/MiniMax-H3-GGUF and -Pruned-GGUF, realrebelai/MiniMax-H3_GGUFs, leejet/MiniMax-H3-GGUF, joeygambino encoder GGUF, DeepBeepMeep/MiniMax-H3 (Wan2GP), FenomAI/Minimax-H3-WAN2GP, xmarre Pruned-Ref-Delta-Fused, MATLOWAI fused-turbo-int8, WarmBloodAban Singularity, akatz-ai/MiniMax-H3-Character-Swap-LoRA (v2v), ostris/minimax_h3_ref2va_jacked_lora (v2v), Cseti Ref2VA CrossView-Warp LoRA, SOLRICKS 3D-Animation-Style, lihaoyun6 Ref Patch, wyzborrero/ComfyUI-H3-FunControl, NikoDemon80/ComfyUI-H3-Motion-Context, huangserva/ComfyUI_MiniMaxH3_Director (v2v/rv2v templates), ComfyUI-AppleSilicon-FP8, ComfyUI-Spectrum-MiniMax-H3, OpenVDN/vdn-minimax-h3, FastVideo FastH3 (incl. MLX INT8/INT4), Efficient-Large-Model SoL-Refiner, MLX packs (pipenetwork, ddalcu, Sawfwair, gabrielrocco, Vayden, water1234, appautomaton, MrMofer, uetuluk2), loading-awesome/MiniMax-H3-Swift.
