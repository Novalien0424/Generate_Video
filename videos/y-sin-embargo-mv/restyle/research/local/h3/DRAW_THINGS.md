# Draw Things as an H3 runtime for "Y sin embargo" (M6 Mac mini, 32 GB, macOS 27.0)

Date: 2026-10-05. Read-only survey: nothing installed, downloaded (only HTTP HEAD for file sizes), signed in or
paid. It extends and corrects `NATIVE_RUNTIMES.md` §3.5/§4 and `../MAC_RUNTIMES.md` §2.4. Source was read at
draw-things-community `e51089d` (2026-10-04) and community-models `17d8518` (2026-09-28).

Tags: **[verified: URL/path]** = read in the primary source; **[reported: URL]** = someone else's claim;
**[inference]** = my reasoning. "Source" paths are relative to github.com/drawthingsai/draw-things-community.

---

## 0. Answer in brief

**Does Draw Things change the H3 runtime ranking for our Blender-driven pipeline? No.**

- **It cannot follow a render.** The H3 graph has image and audio reference rows only: no reference-video rows,
  no control branch (`ControlModel.swift`: `fatalError("MiniMax H3 does not support control models.")`), no
  video init, and no H3 model import (so no Viggle-Animate or other fine-tunes). Structure can only come from the
  first and last frame (FL2VA) or from text. Track A (ComfyUI + Fun ControlNet) and Track B (vpipe +
  `<Video 1>`) stay first and second.
- **It is still the best-engineered Mac H3 engine for what it does.** On 32 GB it runs 8-bit H3 (not GGUF Q4/Q5),
  with the 26.6 GB text encoder streamed from disk. It uses Int8 Neural-Accelerator kernels on M5-class GPUs,
  which the M6 should pass, and loads stages one after another.
- **Reported speeds:**
  - an M4 Max ran q6p 832×512×124 at 8 steps in 12.2 min;
  - an M5 Max does ≈768p×5 s at the default ≈50 steps in 17-18 min.
- **M6 estimate** [inference]: ≈20-30 min per 832×512×124 shot at 20 steps, so ≈1.5-2.5 nights for the film. Faster
  than Track A because there is no ControlNet and no reference video.
- **What blocks it on this Mac today:**
  - The headless CLI produces pure-noise output on M5 GPUs under macOS 27, even after the SDK fix. Only the GUI
    is known to work. The M6 is untested and probably affected.
  - macOS 27 blocks the CLI from reading the app's model folder (#134).
  - The 6-bit S model crashes (#130) and was replaced by 4-bit S on 2026-09-25.
  - Users report that the 4th consecutive generation usually fails, so an overnight queue must restart the app.
  - The GUI has no audio references.
  - Community quality reports: soft detail, "flashing faces" (eased by Sol), weak faces at distance, and speed LoRAs
    that flatten motion or turn to mosaic at 4 steps.
  - Sizes must be multiples of 64, so our planned 864×480 is impossible; 1024×576 is the nearest exact 16:9.
- **Role:**
  1. Keyframe and look-plate workstation (FLUX.2 Klein 9B KV, Qwen Image Edit 2511, Qwen Image 2.1).
  2. Optional "Track C" for FL2VA keyframe-anchored shots and Ref2VA identity tests in the GUI, if a shot can live
     without frame-locked structure.
  3. A cheap 8-bit reference to judge whether our Q4/Q5 GGUF Track A loses identity.

  Not the film route.

---

## 1. Corrections to our earlier notes

| Earlier claim | Correction | Tag |
|---|---|---|
| Latest app 26.0924.0 (2026-09-25) | Still true for the app (App Store and downloads page). The CLI/gRPC binaries moved to **v26.0928.0 (2026-09-28)**. An intermediate app build **26.0914.0** shipped on the App Store but is not on the downloads page. | [verified: https://drawthings.ai/downloads/ ; iTunes lookup API; https://github.com/drawthingsai/draw-things-community/releases ; reported: issues #130, #131, #132] |
| Variants "i6x 27-30 GB, i8x, q8p/q6p, SpinQuant 4-bit S" | The catalog now lists **q8p (default file), q6p, i8x, i4x**. **i6x ("6-bit S") was removed** on 2026-09-25 and replaced by **i4x ("4-bit S", 25.94 GB)**. i4x is not on HF but is served from static.libnnc.org. | [verified: community-models commit 3582140; HEAD static.libnnc.org] |
| #130 "6-bit FL2VA crash" | It is specifically the **6-bit S (i6x)** file. The plain **6-bit q6p works**, with and without Turbo LoRAs. | [reported: https://github.com/drawthingsai/draw-things-community/issues/130] |
| "img2img strength on the first frame only" | Wrong. With strength < 1, the canvas **still is replicated across all frames** as the init latent. It is a frozen-still init, not a video init. | [verified: LocalImageGenerator.swift `expandImageForEncoding`, `.minimaxH3` branch] |
| "draw-things-cli loop / gRPC" for the 62-shot queue | The CLI is currently broken on M5-class GPUs under macOS 27 (noise output). Remote/cloud CLI paths reject video. The GUI's built-in gRPC API server is the realistic automation route. See §7. | [reported: #124, #132, #134; verified: SKILL.md] |
| H3_OPEN_WEIGHTS: "whether Draw Things supports Fun ControlNet is unverified" | **Verified absent**, see §3. | [verified source] |
| Text encoder "Qwen 50-layer i8x 26.6 GB" (fit unclear) | It is **always loaded on demand for H3**, streamed from disk layer by layer. This holds even on large-RAM Macs. | [verified: ModelPreloader.swift `.textEncoder` → `.minimaxH3: return true`] |

---

## 2. Versions and cadence (Q1)

| Build | Date | H3-relevant content | Tag |
|---|---|---|---|
| App 26.0910.1 | 2026-09-11 | "Add support for MiniMax H3 series models, including LoRAs and TeaCache" | [verified: downloads page] |
| App 26.0914.0 | ~2026-09-15 (App Store only) | Not in release notes. Includes the 2026-09-14 "Change minimaxH3 RAM management logic" commit [inference from dates]. | [reported: #130/#131/#132 environment lines] |
| App 26.0924.0 | 2026-09-25 | "Added Sol Attention for MiniMax H3 series models to further speed-up high quality, long video generations"; "SpinQuant variant of 4-bit S … for lower RAM usage on low-power devices"; fixed eraser/paintbrush on macOS 27 | [verified: downloads page; App Store notes via iTunes lookup] |
| CLI / gRPCServerCLI v26.0928.0 | 2026-09-28 | Same three bullets; macOS binaries plus a Docker image | [verified: GitHub release] |
| Homebrew `draw-things-cli` | stable 26.0928.0 | homebrew-core formula. The bottle is linked against SDK 13.0, which is what breaks the NA kernels (#124, #132). | [verified: formulae.brew.sh API; reported: #124] |

**Cadence.**
- App releases come roughly every 2-6 weeks. In 2026: Jan 7/22, Feb 10, Mar 3/4/5/16/24/31, Apr 11/20, May 1/22,
  Jul 17, Sep 11/25 [verified: downloads page].
- The community repo gets commits almost daily (136 commits 2026-08-20 → 10-04), but since 09-14 most are for
  Local Code (the LLM agent app), DeepSeek and Qwen Image 2.1 [verified: git log].

**H3 commits since 26.0910.1** [verified: git log]:
- `f3a1e12` 09-14: RAM tiers (§5).
- `f7f949f` 09-15: `draw-things-cli` added to the public repo.
- `d4009bc` 09-23: more memory/streaming tiers (these are for the LLM MoE streaming).
- `174bc84` 09-23: Sol Attention.
- `d35435f` 09-24: Sol kernel fixes for M1/M2.

There are no H3 commits after 09-24.

**Roadmap.** Nothing H3-specific is announced in:
- the release notes;
- the releases.drawthings.ai blog (newest post 2026-09-12, about Local Code);
- the wiki (no H3 page; searching "MiniMax", "H3", "Sol Attention" or "SpinQuant" returns nothing);
- the issues.

That covers reference video, ControlNet/Fun Union, Viggle-Animate, mid-clip keyframes and longer clips. LTX
IC-LoRA (video-to-video) has been an open feature request since 2026-06-07 (#86) with no reply.
[verified: https://releases.drawthings.ai/archive ; wiki search; issue list]. X posts: see §9.

---

## 3. H3 feature set, verified in source (Q2)

| Capability | Status | Evidence |
|---|---|---|
| T2VA | ✓ | [verified: community-models `models/minimax-h3-fl2va/metadata.json` note] |
| I2VA / FL2VA | ✓ canvas = first frame, **first enabled moodboard image = last frame**. Extra moodboard images are dropped (`prefix(1)`). Rotary positions are 0 and `(frames-1)·5/3`, so there are **no mid-clip keyframes**. | [verified: LocalImageGenerator.swift `shuffles … prefix(1)`; UNetFixedEncoder.swift positions] |
| Ref2VA images | ✓ canvas + all moodboard images become `<Picture 1..N>`. **No cap in code**; the model's documented limit is ≤9 (earlier notes). Each reference is scaled to ≤ the output pixel area, keeping aspect, rounded to 32 (≈ lightx2v's recommended `match` policy). | [verified: LocalImageGenerator.swift `.fl2va, .ref2va` encode branch; TextEncoder `<Picture n>` prefix] |
| **Reference video** | **✗** (rechecked at `e51089d`). `MiniMaxH3RotaryEmbedding` has rows for text, reference images, reference audios, generated audio and video only. | [verified: Libraries/SwiftDiffusion/Sources/Models/MiniMaxH3.swift L41-160] |
| Audio references | **CLI only**: Ref2VA, one file (`--audio`, 32 kHz). **The GUI has none** ("no conditioning with audio / video yet", liuliu, 09-13). gRPC is broken (#131). | [verified: DrawThingsCLI.swift L555-558, L4352-4358; reported: #131] |
| **ControlNet / Fun Union / depth / pose** | **✗**. The H3 cases in `ControlModel.swift` (two places) are `fatalError("MiniMax H3 does not support control models.")`; `ControlNetImporter` also `fatalError()`s for H3. No H3 entries in ControlNetZoo or the community `controlnets/`. | [verified: ControlModel.swift L511-512, L2700-2701; ControlNetImporter.swift L261, L289, L381] |
| Video-to-video / denoise < 1 on a source video | **✗**. Strength < 1 replicates the one canvas still across all frames (§1). | [verified] |
| Inpainting / masks | A 2D mask on the canvas still ("Fix hires fix and masked generation for MiniMax H3"). It is not video inpainting. | [verified: commit 846bc87; inference on behaviour] |
| Hires fix (two-pass) | ✓ for H3 (low-res pass, then a latent upscale and a second pass). Never tested by anyone for quality. | [verified: commits 846bc87, fbace30] |
| Keyframes at arbitrary frames | ✗ (first and last only) | [verified] |
| LoRA | ✓ import of fused ComfyUI layout (`diffusion_model.blocks.N.attn.qkv_proj`, `mlp.fc1`) and diffusers/PEFT (`transformer_blocks.N.attn.to_q`, `ff.net.0.proj`). The importer auto-detects H3 by hidden size 5376. Covers all 50 blocks and the token refiner; the AdaLN "fixed" branch is mapped too. | [verified: LoRAImporter.swift L55-60, L1439-1447; Tests/MiniMaxH3LoRATests.swift] |
| LoRA training for H3 | **✗** (trainer supports SD/SDXL/SD3, FLUX.1, FLUX.2 Klein, Krea 2, Qwen Image, Z Image, ERNIE, Cosmos) | [verified: DrawThingsCLI.swift L3958-3983] |
| Import H3 checkpoints (BF16, fine-tunes, Viggle, Singularity) | **✗** (`ModelImporter` H3 cases are `fatalError()`) | [verified: ModelImporter.swift L547, L805, L2500] |
| Frame count | CLI: **1 or 17k+5, 5…362** (max 15.1 s). Default 124. Latent frames = 5k+2. | [verified: DrawThingsCLI.swift L3719-3724; ComputeUnits.swift] |
| Resolution | Width and height in **64-px units** (config stores `startWidth = width/64`). Default 832×512 (community config); CLI fallback 1344×768. **864×480 is not representable**; exact 16:9 options are 1024×576 and 2048×1152. | [verified: DrawThingsCLI.swift createConfiguration; configs/minimax-h3-*/metadata.json] |
| Recommended settings | "768-pixel short side, 50 DDIM Trailing steps, Text Guidance 1, Shift 12, Audio Shift 3" (CFG off, since the base is CFG-distilled). TeaCache off by default. | [verified: community-models notes/configs] |
| Seed / determinism | `--seed` (UInt32); default seed mode "Scale Alike". Same-seed bit-exactness is not documented. | [verified: Defaults.swift; inference on determinism] |
| Output | `.mov`/`.mp4` with H.264, HEVC, **ProRes 422 HQ / 4444**, with the generated audio track muxed in (no flag to drop it; strip it with ffmpeg). Video files carry no generation metadata (#129). gRPC returns per-frame images plus a separate audio buffer. | [verified: DrawThingsCLI.swift writeVideo; imageService.proto L133-143; reported: #129] |

---

## 4. Precision, kernels and quality (Q3)

**Variant naming** [verified: community-models `utils/models_json.py`; blog
https://releases.drawthings.ai/p/metal-quantized-attention-pulling, 2026-04-01]:
- **q8p / q6p**: "palettized" 8- and 6-bit weights (lookup-table quantization), dequantized to FP16 for compute.
  q8p is the catalog's default H3 file ("MiniMax H3"); q6p is "(6-bit)".
- **i8x, "8-bit S"**: Int8 weights with row-wise scales. On M5-class GPUs it runs as **dynamic activation
  quantization plus an Int8×Int8 matmul** (W8A8). Draw Things: "comparable to, and often better than, our 6-bit
  palettized quantization scheme". So it is lossy in the activations as well, unlike q8p.
- **i4x, "4-bit S"**: SpinQuant (rotation) 4-bit, "for lower RAM usage on low-power devices".
- **i6x, "6-bit S"**: retired (crash #130).
- **There is no BF16/FP16 H3 option** and no way to import one (§3).

**Sizes.** HF `drawthingsai/MiniMax-H3`, created 2026-09-11, never updated, 0 downloads counted: Draw Things
downloads from its own CDN [verified: HF API; HEAD on static.libnnc.org].

| File | GB |
|---|---|
| `minimax_h3_{fl2va,ref2va}_q8p.ckpt` | 34.97 each |
| `…_i8x.ckpt` | 34.37 each |
| `…_q6p.ckpt` | 30.15 each |
| `minimax_h3_fl2va_i6x` / `ref2va_i6x` (retired) | 27.31 / 30.36 |
| **`…_i4x.ckpt`** | **25.94 each** (static.libnnc.org only, 2026-09-23) |
| `qwen_3_vl_32b_50_i8x.ckpt` (text encoder) | 26.55 |
| `minimax_h3_vae_f16.ckpt` (video + audio VAE) | 5.51 |

These are whole-model files (≈33 B parameters, including the ~13 B AdaLN branch). Disk for one variant: q8p ≈
67 GB, i4x ≈ 58 GB; FL2VA and Ref2VA together add one more DiT [inference].

**Quality evidence.**
- None for H3 in any precision: no Draw Things or community comparison vs BF16, ComfyUI, h3.c or vpipe was found
  [verified absence: release notes, blog, wiki, issues; community search in §9].
- Expected order [inference]: q8p (weight-only 8-bit) ≥ i8x (W8A8) ≈/≥ q6p > i4x. For identity-critical Ref2VA,
  test q8p vs i8x on N16 before choosing.

**Fast paths on an M6** [verified: ccv `lib/nnc/mfa/ccv_nnc_mfa.cpp`; DeviceCapability.swift]:
- Neural-Accelerator kernels are enabled when `device->supportsFamily(Apple10)`; MFA itself needs Apple7.
- **Metal Quantized Attention** (Int8 attention: Q/K row-group scales, V row-wise affine) needs macOS ≥ 26.2 and
  Apple10, and is **on by default on M5-class GPUs**. It is 1.24-1.41× faster than MFA and can be switched off in
  Machine Settings [verified: blog 2026-04-01; DeviceCapability `isMQASupported`].
- Metal GPU families are cumulative, so an M6 should take every M5 path (NA GEMM, Int8 GEMM for i8x, MQA,
  NA-Int8 Sol kernel) [inference, high confidence; no M6 report exists].
- Lossy pieces, all toggleable, so a quality-first setup should A/B them on one shot:
  - MQA is int8 attention;
  - i8x is W8A8;
  - Sol Attention is approximate;
  - TeaCache skips steps.
- **Sol Attention** (NVIDIA's sparse attention): opt-in (`usesSolAttention`, default false). Block size 64,
  τ 0.5, dense for the first 2 steps (`solAttentionStart` 2). Layers 0, 1, 33, 34, 35 stay dense; only
  generated-video ↔ video interactions are approximated. It is **lossy**, with no published quality data
  [verified: MiniMaxH3.swift L712-746, L841; LocalImageGenerator.swift L114-126].
- **TeaCache** for H3 is a FirstBlockCache variant ("per-modality relative L1 directly, without a fitted
  polynomial"), off by default. It skips steps, so it is lossy [verified: ModelZoo.swift L3456-3458; configs].
- VAE: tiled decoding is forced for H3 (256×256 tiles, 64 overlap) [verified: commit 6bdfff0; configs].

---

## 5. Memory on 32 GB (Q4)

What the code does on a 32 GB Mac (34.36 GB physical) [verified: DeviceCapability.swift, ModelPreloader.swift,
UNetProtocol.swift, commit f3a1e12]:
- `memoryCapacity` is **`.veryHigh`** (≥31 GiB, a tier added 2026-09-14). In Automatic JIT mode the **H3 DiT is
  not partially offloaded**.
- On 24-31 GB Macs (`.high`), H3 streams the FFN up/gate projections and keeps attention-out and FFN-down resident
  ("~5.4 GiB at 8-bit").
- The user can force this with the JIT weights-loading setting (`JITWeightsLoading`: automatic / always
  partially / always fully / never). The exact UI label is not verified; it is probably in Machine Settings.
- **Text encoder: always on-demand for H3**, even on large Macs. The 26.6 GB Qwen3-VL streams from disk during
  encoding and never sits in RAM whole.
- The weights cache is **0 on Macs < 47 GiB**, so the text encoder, the AdaLN "fixed" encoder, the DiT and the VAE
  run and release one after another.

Peak estimate for i8x/q8p on our M6 [inference]:
- The main 50-block DiT is ≈19-20 B parameters, so ≈20 GB resident at 8 bits. The AdaLN branch (~13 B) runs in
  its own stage.
- Activations at 1344×768×209 (62 latent frames × 24 × 42 ≈ 62k video tokens, hidden 5376, FFN 14336) are a few
  GB with flash attention.
- **Expect ~22-26 GB**: tight but plausible against the 26.8 GB ceiling.
- If it swaps, use JIT "Always partially" (≈ −8 GB) or i4x (≈ −6.5 GB of file size).

Reported memory on other machines [reported unless tagged]:

| Machine | Job | Memory | Source |
|---|---|---|---|
| M4 Max 48 GB | q6p FL2VA, 832×512×124, 8 steps | not stated; "Output video and audio are both correct" (731.6 s; 787.1 s with lightx2v 8-step) | #130 comment, 09-25 |
| M4 Pro 64 GB | Ref2VA i8x, 832×512 × 124 / 243 / 362 | "peak" 9.7 / 16.4 / 23.1 GB | rd/1wkb4jh |
| M4 64 GB / M4 Max 64 GB (3 jobs) | 852×512×10 s; 1024×768×243; 768×1152×362 | 16.4 / 24 / 38 GB | rd/1wo128s, SD/1wmqqnj, rd/1wiri1i |
| M4 Max 64 GB | q8p Ref2VA, 1344×768×362 | ≈55 GB, 89 % memory pressure | rd/1wkb4jh |
| M4 Pro 24 GB | i8x | peak RSS 13.9-15.8 GiB, swap 5-7.8 GB, never finished without TeaCache | [verified: note.com/drawthingsguide] |
| M3 Pro 36 GB | anything above 512 px or 124 frames | stalls | rd/1weupxg |
| M3 18 GB | — | swap stalls | rd/1wf34vb |

The 9.7 GB figure at 832×512×124 is below the ≈20 GB of 8-bit DiT weights, so those tools probably did not count
GPU-wired or file-backed memory. Treat the low numbers as unreliable [inference].

**Max frames at 768p on 32 GB** [inference]. The CLI cap is 362 frames. The 64 GB numbers above (24 GB at
1024×768×243; 38 GB at 768×1152×362; 55 GB at 1344×768×362) suggest:
- 1344×768×124 fits on 32 GB;
- **1344×768×209 is borderline** (≈30-35 GB by interpolation);
- 362 frames at 768p will not fit without JIT partial streaming.

Unmeasured. On 32 GB the app's automatic mode puts H3 in the "veryHigh" tier with no partial offload, so a
long 768p shot may swap rather than stream unless JIT is forced. One user reports that JIT weight loading made H3
**fail to load** [reported: rd/1wdyqki]. Test both modes on night 0.

---

## 6. Speed (Q5)

| # | Machine | Variant / settings | Job | Time | Tag |
|---|---|---|---|---|---|
| D1 | M4 Max 48 GB (40c), macOS 27.0, DT 26.0914.0 | q6p FL2VA T2V, DDIM Trailing, 8 steps, shift 12/3 | 832×512×124 | 731.6 s total; 787.1 s with lightx2v 8-step LoRA (+7.6 %) | [reported: https://github.com/drawthingsai/draw-things-community/issues/130, 2026-09-25] |
| D2 | M5 Max 128 GB | defaults (≈50 steps), no LoRA | ≈768p, 5 s | **17-18 min** | [reported: https://www.reddit.com/r/drawthingsapp/comments/1wjqg1q , /1webrls, 09-12..18] |
| D3 | M5 Max 128 GB, High Power | Turbo LoRA | 768², 5 s | 1.5-2 min | [reported: rd/1wjqg1q] |
| D4 | Mac mini M4 Pro 64 GB (20c) | Ref2VA i8x, lightx2v, 8 steps | 832×512 × 124 / 243 / 362 | 27 m 50 s / 1 h 09 m / 2 h 05 m (macOS 26); "peak" 9.7 / 16.4 / 23.1 GB (measurement unclear, see §5) | [reported: rd/1wkb4jh chart, 09-19] |
| D5 | same | FL2VA i8x T2V, 4 steps | 768²×124 | 1,250 s on macOS 26 → **856 s on macOS 27** | [reported: rd/1wux6fe, 10-01] |
| D6 | M4 Max 64 GB (40c) | Ref2VA q8p, TaoMate 3-step | 1344×768×362 | 9,081 s, ≈55 GB, 89 % memory pressure | [reported: rd/1wkb4jh comment] |
| D7 | iPad Pro M5 16 GB (10c) | FL2VA i8x, no LoRA, 18 steps | 576×384×107 / 832×448×192 (T2V) | 984 s / 3,278 s | [verified from video frames: https://youtube.com/watch?v=Y83g9eMnxWo , 09-18] |
| D8 | same | 4-step larryvrh v4 / lightx2v FL2V (shift 6) | 832×448×124 | 627 s / 682 s | same |
| D9 | MacBook Pro M5 16 GB (10c) | FL2VA i8x, TaoMate 3-step | 1024×576, 8-10 s | 15-20 min | [reported: https://reddit.com/r/StableDiffusion/comments/1wmqqnj , 09-21] |
| D10 | Mac mini M4 Pro 24 GB | 6-bit, 8 steps, TeaCache on | 512²×39 | 318 s, swap +4.07 GB, RSS 10.4 GiB. **Without TeaCache the 8-bit S run never finished** (swap 5-7.8 GB). | [verified: https://note.com/drawthingsguide/n/na5e373dcda3b , 09-12] |

Full community table: §9.

**Mac engine comparison.**
- Draw Things says its M5 stack runs "1.24× to 2.57× faster than the next best alternatives, including mflux,
  Ollama, iris.c, and mlx-video" (image/LLM workloads, not H3) [reported: blog 2026-04-01].
- No H3 head-to-head of Draw Things vs ComfyUI, h3.c or vpipe exists [verified absence; see §9].

**M6 estimate** [inference]. Two anchors that roughly agree:
- **Per core.** Draw Things measured M5 Max ≈ 3.3× M4 Max out of the box. An M6 base (12 cores, NA) is therefore
  ≈ 12/40 × 3.3 ≈ **1× an M4 Max**, which by D1 is ≈ 85-90 s per step at 832×512×124.
- **Scaled from D2.** ≈ 20 s/step at 768²×124 on the 40-core M5 Max, × 40/12 gives ≈ 65 s/step on 12 cores, or
  ≈ 50 s/step at 832×512×124.
- The 16 GB M5 iPad/MBP numbers (D7-D9) are slower per core: they stream weights and are thermally limited, so
  they are not M6 anchors.

**Per-shot and film estimate** [inference]:
- 832×512×124 at 20 steps ≈ **20-30 min** including text-encoder streaming, the AdaLN stage and VAE decode
  (≈3-5 min of fixed cost).
- Film at 832×512, 20 steps: ≈ 5,699 grid frames ≈ 46 × 124-frame equivalents ≈ **15-23 h ≈ 1.5-2.5 nights**.
  There is no ControlNet and no reference video, so the token count is lower than in Track A/B.
- 1024×576 adds ≈ 40 % tokens; 1344×768 roughly 2.5-3× time.
- The macOS 27 speed-up in D5 (×1.46) comes from the ANE path for "S" models on M4. On M5-class chips the ANE gives
  no speed-up, only lower power [reported: rd/1wux6fe], and the code agrees: ANE-for-MFA is only on
  Apple9-not-Apple10 (DeviceCapability.swift `isMFAAppleNeuralEngineFaster`).

These numbers are only a plan anchor until a night-0 run.

**vs other engines (H3):**
- Conflicting anecdotes: DT "about 7-8 mins faster" than vpipe on an M4 [reported: rd/1webrls] vs vpipe "runs
  faster than DT for me" [reported: SD/1wmqqnj].
- On the same M4 Pro 24 GB, h3.c did 512²×56, 4 steps, in 3 m 51 s at ≈10 GB with no swap, where DT 8-bit S
  needed TeaCache to finish [verified: note.com/drawthingsguide, 09-12; not the same job].
- No controlled comparison exists.

---

## 7. Automation (Q6)

| Route | What it can do for H3 | Status on M6 / macOS 27 |
|---|---|---|
| **draw-things-cli** (Homebrew core or GitHub release, GPL-3; or build with Bazel/SwiftPM) | `generate --model minimax_h3_ref2va_q8p.ckpt --prompt-file p.txt --image canvas.png --image ref2.png … --audio vocal.wav --frames 209 --width 1024 --height 576 --steps 20 --seed N --strength 1 --config-json '{"loras":[{"file":…,"weight":1}],"shift":12,"shiftForAudio":3,"usesSolAttention":false,"teaCache":false}' --video-format prores422hq --output shot.mov --local --offline`. Timing summary with per-step durations. Fine for an unattended 62-shot shell loop. | **Broken in practice**: (1) the Homebrew bottle links SDK 13.0, so the NA kernels fail to compile on M5 (#132, #124); (2) the SDK-27 GitHub release 26.0928.0 compiles but **outputs pure noise** on M5 / macOS 27 (#124 update 2026-09-29, #132 comment); (3) macOS 27 denies the CLI access to the app container's `Models` folder, and the toggle cannot be enabled (#134; use `--models-dir` on a non-container path). The M6 is untested and probably affected [inference]. |
| CLI `--remote` / `--cloud-compute` | **Reject video output and `--audio`.** Cloud is paid, so excluded anyway. | n/a |
| **GUI's API server, gRPC** (in app, port 7859, optional TLS / shared secret) | `GenerateImage` takes canvas + `shuffle` hints (Ref2VA refs / FL2VA last frame) + FlatBuffer configuration. It returns all frames as images plus `generatedAudio`. H3 Ref2VA with canvas + one shuffle hint "generates normally" [reported: #131]. | Works where the GUI works. Audio hints broken (#131). Needs a client: community Python/TS gRPC clients exist (not reviewed); an MIT Swift client was proposed (#135). |
| GUI HTTP API (A1111-style, :7860) | txt2img/img2img only; **no moodboard** (#87), so no Ref2VA multi-reference and no FL2VA last frame | not suitable |
| In-app JavaScript scripts | `pipeline.run({configuration, prompt})`, `canvas.loadImage(file)`, `canvas.addToMoodboardFromSrc(dataURI)`, `clearMoodboard()`, `setMoodboardImageWeight` | Can loop over shots with per-shot refs [verified: Libraries/Scripting/Sources/SharedScript.swift]. Saving video relies on the app's "Save Generated Media to" folder; after a video run the canvas holds the last frame. Sandbox file access is limited (Pictures paths) [inference]. Unproven for H3. |
| gRPCServerCLI (headless server) | Same ccv build as the CLI, so the same NA/macOS-27 risk. A separate report: video 20×+ slower than the GUI's API server for Wan 2.2 (#122). | not recommended |

**CLI pitfalls** [verified: DrawThingsCLI.swift]:
- Every `--image` is **resized and center-cropped to the output size** before encoding. Pad character sheets to the
  output aspect yourself, or the sides are lost.
- If you are signed in, non-video image jobs **auto-route to cloud compute** unless `--local` or `--offline` is
  given (L4328-4339). We never sign in, but pass `--local` anyway.
- Without `--output`, nothing is saved.

**Verdict.** An unattended 62-shot H3 queue is possible only through the GUI gRPC server today, with our own
client. That is buildable in an evening [inference], but it needs the app installed and running.

---

## 8. Bugs and quality issues (Q7)

| # | Date | What | Relevance |
|---|---|---|---|
| 130 | 09-22, open | MFA precondition crash with **H3 6-bit S (i6x)** FL2VA, CLI and GUI, M4 Pro (macOS 26.6.2) and M4 Max (macOS 27.0). The same crash with or without LoRAs and with MFA off. **q6p works.** No maintainer reply, but i6x was pulled from the catalog 09-25. | Avoid i6x (a stale download). |
| 131 | 09-23, open | gRPC decodes audio hints as Float16, so H3 Ref2VA audio references return an empty result with gRPC status OK | No audio refs over gRPC. A client must check that frames came back. |
| 132 / 124 | 09-12 → 09-29, open | CLI NA kernels: compile failure (SDK 13.0 bottle); with the SDK-27 binary, **noise output** on M5 / macOS 27. No ccv fix (`setLanguageVersion` absent as of ccv 6a611be, 09-28). | Blocks the CLI on our class of machine. |
| 134 | 09-29, open | macOS 27 denies cross-team container access; the CLI and gRPCServerCLI cannot read the app's Models folder | Keep models outside the container (External Folder) |
| 129 | 09-22, open | No generation metadata in H3 MOV/MP4 | Log settings ourselves |
| 122 | 08-31, open | gRPCServerCLI video ≫ slower than the GUI API server (Wan 2.2) | Use the GUI server |
| 127 | 09-17, open | HTTP API returns no image when no project is open (Z-Image) | The HTTP API is fragile |
| 121 / 119 | Aug, open | img2img / Qwen Edit 2511 crashes over HTTP/gRPC | Edit models over the API may crash |

Community-reported failures (Reddit; not in GitHub) [reported]:
- **The 4th consecutive generation "fails almost 100%"** on a 64 GB Mac, suspected to be a resource leak
  (rd/1wkb4jh). For an overnight queue: restart the app or server every 2-3 shots.
- JIT weight loading stops H3 from loading (rd/1wdyqki).
- iPad crashes with the recommended Ref2VA settings (rd/1wf03y2).
- A 48 GB M5 Pro crashes at start with 6-bit S (rd/1wiri1i, matching #130).
- Intermittent grainy blocks at steps 3-4 at 1024×576 on a 16 GB M4 (rd/1wrjgu5).
- Ref2VA sometimes "ignores the reference" (rd/1wqvn0q).

User reports on face quality, flicker and artifacts: §9.

---

## 9. Community evidence (Q8)

Swept 2026-10-05: YouTube metadata and auto-subs (yt-dlp), X via the research browser, Reddit
(r/drawthingsapp = "rd/", r/StableDiffusion = "SD/"; prefix `https://www.reddit.com/r/<sub>/comments/`), note.com.
Raw notes are in the session scratchpad (`dt_community/`).

### 9.1 Official statements (X, Reddit replies by liuliu)

- **Sol Attention** is an "approximation attention … Toggle it on … in Settings would lower the quality (hard to
  describe) with noticeable speed-up". No numbers given [verified: rd/1wqvn0q, 2026-09-26].
- **Defaults** are "Max Quality". TeaCache must be enabled for "approximate quality" [verified:
  https://x.com/liuliu/status/2098612643443658917 , 09-12].
- **No audio or video reference** in the app: "does not support … Audio as a reference input … nor … L2VA"
  [verified: https://x.com/drawthingsapp/status/2099511868935254079 , 09-14]. liuliu: Ref2VA works "But no
  conditioning with audio / video yet" [verified: rd/1weupxg, 09-13].
  - "Yet" is the only hint of a future reference-video feature. No date, no commit.
- **TaoMate 3-step LoRA endorsed.** Kijai's ComfyUI-format file is 182 MB [verified:
  https://x.com/drawthingsapp/status/2101302551803248690 , 09-19].
- The 26.0924.0 X post mentions 4-bit S only for Qwen Image 2.1 [verified:
  https://x.com/drawthingsapp/status/2103646059838976138]. The downloads page says it also covers H3.
- Nothing found for: ControlNet/Fun Union, Viggle-Animate, mid-clip keyframes, longer clips, H3 on M6, or H3 on
  DT+ cloud (users quote cloud estimates of >130,000 compute units [reported: rd/1wpgcwc]).
- The ffmpeg commit (09-21) was read by a user as video-to-video prep [reported: rd/1woz6xy]. The surrounding
  commits are for Local Code, so this is **speculation**.

### 9.2 YouTube

- **Cutscene Artist, "DRAW THINGS MiniMax H3 on Mac and iPad"** (2026-09-19, 5.3k views) [verified:
  https://youtube.com/watch?v=P2Pnw9csiE4]. A settings guide; no Mac benchmark.
  - Steps: "recommended steps is 50 … pretty clean results between 18 and 22" without a LoRA (4:21).
    Guidance 1, shift 12, audio shift 3.
  - FL2VA does "a lazy transition wipe, or a very quick fade" unless the prompt describes the in-between action
    (3:04). **Relevant for keyframe-anchored shots.**
  - High resolution needs tiled decoding at 256×256, otherwise a grid artifact appears (9:15).
  - Ref2VA in the app takes images only (11:25).
  - iPad card: M5 iPad Pro 16 GB, 8-bit S + TaoMate 3-step, 384×576×124, >4 min.
- **工具狂 ToolBuddy** (EN Y83g9eMnxWo, 09-18, 7.3k views; ZH qv6IQRGkqsQ, 09-17, 7.1k views) [verified].
  - M5 iPad Pro 16 GB timings (in §6 and the table below).
  - Advice: "M4-or-later … 32 GB or more" to be comfortable, start at 576×384×107, TaoMate for fewer steps.
    8-bit S vs 6-bit S speed "差异不大" (not much different).
  - Enthusiast tutorial; not sponsored.
- **Draw Things 日本語ガイド** (09-12) [verified: https://youtube.com/watch?v=ifRIVxK4DJY ;
  https://note.com/drawthingsguide/n/na5e373dcda3b].
  - M4 Pro 24 GB: "動くが条件付き" (it runs, with conditions).
  - 8-bit S + Turbo LoRA + 4 steps gave a **mosaic**.
  - Quality: "細部は柔らかく" (soft detail); blinks are kept.
- No video tests Sol Attention or SpinQuant 4-bit S. Other Mac H3 videos (h3.c, MLX apps) are not about Draw Things.

### 9.3 Quality reports (H3 in Draw Things) [reported]

- **Faces:**
  - "smudges, grainy", fixed by using the FL2V LoRA instead of the Ref2V LoRA (rd/1whm4cf, 09-16);
  - "ugly faces at distance" (rd/1webrls);
  - background faces "a bit off" (rd/1wnlms9);
  - **"flashing faces" problem**: Sol Attention "helped … Not completely but much better"
    [verified: https://x.com/Webbieotw/status/2103794392016572450 , 09-26].
- **Speed LoRAs:**
  - TaoMate 3-step "REALLY limits the expressiveness of the motion" (SD/1wqov5t, 09-26).
  - lightx2v LoRAs come out blocky or pixelated in DT **unless the network scale is set to 0.125 and the 1.96 GB
    (ComfyUI) file is used** (rd/1weupxg). This is an import-scale pitfall.
  - "8 bit with the 4 steps lora is incredible, even on my M1 16g Mac" [verified:
    https://x.com/Webbieotw/status/2098711887458214130 , 09-12].
- **General:** characters "stiff … AI/robotic voice", but "prompt adherence was also exceptional" (SD/1wmqqnj);
  4-step Turbo at 512² on an M5 Max: "quality pretty bad" (rd/1webrls).
- Bot-like praise replies on X (@SophiaAiExpert, @AliceInfoAi and similar) were ignored. @ai_hakase_ reposts
  Reddit.

### 9.4 All community speed data points (H3 in Draw Things)

| Machine | Variant | Res × frames | Steps / LoRA | Time | Source |
|---|---|---|---|---|---|
| iPad Pro M5 16 GB | FL2VA i8x I2V | 576×384×107 | 18, none | 984 s | Y83g9eMnxWo (frames) |
| same | T2V | 832×448×192 | 18, none | 3,278 s | same |
| same | T2V | 832×448×124 | 4, larryvrh v4 | 627 s | same |
| same | FL2V, shift 6 | 832×448×124 | 4, lightx2v | 682 s | same |
| same | I2V | 512×768×175 | 3, TaoMate | 762 s | same |
| same | T2V | 576×448×362 | 3, TaoMate | 1,025 s | same |
| same | Ref2VA i6x | 832×448×141 | 3, TaoMate | 639 s | same |
| M4 Pro 24 GB | 6-bit | 512²×39 | 8, TeaCache | 318 s | note.com/drawthingsguide |
| M4 Pro 64 GB (20c) | Ref2VA i8x | 832×512 × 124 / 243 / 362 | 8, lightx2v | 27:50 / 1:09:00 / 2:05:00 | rd/1wkb4jh |
| same, macOS 27 | Ref2VA i8x | 5 s | 4, turbo | 9:22 | same (edit 10-03) |
| same | FL2VA i8x T2V | 768²×124 | 4 | 1,250 s → 856 s (macOS 26 → 27) | rd/1wux6fe |
| M4 Max 48 GB | q6p FL2VA | 832×512×124 | 8, none / lightx2v | 731.6 / 787.1 s | GitHub #130 |
| M4 Max 64 GB (40c) | Ref2VA q8p | 512²×124 | 4, turbo | 304-543 s (power mode) | Y83g9eMnxWo 5:52 (screenshot) |
| M4 Max 64 GB (40c) | Ref2VA q8p | 1344×768×362 | 3, TaoMate | 9,081 s, ≈55 GB | rd/1wkb4jh |
| M5 Max 128 GB | defaults | 5 s | ≈50, none | 17-18 min | rd/1wjqg1q, rd/1webrls |
| M5 Max 128 GB | turbo, High Power | 768², 5 s | turbo | 1.5-2 min | rd/1wjqg1q |
| M5 Max 64 GB | turbo | 768², 8 s | turbo | 6-12 min | rd/1wjqg1q |
| MacBook Pro M5 16 GB (10c) | FL2VA i8x | 1024×576, 8-10 s | 3, TaoMate | 15-20 min | SD/1wmqqnj |
| Mac mini M4 16 GB | i8x | 768×576×124 | 4, turbo | 29 min | rd/1webrls |

Unreliable claims (excluded):
- "89 seconds on my M5 Ultra" for 576×384×124 at 18 steps (configuration unknown).
- One config that contradicts its own description (coberholzer).

No Sol or 4-bit S timings or memory exist. One user asked about the RAM requirement for 4-bit S and got no
answer (rd/1wqvn0q).

**Empty searches:**
- YouTube: "draw things 4-bit spinquant", "draw things sol attention", iPhone queries;
- X: `to:liuliu H3`, Japanese/Chinese "Draw Things H3";
- Qiita/zenn posts specific to Draw Things;
- any M6 H3 number. One post says an M6 mini "feels four times faster" than an M4 mini, with no figures
  [reported: rd/1ws56or].

---

## 10. LoRAs for speed and memory

### 10.1 What Draw Things itself offers

- **No H3 LoRA ships in Draw Things.** The built-in LoRA list (`LoRAZoo.builtinSpecifications`) has 11 SD/SDXL
  entries. The community catalog (`community-models/loras`, 120 entries) has LTX-2/2.3 distilled and camera LoRAs
  but **no H3 LoRA**, and no H3 config references one (`"loras": []`) [verified: LoRAZoo.swift L109-160;
  community-models `loras.txt`, configs].
- "Including LoRAs" in the 26.0910.1 notes means **user import** of third-party files (§3), not a curated list.
  The premise that Draw Things lists many H3 LoRAs is not supported by the source or catalog.
  - The one official pointer is an X post endorsing the **TaoMate 3-step** LoRA (Kijai's 182 MB file)
    [verified: https://x.com/drawthingsapp/status/2101302551803248690 , 09-19].
  - Imports users have documented: TaoMate 3-step, larryvrh v4, lightx2v FL2V 4/8-step and Ref2V, Parasyte
    Turbo [reported: #130; Y83g9eMnxWo; rd/1weupxg].
  - Import pitfall: lightx2v files come out blocky or pixelated unless imported at **network scale 0.125** using the
    1.96 GB ComfyUI-layout file [reported: rd/1weupxg]. This matches the baked `alpha/rank` 0.0625 noted on some
    lightx2v files [verified: drbaph card], so check the scale on import.
- How Draw Things applies them [verified: LocalImageGenerator.swift L4115-4121, UNetFixedEncoder.swift L385;
  LoRAMiniMaxH3 graph]: on quantized models it can run the LoRA **separately (unmerged)** beside the 8-bit weights.
  Peak memory therefore goes **up** by the LoRA size (≈0.3-2.8 GB), and D1 measured +7.6 % time.

### 10.2 The H3 speed LoRAs (HF data read 2026-10-05)

| LoRA | Method / steps | Checkpoint | Size | Draw Things? | Quality notes |
|---|---|---|---|---|---|
| **lightx2v Minimax-h3-Turbo** (ModelTC, Apache-2.0, 1.53 M dl) | step-distilled: FL2V 4-step v0.1/v1.0/v1.1/v1.2 768p; **FL2V 8-step v1.0 (+768p)**; Ref2V 4-step v0.1; Ref2V 8-step v1.0 768p | FL2VA / Ref2VA files are separate | 1.38 GB diffusers / 1.96 GB ComfyUI (drbaph rank-20 resizes 0.30-0.33 GB, 94.95-98.3 % Frobenius norm kept) | **Yes: the FL2V 8-step 768p ran in DT on q6p, correct output** [reported: #130] | Their Studio uses FL2V 8-step v1.0 768p at "8 NFE, video shift 6, audio shift 3". Roadmap: "Improve the visual quality and consistency of Ref2VA and FL2VA Turbo". Recommends reference resize `match` [verified: github.com/ModelTC/Minimax-H3-Turbo README]. Ref2V 8-step "pixelated" in mlx-serve [reported: https://github.com/ddalcu/mlx-serve/issues/453]. |
| **alibaba-pai MiniMax-H3-Acc-LoRAs** (PDD) | 8 steps | separate FL2VA / Ref2VA files | 1.37 GB each, rank 64 | likely (diffusers/VideoX-Fun layout) [inference] | Demo grid compares base vs lightx2v 4-step v1.1 vs Acc 8-step; no metrics [verified card]. Same team as Fun ControlNet, so the most natural pairing with Track A [inference]. |
| **larryvrh MiniMax-H3-Turbo-Lora** | 4-8 steps; v4 step600 EMA recommended | T2V/I2V (pruned or full base) | 0.78 GB | probably loads; needs its dual-schedule sampler in ComfyUI. DT's DDIM Trailing with an audio shift is the analogue but untested [inference] | v1 ~850 "over-sharpened / plastic"; v4 fixes it, but at **4 steps + fast motion "motion-smear / trailing ghosting"**. "Past 8 steps … over-sharp artifacts". Merged mode is "a bit softer on quantized bases" [verified card]. |
| **HyperFlow** (Video Rebirth) | 8 steps, data-free self-distillation, fixed sigma grid; ≈3× end to end vs 49-NFE | one file for T2VA/FL2VA/Ref2VA | 2.8 GB, rank 256 (drbaph ComfyUI 3.9 GB / rank-20 0.32 GB) | **No**: "Not a generic LoRA", it carries keys for a second time embedder [verified card; inference for DT] | No published quality metrics |
| FastVideo **FastH3** (DMD2) | 4-step (Preview v1, VSA/dense) / 8-step V2 | **T2VA only**: "FL2VA and Ref2VA were not distilled" | dense LoRA 1.49 GB, VSA 5.34 GB (needs the CUDA VSA kernel) | irrelevant (T2VA) | "Difficult motion, fine detail, and some audio may remain below the base" [verified card] |
| PDMD 2/4-NFE (pdmd2026; ComfyUI conversions by Iwannapose, 2026-09-30) | 2 or 4 NFE | not stated (T2V) | rank 128 | unknown | Very new; earlier conversions were silent no-ops [verified card] |
| **TaoMate 3-step** (Alibaba TaoLive; Kijai/drbaph conversions) | 3 steps (built for a streaming runtime) | FL2VA (used on Ref2VA too) | 182 MB (Kijai) / 2.48 GB (drbaph) | **Yes, officially endorsed** (X, 09-19); the most-used LoRA in DT tutorials | "REALLY limits the expressiveness of the motion" [reported: SD/1wqov5t]; audio sometimes needs one extra step [reported: rd/1wnv3uc]. Bad fit for dance. |
| VDN-H3 8-step DMD extracts (drbaph) | 8 steps, from the VDN hybrid-attention model | FL2VA / Ref2VA / both | 2.3 GB | unknown | experimental |
| FlashGen 4-step (Ascend) | 4 steps | **T2VA only** | 1.26 GB | irrelevant | — |
| Parasyte Turbo (Civitai; Bambushu's default at strength 1.5, 8 steps) | 8 steps | FL2VA | — | **Yes**, imported in DT [reported: #130] | Bambushu calls Turbo "for volume and previz, not the hero render"; EasyCache/Spectrum on top of Parasyte failed visual review. (The macOS 27 "17-frame boundary jumps" report in their #2 used Parasyte but points upstream of the LoRA, at MPS.) |
| joyfox fl2va 4-step (Mickmumpitz) | 4 steps | FL2VA/Ref2VA use | 752 MB | unknown | "20 [steps] … slower, more faithful, softer. The turbo LoRA oversharpens" |
| Viggle-Animate DMD LoRA | 3 passes | Viggle fine-tune only | 2.67 GB | **No** (DT can't import H3 fine-tunes) | — |

Quality cost of speed LoRAs in general [reported; collected in COMFY_MPS_AND_DRIVE_MODES.md and
NATIVE_RUNTIMES.md]:
- ComfyUI docs: "At 4 steps a reference can end up barely applied … leave [Turbo] off and run the base 20-step
  schedule" when a shot must follow a reference. Turbo shows "unstable triangular grid artifacts" first. This is
  critical for Ref2VA identity and for ControlNet.
- h3.c #51: "Turbo 6 steps … more artifacts in eyes and fingers; for close-up faces / finals I stay on Standard".
- Bambushu: Turbo "is for volume and previz, not the hero render".
- jo-nike's eval (2026-08-07, 25 configs vs base 20 steps): distillation "is known to hurt the quietest and the most
  sustained vocal registers" (pitch drift, warble). Audio does not matter for us; we discard H3 audio.
- The 8-step variants are consistently closer to base than 4-step (lightx2v's Studio choice; larryvrh "6-8 steps
  look noticeably better than 4").
- In Draw Things specifically:
  - 8-bit S + Turbo + 4 steps gave a **mosaic** on an M4 Pro 24 GB [verified: note.com/drawthingsguide].
  - The Ref2V LoRA gave "smudges, grainy" faces, fixed by switching to the FL2V LoRA [reported: rd/1whm4cf].
  - 4-step Turbo at 512²: "quality pretty bad" [reported: rd/1webrls].

### 10.3 Do any of them reduce memory?

**No. Step distillation cuts the number of DiT passes (time), not peak memory.** In Draw Things an unmerged LoRA
adds its size, ≈0.3-2.8 GB. What actually changes the footprint:

| Lever | Memory effect | Quality cost | Where |
|---|---|---|---|
| Lower-bit weights (i4x 25.9 GB vs q8p 35.0 GB; GGUF Q4/Q5) | − weights | yes, unquantified for H3 | DT, ComfyUI |
| Partial / full JIT weight streaming | − up to ≈8 GB (partial) / most of the DiT (full) | none (slower) | DT JIT setting; vpipe/h3.c SSD streaming |
| Text encoder on demand / in its own phase | − 15-27 GB at sampling time | none | DT (always for H3), ComfyUI cache-none |
| AdaLN precompute ("pruned/curve" bases, mere.run caches, DT's separate fixed-encoder stage) | − ≈13 GB resident | none if exact; pruned-curve bases need matching LoRAs (`H3AdaLNLoRAFix strip`) | ComfyUI pruned GGUF, DT built in |
| Fewer tokens (resolution, frames; no `<Video 1>`) | − activations (quadratic attention time) | resolution | everywhere |
| CFG-distilled base (no uncond batch) | already in the base | — | all |
| Sol / sparse attention, TeaCache, EasyCache, Spectrum | ≈0 (time only) | yes (smear, artifacts) | DT, ComfyUI |
| Merging a LoRA into weights (ComfyUI `low_vram`) | avoids the LoRA overhead | "a bit softer on quantized bases" | ComfyUI larryvrh node |
| Resized LoRAs (drbaph rank 20-28) | LoRA overhead 1.9 → 0.3 GB | small (94-98 % norm kept) | any loader |

### 10.4 Same LoRAs in our other runtimes

- **ComfyUI GGUF on MPS (Track A):** loads the ComfyUI-format files (lightx2v `*_comfyui_bf16`, drbaph resizes,
  alibaba-pai Acc via ComfyUI repacks).
  - Pruned GGUF bases need pruned LoRA variants or `H3AdaLNLoRAFix strip` (Bambushu).
  - `int8_convrot` bases have no MPS LoRA patch path (OOM), so use GGUF whenever a LoRA is used.
  - Works with `MiniMaxH3FunControlNetApply` and Ref2VA references in principle: the official ControlNet template
    has an optional 4-step LoRA [verified earlier: template JSON]. The "barely applied" warning matters most there.
- **vpipe (Track B):** runtime LoRA (ai-toolkit/Comfy/Civitai layouts, FP8) [verified earlier: vpipe README].
- **h3.c:** upstream folds only (PR #14). neokree applies runtime LoRA on the streaming path; neysay `--lora` ×8
  (not with `--ssd-streaming`); h3c-app stacks ≤8.
- **Draw Things:** any fused-Comfy or diffusers-PEFT H3 LoRA. Not HyperFlow, and not pruned-base-only variants
  [inference].

### 10.5 Recommendation [inference]

- **Previz and drafts:** lightx2v **FL2V 8-step v1.0 768p** for FL2VA. For Ref2VA, alibaba-pai **Ref2VA Acc 8-step**
  or lightx2v **Ref2V 8-step v1.0 768p**, A/B'd once for identity. Use 8 steps at shift 6/3 (lightx2v) and the
  drbaph rank-20 resize where memory is tight.
- **20 → 8 steps** = 2.5× fewer DiT passes. With fixed costs (text encoding, AdaLN stage, VAE decode ≈10-15 %) and
  +8 % LoRA overhead, expect **≈50-55 % less wall time**:
  - Track A ≈ 3.5-4.5 nights → **≈1.7-2.2 nights** per pass;
  - Draw Things 832×512 ≈ 1.5-2.5 → ≈0.8-1.3 nights.
- **In Draw Things:**
  - use the lightx2v **FL2V** 8-step file even for drafts, not the Ref2V LoRA ("smudges, grainy" faces in DT);
  - import at network scale **0.125** with the ComfyUI-layout file;
  - avoid TaoMate 3-step for dance shots ("limits the expressiveness of the motion");
  - avoid any 4-step combination (mosaic).
- **Finals:** no speed LoRA, 20 steps or more (Draw Things recommends 50; test 20/30/50 on N16). Never 4-step with
  Ref2VA identity refs or Fun ControlNet.
- Use previz LoRAs only for layout, timing and prompt checks, never to judge identity or skin.

---

## 11. Other roles for Draw Things in our pipeline (Q9)

| Task | Models in DT (version added) | Fit for us |
|---|---|---|
| **Photoreal look plates / keyframes from Blender stills** | FLUX.2 Klein 4B/9B (1.20260120.0), **Klein 9B KV** (1.20260314.0), Qwen Image Edit 2511 (1.20251223.0), Qwen Image 2.1 + LoRAs + 4-bit S (26.0924.0), FLUX.2 dev, Z Image, Krea 2 | **Best use.** Int8/NA kernels; no CLI needed (GUI, or gRPC once the noise bug is fixed). Our existing mflux route (`MAC_RUNTIMES.md` §7) remains the scriptable fallback. Speeds below. |
| **Character sheets** (four ages, Hai) | Qwen Image Edit 2511 multi-reference moodboard, FLUX.2 Klein edit, LoRA training for Klein/Qwen/Z Image (but not H3) | Good. Train a Klein identity LoRA in-app for consistent sheets [inference]. Bug: multi-image moodboard edits with Qwen Edit 2509 revert to the source at the last step (#137). |
| Upscaling | SeedVR2 3B/7B (1-step restoration, 1.20260430.0), Real-ESRGAN, UltraSharp, Remacri; LTX-2.3 ×2 spatial upscaler | Draw Things has **no video input**, so SeedVR2 runs on single frames here, which means shimmer on video [inference]. For H3 clips use the plan in H3_RUNTIME_REPORT §2. |
| Face restoration | per-image restorers in the app | Same per-frame shimmer issue; skip for video |
| Wan / LTX with control | VACE (Wan 2.1) as subject reference / limited outpainting only; LTX-2.3 without IC-LoRA (#86) | No control-video route for any model in DT |
| 8-bit H3 reference for Track A | q8p/i8x FL2VA/Ref2VA in the GUI | Useful A/B for identity: does GGUF Q4/Q5 lose the face that 8-bit keeps? |

**Speeds for image models** [reported unless tagged]:
- **Klein 9B / Z Image:** "9 to 10s" on a maxed M5 Max (liuliu, rd/1tf07qa, 05-16). Klein 4B ≈10 s and 9B ≈15 s at
  1024² on an M5 Max 128 GB (note.com/tamilab/n/n89032ac3645d, 07-12).
  - M6 12-core ≈ ×3.3 [inference]: **Klein 9B ≈ 30-50 s per 1024² edit.**
- **Qwen Image 2.1:**
  - M5 Max: 90-120 s for a large image at 20 steps (rd/1wrlxqc).
  - M4 Max: ≈7 min per edit, "5-6 times slower than Flux.2 Klein 9B" (same thread).
  - M4 Pro 24 GB at 512²: 35.7 / 50.1 / 64.9 s for 20 / 30 / 40 steps; 4-bit S no faster than 8-bit S
    [verified: https://youtube.com/watch?v=ixymcf3LFEU , 09-30].
- **Qwen Image Edit 2511 on M5/M6:** no numbers found.

---

## 12. Role recommendation [inference]

1. **Install the app (free, App Store, "Local Only" tier, no sign-in) for image work now.** Use it for FLUX.2 Klein
   9B KV / Qwen Edit 2511 look plates and the age sheets, through the GUI.
2. **Night-0 H3 check in the GUI.** N16 Ref2VA at 1024×576×73:
   - q8p vs i8x, MQA on/off, 20 vs 50 steps;
   - record the peak footprint and s/step.

   That gives the first real M6 H3 numbers from any engine and an 8-bit identity reference for Track A.
3. **Optional Track C**, only for shots whose structure the first/last frame can carry: static holds, push-ins,
   singing close-ups with little body motion.
   - FL2VA with Track-A- or FLUX-restyled first and last frames;
   - Ref2VA with sheets for identity.

   Drive it through the GUI gRPC server. Restart the app every 2-3 shots, because users report the 4th consecutive
   generation fails. Do not plan on the CLI until #124/#132 are fixed and an M6 run produces a real image.
4. **Keep Track A then B as the film route.** Draw Things gives no frame-locked structure and no `<Video 1>`.
5. Watch for:
   - an app release after 26.0924.0;
   - a ccv `setLanguageVersion` fix plus an M5 noise fix (#124);
   - any H3 reference-video or ControlNet commit in `MiniMaxH3.swift`, `ControlModel.swift` or `LocalImageGenerator.swift`.

---

## 13. Gaps (not verified)

- No H3 run on an M6 (any engine); no Draw Things H3 run on ≤32 GB at 768p.
- Audio references in the GUI: officially absent (liuliu, 09-13). The CLI has them; gRPC is bugged. Irrelevant for
  us, since we discard H3 audio and lip sync comes later.
- Draw Things H3 quality vs BF16 or other engines, and the quality cost of MQA, Sol, i8x and i4x.
- Whether the M5 CLI noise bug also hits the GUI on M6, and whether the GUI on macOS 27 has its own issues
  (#130's macOS 27 M4 Max report was model-specific).
- Whether alibaba-pai Acc, larryvrh v4 and the PDMD LoRAs import cleanly into DT (layouts suggest yes).
- Draw Things' Moodboard image handling in the GUI (whether it center-crops like the CLI).
- Any Sol Attention or 4-bit S timing, memory or quality data (none published; liuliu: Sol "would lower the quality
  (hard to describe)").
- The cause of the "4th generation fails" leak, and whether it hits the gRPC server too.

## 14. Sources (read 2026-10-05)

- Release notes: https://drawthings.ai/downloads/ ; App Store via https://itunes.apple.com/lookup?bundleId=com.liuliu.draw-things ;
  https://github.com/drawthingsai/draw-things-community/releases (v26.0928.0) ; https://formulae.brew.sh/api/formula/draw-things-cli.json
- Blog: https://releases.drawthings.ai/p/metal-quantized-attention-pulling (2026-04-01) ;
  https://releases.drawthings.ai/p/draw-things-cli-local-media-generation (2026-03-25) ;
  https://releases.drawthings.ai/p/metal-flashattention-v25-w-neural (2025-11-10) ; archive API
- Source, draw-things-community @ e51089d:
  - Libraries/SwiftDiffusion/Sources/Models/MiniMaxH3.swift
  - Libraries/SwiftDiffusion/Sources/ControlModel.swift
  - Libraries/SwiftDiffusion/Sources/UNetFixedEncoder.swift
  - Libraries/SwiftDiffusion/Sources/Models/UNetProtocol.swift
  - Libraries/LocalImageGenerator/Sources/{LocalImageGenerator,ModelPreloader}.swift
  - Libraries/DataModels/Sources/DeviceCapability.swift
  - Libraries/ModelZoo/Sources/{ModelZoo,LoRAZoo,ControlNetZoo,ComputeUnits}.swift
  - Libraries/ModelOp/Sources/{LoRAImporter,ControlNetImporter,ModelImporter}.swift
  - Libraries/ModelOp/Tests/MiniMaxH3LoRATests.swift
  - Apps/DrawThingsCLI/DrawThingsCLI.swift
  - .agents/skills/use-drawthings-cli/SKILL.md
  - Libraries/GRPC/Models/Sources/imageService/imageService.proto
  - Libraries/Scripting/Sources/SharedScript.swift
  - commits f3a1e12, d4009bc, 174bc84, 62fda73, 846bc87, 6bdfff0
- https://github.com/drawthingsai/community-models (models/minimax-h3-*, configs/minimax-h3-*, utils/models_json.py, commit 3582140)
- https://github.com/liuliu/ccv lib/nnc/mfa/ccv_nnc_mfa.cpp (NA gating), commits to 2026-09-28
- Issues: https://github.com/drawthingsai/draw-things-community/issues/ 87, 121, 122, 124, 127, 129, 130, 131, 132, 134, 135, 137
- HF API: drawthingsai/MiniMax-H3; static.libnnc.org HEAD; lightx2v/Minimax-h3-Turbo + https://github.com/ModelTC/Minimax-H3-Turbo ;
  larryvrh/MiniMax-H3-Turbo-Lora ; drbaph/MiniMax-H3-Turbo-Lora-ComfyUI ; alibaba-pai/MiniMax-H3-Acc-LoRAs ;
  videorebirth/hyperflow ; FastVideo/FastVideo-FastH3-4-step-Preview-v1-LoRA, -8-Step-V2, -Comfy ;
  Iwannapose/minimax_h3_pdmd_4nfe_comfyui ; TaoLiveAIGC/TaoMate-H3 ; OpenVDN/vdn-minimax-h3 ;
  Beidouqixing/minimax-h3-4step-lora-flashgen ; Viggle/Viggle-Animate ; fal/MiniMax-H3-Realism-People-LoRA ;
  akatz-ai/MiniMax-H3-Character-Swap-LoRA ; LiseTY/Minimax-H3-ref2v_Anime_2_Realism ; WarmBloodAban/Minimax-h3_Singularity
- https://jo-nike.github.io/h3-turbo-eval/ (via WebFetch summary)
- Community (§9, swept by a sub-agent, primary pages read):
  - YouTube P2Pnw9csiE4, Y83g9eMnxWo, qv6IQRGkqsQ, ifRIVxK4DJY, ixymcf3LFEU;
  - X: drawthingsapp 2098562413239095349, 2099511868935254079, 2101302551803248690, 2103646059838976138;
    liuliu 2098612643443658917, 2100622329005113596; Webbieotw 2098711887458214130, 2103794392016572450;
  - Reddit r/drawthingsapp 1weupxg, 1webrls, 1wdyqki, 1wf03y2, 1wiri1i, 1wf34vb, 1wkb4jh, 1whm4cf, 1wnlms9,
    1wnv3uc, 1wrjgu5, 1wqvn0q, 1wjqg1q, 1wux6fe, 1wo128s, 1wpgcwc, 1woz6xy, 1wrlxqc, 1ws56or, 1tf07qa;
  - r/StableDiffusion 1wmqqnj, 1wqov5t, 1vsfi06;
  - note.com/drawthingsguide/n/na5e373dcda3b, note.com/tamilab/n/n89032ac3645d, note.com/tamilab/n/nc35fa7e5067e
- Wiki: https://wiki.drawthings.ai (no H3 page; searches empty)
