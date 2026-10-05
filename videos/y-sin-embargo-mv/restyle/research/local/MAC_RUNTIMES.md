# Running video diffusion locally on this Mac (M6 Mac mini, 32 GB): runtimes, speed, memory

Research date: 2026-10-05. Read-only: nothing was downloaded, installed or signed into.
Scope: how and how fast open-weight video models run on this machine for the "Y sin embargo" restyle
(Blender render to photoreal, with structure control). Which models exist is covered in the sibling notes
(`../MODELS_2026-10-04.md` and the other agents' files).

Tags: **[verified: URL]** = read today on the primary source (repo README/docs, release notes, issue text).
**[reported: URL]** = a third party's own measurement or claim, not reproduced here.
**[measured-local]** = read on this Mac today with a read-only command.
**[inference]** = my estimate; the assumptions are stated next to it.
Dates are the source's date. Reddit could not be read (HTTP 403 "blocked by network security" from the
headless browser, JSON API also blocked), so community data comes from GitHub issues, project docs, blogs
and X posts quoted in search results.

---

## 0. Answer in brief

- **Best control-guided runtime on this Mac: `dgrauet/ltx-2-mlx` running LTX-2.3 22B with the official
  Union Control IC-LoRA (depth / canny / pose video), q8 weights with `--low-ram` block streaming, plus a
  first-frame anchor (`--image restyled_frame0.png 0 1.0`).** It is the only control-video path with a
  reported working run on a 32 GB Mac: 1280×704, 97 frames in about 15 min on an M2 Pro 32 GB
  [verified: https://github.com/dgrauet/ltx-2-mlx/blob/main/docs/PIPELINES.md]. Phosphene (a GUI/HTTP
  front end over the same kind of MLX port) exposes the same IC-LoRA as "Motion Control" on its Q4 tier.
- **Second route (weaker structure lock): MiniMax H3-Base on MLX**, first/last frame or Ref2VA, Turbo
  4-step, 4-bit core (yshenaw ComfyUI-MiniMax-H3-MLX-SolAttn) or antirez `h3.c` with SSD streaming. The
  INT8 (~21 GB) DiT does not fit resident on 32 GB (measured 32.2 GB process footprint on its author's
  machine); 4-bit core does (24.7 GB). Dense control (H3 Fun ControlNet-Union) has only an experimental
  MLX route.
- **Avoid for now on this Mac:** ComfyUI on PyTorch MPS for Wan VACE / Fun Control and for H3 video
  guides (several open silent-corruption bugs, H3 multi-frame guide ignored on MPS), and Draw Things for
  control (it has no video control inputs at all). Draw Things is still the fastest polished app for
  image edits and plain image-to-video.
- **Realistic speed [inference, assumptions in section 5]:** LTX-2.3 IC-LoRA at 1280×704 costs about
  75-110 s of compute per second of output on the M6, so the whole film with handles (62 shots, about
  259 s on LTX's frame grid) takes 5.4-7.9 h: **about one full pass of all 62 shots per 10-hour night
  (≈245-360 s of finished 720p video per night after a 25 % derate)**; about two passes at 960×544.
  Wan 14B + VACE through ComfyUI MPS would manage only ≈75-120 s of 480p video per night.
- **Memory ceiling:** the GPU may wire **26.8 GB** on this machine by default (MLX
  `max_recommended_working_set_size` 26,800,603,136 B; largest single Metal buffer 20.1 GB)
  [measured-local]. Real budget for one model process is about 24-26 GB with other apps closed. Raising
  `iogpu.wired_limit_mb` (sudo) buys at most 1-2 GB safely; block streaming is the better lever.

---

## 1. This machine (measured-local, 2026-10-05)

| Item | Value |
|---|---|
| Model | Mac mini, `Mac18,5` (fan-cooled desktop, not a MacBook Air) |
| Chip | Apple M6: CPU 12 cores (2 Super + 4 Performance + 6 Efficiency), GPU 12 cores, Metal 4; MLX architecture string `applegpu_g18g` |
| Memory | 32 GB (34,359,738,368 B) |
| GPU working set | `max_recommended_working_set_size` 26,800,603,136 B (24.96 GiB); `max_buffer_length` 20,100,448,256 B; torch 2.8 MPS `recommended_max_memory` 24.96 GiB |
| `iogpu.wired_limit_mb` | 0 (= default derived from RAM); `/etc/sysctl.conf` does not exist |
| OS | macOS 27.0 (26A428) |
| Power | `pmset`: sleep 0, displaysleep 0, disksleep 0, powernap 0, lowpowermode 0; no thermal or performance warning recorded |
| Swap at check time | 3.98 GB used of 5.12 GB, ~0.34 GB free pages: other apps were holding memory. Close them before an overnight run |
| Disk | 182 GB free on `/` |
| mflux | 0.9.6 (2025-07-20) in `~/.venvs/mflux` with **mlx 0.26.1**, which predates MLX Neural Accelerator support (mlx 0.30.0). PyPI today: mflux 0.21.0 (2026-10-03), mlx 0.32.3 (2026-09-29) |
| `.venv-mv` | torch 2.8, MPS available (leave it alone; every runtime below goes in its own uv env) |

The same machine model (M6 Mac mini 32 GB, macOS 26A428) is in a public benchmark thread: MLX 0.32.3
reports the NAX gate met, the wheel ships 6,322 `_nax` kernels, `max_recommended_working_set_size` 26.8 GB,
and a 10-minute sustained MLX run showed no throttling and no swap
[reported: https://github.com/HiQS-Labs/HiQS-AI-Resolve-Catalog/issues/5, 2026-09-28/29].

---

## 2. Runtimes on Apple Silicon (question 1)

### 2.1 Control support at a glance (October 2026)

| Runtime | Video models | Dense control video (depth/pose/edges) | First/last frame | Video-to-video | Fits 32 GB? | Evidence of real Mac runs |
|---|---|---|---|---|---|---|
| **ltx-2-mlx** (dgrauet, MLX, ★125, pushed 2026-10-04) | LTX-2.3 22B, LTX-2.5 | **Yes: `ic-lora` with Lightricks LTX-2.3 Union Control (canny/depth/pose) and Motion-Track; 2.3 packs only** | Yes (`--image` repeatable, `keyframe`) | retake/extend; IC-LoRA | Yes, q8 `--low-ram` (validated on M2 Pro 32 GB) | Many timed runs in docs (M2 Pro 32 GB, M1 Max 64 GB) |
| **Phosphene** (MLX app, ★246, v4.17.4) | LTX-2.5 (+2.3 for training), H3 | Yes: "Motion Control" = LTX-2.3 Union IC-LoRA on the Q4 distilled checkpoint; reads raw RGB or a depth/pose clip you bring | Only at ≥48 GB (FFLF hidden below) | Motion Control | LTX Q4 "Compact" tier only; **H3 needs 36 GB+** | M4 Max 64 GB timings |
| **yshenaw ComfyUI-MiniMax-H3-MLX-SolAttn** | H3 | No | I2V | No | **Yes, 4-bit core profile (24.7 GB footprint)** | M3 Ultra measurements; 32 GB is the "supported creator default" |
| **antirez h3.c** (native Metal, ★2,817) | H3 (BF16 checkpoint) | No | FL2VA | Ref2VA image/video/audio references | With `--ssd-streaming` (2.0-2.1 GiB DiT resident) | M3 Max / M5 Max measurements |
| **WeeTodd Studio** (Swift/MLX + ComfyUI nodes, ★13) | H3, LTX 2.5 (and Draw Things bridge) | LTX 2.5 Union depth/pose workflows; **experimental** H3 Fun ControlNet-Union (canny/depth/HED/MLSD/pose) | Yes | Yes | Peaks 4-12 GB in its logs | "Qualification observations, not benchmarks" |
| **lpalbou/mlx-gen** (MLX, ★34) | Wan2.2 5B/A14B, Wan2.1-VACE-1.3B, H3 | VACE-1.3B: reference images + mask only (no depth/pose) | I2V | Wan A14B SDEdit v2v (plain/masked) | A14B needs ~28 GiB MLX peak (no); VACE-1.3B 81f needs 31.7 GiB (no) | M5 Max 128 GB measurements |
| **Blaizzy/mlx-video** (MLX, ★306, last push 2026-05-13) | LTX-2/2.3, Wan2.1/2.2 | No | I2V | No | 5B yes; A14B tight | Open M5 bugs (below) |
| **ComfyUI** v0.38.0 (2026-09-29) on **PyTorch MPS** | Wan 2.1/2.2 (+VACE, Fun Control), LTX-2.x (+IC-LoRA), H3 (+AddGuide, Fun Control via custom nodes) | In principle all of them | Yes | Yes | With GGUF/int8 and offload | Several reports, many with silent corruption (2.3) |
| **Draw Things** v26.0924.0 (2026-09-25) | Hunyuan, Wan 2.1 (+VACE), Wan 2.2 5B/A14B, LTX-2, LTX-2.3, MiniMax H3 | **No** (no IC-LoRA, depth, pose, edges; VACE = reference subjects + limited outpainting only) | H3 FL2VA only (first video model with FFLF in DT); not LTX | **No video input** | Yes (on-demand weight loading, SpinQuant 4-bit S for H3) | M5 Max LTX-2.3 5 s in 121 s |
| **mflux** 0.21.0 | none (images only, despite the "video" in its description) | n/a | n/a | n/a | n/a | n/a |
| **diffusers on MPS** | Wan (incl. VACE pipeline), LTX | via pipelines | yes | yes | bf16 14B does not fit; no fp8 on MPS | Only used as a reference by other projects (mflux Qwen 2.1: ~85 s on M5 Max) |
| Apple STARFlow-V (`apple/ml-starflow`) | research normalizing-flow T2V | No | No | No | n/a | Research only, not a restyle tool |

Sources: ltx-2-mlx README and docs [verified: https://github.com/dgrauet/ltx-2-mlx,
https://github.com/dgrauet/ltx-2-mlx/blob/main/docs/PIPELINES.md]; Phosphene README
[verified: https://github.com/mrbizarro/Phosphene]; yshenaw README
[verified: https://github.com/yshenaw/ComfyUI-MiniMax-H3-MLX-SolAttn]; h3.c README
[verified: https://github.com/antirez/h3.c]; WeeTodd README [verified: https://github.com/wee-todd/WeeTodd-Studio];
MLX-Gen README and Wan doc [verified: https://github.com/lpalbou/mlx-gen,
https://github.com/lpalbou/mlx-gen/blob/main/docs/wan-video.md]; mlx-video README
[verified: https://github.com/Blaizzy/mlx-video]; mflux README [verified: https://github.com/mflux-community/mflux];
Draw Things release notes [verified: https://drawthings.ai/downloads/] and wiki LTX-2 page ("not currently
available: IC-LoRAs, depth maps, pose guides, edge detection, FFLF")
[verified: https://wiki.drawthings.ai/wiki/LTX-2]; Draw Things H3 FL2VA/Ref2VA notes
[reported: https://x.com/drawthingsapp/status/2099511868935254079, via search snippet];
STARFlow-V [verified: https://machinelearning.apple.com/research/starflow-v-video-modeling].

### 2.2 MLX-native video projects (the best fit for an M6)

- **ltx-2-mlx** (dgrauet). Pipelines: `generate --distilled/--two-stage/--two-stages-hq/--one-stage/--dfr`,
  `keyframe`, `ic-lora`, `hdr-ic-lora`, `a2v`, `retake`, `extend`, `lipdub`. `ic-lora` is tier **Stable**, on
  **2.3 packs only** ("No official 2.5 task IC-LoRAs exist yet"). Topologies: default half-res generation then
  a control-blind refine; `--single-stage` "tracks the control most tightly"; `--upsample-only` for drafts.
  `--low-ram` streams transformer blocks from mmap'd safetensors: "Cuts transformer peak Metal memory by about
  75%, at roughly 5% more time per step. Targets 16 GB Macs at q8 and 32 GB Macs at bf16." Frame grid 8k+1.
  Packs: LTX-2.3 bf16 ~42 GB, q8 ~26 GB, q4 ~12 GB; LTX-2.5 q8 ~75 GB (holds dev + distilled + Gemma 4).
  `LTX2_COMPUTE_DTYPE=float16` cut an M1 Max 2.5 q8 576×1024×241 distilled I2V from 701 s to 563 s.
  Requirements list M1-M4; no M5/M6 report found in its issues [unverified for M6]. Open issue: Q4 distilled
  gives a mosaic on M2/M3 GPUs, clean on M4 Max (#40).
  [verified: https://github.com/dgrauet/ltx-2-mlx/blob/main/docs/PIPELINES.md,
  https://github.com/dgrauet/ltx-2-mlx/blob/main/CLAUDE.md]
- **Phosphene**: Pinokio app over the same LTX MLX stack plus H3. "Under 48 GB of unified memory, the panel
  exposes only ... text-to-video, image-to-video, and the Image tab"; Motion Control (Union IC-LoRA) runs on
  the Q4 distilled checkpoint so it is available; "standard 1280×704 generation peaks at roughly 22 GiB".
  Lightricks has published only one LTX-2.5 IC-LoRA (pixel upscaler), so on 2.5 "Motion Control still
  transfers the motion but loses most of the prompt's grip". HTTP API for overnight batch queues.
  [verified: https://github.com/mrbizarro/Phosphene]
- **H3 on MLX**: yshenaw (ComfyUI node + scripts). Memory tiers: 24 GB experimental, **32 GB = "Core4-pruned"
  (4-bit core + pruned 16-bit AdaLN, 11.33 GB DiT)**, 48 GB = Core8 (21.35 GB), 64 GB = attention16+MLP8.
  Turbo4 (4-step LoRA) is the recommended path; first render at 864×480, 5 s.
  [verified: https://github.com/yshenaw/ComfyUI-MiniMax-H3-MLX-SolAttn]
- **h3.c** (antirez): native Metal, BF16 checkpoint, T2V/FL2VA/Ref2VA with image, video and audio references.
  `--ssd-streaming` keeps two DiT blocks in memory: DiT storage 36.5 GiB → 2.0-2.1 GiB; forward time
  2.49 vs 1.35 s at 512² (+84 %), 2.68 vs 2.14 s at 864×480 (+26 %) on M5 Max, byte-identical output.
  [verified: https://github.com/antirez/h3.c]
- **Wan on MLX**: mlx-video (T2V/I2V/LoRA, no VACE) and MLX-Gen (A14B SDEdit v2v; VACE-1.3B reference+mask).
  Known problems: Wan2.2 A14B diagonal cross-hatch on **M5 Max** with mlx 0.32.0 (#44, open), quantized A14B +
  CFG + 81 frames gives black video (#40, open), umt5 load trips the GPU watchdog on 24 GB (#54, fix posted).
  MLX-Gen: since 2026-06-12 "Wan q8 packages dequantize all transformer-block linears to BF16 at load", so A14B
  runtime memory is the BF16 figure (27.7 GiB MLX peak even at 384×224×33).
  [verified: https://github.com/Blaizzy/mlx-video/issues/44, /issues/40, /issues/54;
  https://github.com/lpalbou/mlx-gen]
- Small WIP ports: `xocialize/vace-mlx-swift` (VACE-1.3B t2v only, "i2v/ref/inpaint/control deferred"),
  `xocialize/phantom-wan-mlx`. Not usable for control yet [verified: GitHub repo descriptions].

### 2.3 ComfyUI on PyTorch MPS (status October 2026)

What runs: ComfyUI core supports Wan, LTX-2.x and MiniMax H3 templates on MPS, and people complete renders.
What breaks (all open unless noted; all on macOS 26.x/27.0):

| Problem | Effect | Workaround | Source |
|---|---|---|---|
| `uni_pc` coefficient recurrence in float32; MPS `expm1` imprecise (b3 = 55 instead of 0.25) | Wan 2.2 clips "blown out and smeared"; frame 0 fine, later frames melt | Use `euler` (clean on M5 Pro at 1280×704×121, cfg 5); or the float64-on-CPU patch | [verified: https://github.com/Comfy-Org/ComfyUI/issues/16573, /15921] |
| "Silicon-dependent" Wan corruption (M4 Pro/M4 Max corrupt, M3 Pro clean) | Progressive melt at ≥3-7 latent frames | All reports used `uni_pc`; likely the same bug as above [inference] | [verified: /issues/15793, /16644, /15010] |
| Attention matrices past 2³¹-2³² elements | Silent corruption, no error | Keep sub-quadratic or split attention; avoid plain SDPA on long sequences, or use mtlflashattn (AppleSilicon-FP8 node). PyTorch SDPA bug still reproduces on macOS 27.0.1 / M5 Max | [verified: /issues/14837; https://github.com/pytorch/pytorch/issues/179352] |
| `torch.baddbmm(beta=0)` not honoured on MPS; bf16 not in macOS upcast map | LTX-2.x random all-NaN → black video (19 of 26 runs on M5 Max) | `--use-split-cross-attention` fixes LTX 2.5 black video; or patch `empty→zeros` | [verified: /issues/15804, /15818] |
| fp8 weights | `Float8_e4m3fn` cast/linear errors; "Undefined type Float8_e4m3fn" | Use bf16/GGUF/int8, or the ComfyUI-AppleSilicon-FP8 node | [verified: /issues/16107, /13200, /11626] |
| int8 `_int_mm` | H3 int8_convrot crashes (fixed by PR #16286, closed 2026-09-12); `_int_mm` exists for MPS since 2026-08-14 but ComfyUI still disables it | update ComfyUI | [verified: /issues/16284, /16458] |
| MiniMaxH3AddGuide / video img2img inject on MPS | **Multi-frame video guide silently ignored** (works on CUDA): H3 v2v/structure guide unusable on Mac in ComfyUI | none yet | [verified: /issues/16673, 2026-09-30] |
| WanVAE encode | "MPSGraph does not support tensor dims larger than INT_MAX" | tile | [verified: /issues/11628] |
| Qwen-Image-2.1 VAE encode on MPS | 6.6 dB round trip: every image-edit workflow silently corrupted | use mflux or Draw Things for Qwen 2.1 edits | [verified: /issues/16433] |
| comfy-aimdo (dynamic VRAM) | "unsupported operating system: Darwin" | n/a | [verified: log in /issues/15967] |
| ComfyUI Desktop 1.0.28 | system-wide WindowServer colour corruption until logout | run the Python install instead of Desktop | [verified: /issues/14763] |

Helpers: **ComfyUI-AppleSilicon-FP8** (★139, pushed 2026-09-23) patches MPS so fp8/int8/NVFP4 models load
(bit-exact LUT decode), backs SDPA with Metal flash attention (`mtlflashattn`, "3-4× faster than fused SDPA at
length"), fuses RMSNorm/RoPE, neutralizes WanVideoWrapper block swap, and on **M5+ with macOS 26/27 and
`ninja`** builds int8 W8A8 and fp8-native matmul kernels on the Neural Accelerators (~1.85× int8, ~24 % faster
Krea2 end to end) plus conv3d as im2col + matmul2d (~2.7×). Its gate parses `machdep.cpu.brand_string` for
"M5 or newer" and lets unknown chips through, then self-tests each kernel; M6 is not mentioned [unverified].
[verified: https://github.com/pawel-mazurkiewicz/ComfyUI-AppleSilicon-FP8]
**ComfyUI-GGUF** (city96, last push 2026-01-12) works on MPS but dequantizes per layer; on H3 a Q8_0 GGUF DiT ran
124.5 s/it on an M5 Max versus 21.9 s/it on a CUDA cloud GPU in the same issue [verified: /issues/16673].
Working LTX launch flags reported on M5 Max 128 GB: `--fp32-vae` (never `--bf16-vae`, breaks the LTX audio VAE),
`--use-split-cross-attention`, `PYTORCH_ENABLE_MPS_FALLBACK=1`, `PYTORCH_MPS_HIGH_WATERMARK_RATIO=0.0`; LTX-2.3
bf16 checkpoint instead of fp8 [reported: https://github.com/BlackMixture/Mix-Studio/issues/28, 2026-07-31].
`--force-fp16` is a bad idea for Wan on MPS: fp16 "additionally overflows: solarized frames" [verified: /issues/15793].
Wan2GP on MPS crashes at step 1 with "commit an already committed command buffer" (M1 Pro 32 GB, LTX-2 and
Wan 2.2) [verified: https://github.com/deepbeepmeep/Wan2GP/issues/2014].

### 2.4 Draw Things

Video support by release [verified: https://drawthings.ai/downloads/]: Hunyuan (2025-02), Wan 2.1 1.3B/14B
T2V/I2V (2025-03), TeaCache, **VACE for Wan 2.1 "reference subjects ... and limited outpainting"** (1.20250616.0),
CausVid/Self-Forcing LoRAs, Wan 2.2 14B (1.20250731.0) and 5B (1.20251014.0), LTX-2 with audio (1.20260228.0),
LTX-2.3 22B (1.20260314.0), LTX-2.3 distilled 1.1 (1.20260418.1), **MiniMax H3 incl. LoRAs and TeaCache
(26.0910.1, 2026-09-11)**, Sol Attention for H3 and a SpinQuant 4-bit S variant "for lower RAM usage" (26.0924.0,
2026-09-25). HF repo `drawthingsai/MiniMax-H3`: FL2VA/Ref2VA DiT i6x 27.3-30.4 GB, i8x 34.4 GB, q6p 30.2 GB, q8p
35.0 GB, Qwen3-VL-32B (50 layers) i8x 26.6 GB, VAE f16 5.5 GB [verified: https://huggingface.co/drawthingsai/MiniMax-H3].
No Wan Fun Control, no Wan Animate, no LTX IC-LoRA, no video input. It does have scripting and an API server /
Bridge Mode, so batches are possible. Use it for keyframe edits and image-to-video, not for control.

---

## 3. Neural Accelerators in the M5/M6 GPU (question 2)

| Stack | Uses the GPU Neural Accelerators? | Evidence |
|---|---|---|
| **MLX** | **Yes, since mlx 0.30.0 (2025-11-19), on macOS ≥ 26.2 and GPU gen ≥ 17.** M6 is gen 18 (`applegpu_g18g`), so the gate passes. Matmul (incl. quantized qmm), and since 0.32 also small-kD conv3d via Winograd on NAX | MLX release notes [verified: https://github.com/ml-explore/mlx/releases]; gate logic and 6,322 `_nax` kernels in the M6 wheel [reported: HiQS #5]; conv3d path [verified: https://github.com/ml-explore/mlx/issues/4595] |
| | Measured on this Mac model: MLX prefill 4.1-4.8× an M4 Pro (16-core, no NA) with 12 vs 16 GPU cores, decode at parity. Confound: the M4 Pro was in Low Power Mode | [reported: https://github.com/HiQS-Labs/HiQS-AI-Resolve-Catalog/issues/5, 2026-09-29] |
| | Apple: FLUX-dev-4bit 1024² "more than 3.8x faster on a M5 than ... M4" | [verified: https://machinelearning.apple.com/research/exploring-llms-mlx-m5, 2025-11-19] |
| **PyTorch MPS** | **Partly.** MPSGraph "adequately implements Neural Accelerators support" (Draw Things used it for 3.5× M5 vs M4); a 4.5B bf16 transformer ran 2-2.5× faster on an M5 Pro (20-core) than an M4 Max (40-core) in both MLX and MPS, while fp32 did not speed up. Stock MPS conv3d does not use the tensor units. No fp8 at all | [reported: https://releases.drawthings.ai/p/metal-flashattention-v25-w-neural; https://github.com/rkinas/basal/issues/7, 2026-10-02; AppleSilicon-FP8 README] |
| **Draw Things** | **Yes**: Metal FlashAttention v2.5 with NA for matmul, attention and segmented matmul (MoE) since 1.20251107.1, BF16 since 1.20251117.1, "8-bit S" quant for M5 (1.20260330.0), ANE+NAX hybrid mode for M5 (1.20260418.1). M5 iPad vs M4 iPad: 3.6-5.5× raw, 3.3-4.6× end to end; VAE 3D conv not yet optimized (~180 s of a 6-step iPad video run) | [verified: release notes; reported: MFA v2.5 post, 2025-11-10] |
| **This Mac's mflux** | **No**: mlx 0.26.1 in `~/.venvs/mflux` predates NA support | [measured-local] |

Hardware: about 1,024 FP16 matrix FLOP per GPU core per cycle; ~70 TFLOPS estimated for a 40-core M5 Max; BF16
support unclear on first-gen units [reported: https://tzakharko.github.io/apple-neural-accelerators-benchmark/,
2025-10-15]. For 12 M6 cores that is roughly 18-20 TFLOPS FP16 [inference, assumes M6 cores match M5 cores and
~1.5 GHz]; the HiQS 8B prefill numbers (~1,100-1,170 tok/s ≈ 2 × 8.2 GFLOP × tok/s ≈ 18-19 TFLOPS) agree.
Precision caveat: on NAX, MLX 0.32 runs fp32 matmul as TF32 by default and small-kD conv3d lost precision
(rel. L2 6.4e-3); `MLX_ENABLE_TF32=0` restores it at a large fp32 speed cost (open, 2026-09-29) [verified: mlx#4595].

---

## 4. Real benchmark data points (question 3)

Sorted by family. "Clip s" is the output length.

### LTX

| # | Machine | Runtime / setup | Job | Time | Peak memory | Tag, date |
|---|---|---|---|---|---|---|
| L1 | M2 Pro 32 GB | ltx-2-mlx, LTX-2.3 q8 `--low-ram`, **ic-lora Union Control** | 1280×704, 97 f (4.0 s) | **≈15 min** | n/a | [verified: PIPELINES.md, repo pushed 2026-10-04] |
| L2 | M2 Pro 32 GB | ltx-2-mlx two-stage q8 | 704×480, 97 f | 1,374 s (942 s with TeaCache) | n/a | [verified: same] |
| L3 | M2 Pro 32 GB | two-stages-hq, `--low-ram` | 704×480, 97 f | q8 44:38, bf16 49:38 | n/a | [verified: CLAUDE.md] |
| L4 | M2 Pro 32 GB | one-stage q8 `--low-ram` | 704×480, 33 f | 2:31 | n/a | [verified] |
| L5 | M2 Pro 32 GB | LTX-2.5 q8 `--dfr` `--low-ram` | 768×512, 49 f | 277 s | 14.0 GB Metal, 10.8 GB RSS | [verified] |
| L6 | M1 Max 64 GB | LTX-2.5 q8 distilled I2V | 576×1024, 241 f | 701 s (563 s with float16 compute) | n/a | [verified] |
| L7 | M5 Max 40c | Draw Things, LTX-2.3 22B distilled, defaults | 5 s | **121 s** (M3 Ultra 80c: 206 s) | n/a | [reported: https://x.com/ivanfioravanti/status/2033907708617699328, ~2026-03] |
| L8 | M5 Max 128 GB | ComfyUI MPS, LTX-2.3 bf16 + audio | 2 s @640² draft / 2 s @1280² two-stage / 8 s @1280² | 87 s / ~4 min warm (8 min cold) / ~24 min | n/a | [reported: Mix-Studio#28, 2026-07-31] |
| L9 | M4 Max 64 GB | Phosphene, LTX-2.5 | 7 s at 1024×576 → 1280×720 | ~6 min | ~22 GiB at 1280×704 | [reported: Phosphene README] |
| L10 | (M4 Max dev host, not stated per run) | WeeTodd Swift LTX 2.5 | 768×448, 121 f | 220.9 s | 5.22 GB process | [reported: WeeTodd README] |
| L11 | M5 Max 128 GB | MLX (`mlx-serve`/Rapid-MLX class), LTX-2.5 | 5 s | ~30 s (Q4) to ~45 s (BF16) | n/a | [reported: search snippet citing rapidmlx/mlxserve docs; not confirmed on the page] |

### Wan

| # | Machine | Runtime / setup | Job | Time | Peak memory | Tag, date |
|---|---|---|---|---|---|---|
| W1 | M4 Max 48 GB | ComfyUI MPS, Wan2.2 TI2V-5B fp16, uni_pc, cfg 5 | 832×480, 121 f, 20 steps | 38.99 s/it; 12:59 sampling; 17:31 total; **output corrupt** | 9.5 GB model | [verified: comfyui#16644, 2026-09-29] |
| W2 | M4 Max 64 GB | ComfyUI Desktop MPS, 5B fp16, uni_pc | 512×896, 49 f | completes; banding from frame 16 | n/a | [verified: comfyui#15010, 2026-07-20] |
| W3 | M5 Pro 64 GB | ComfyUI MPS, 5B fp16, **euler** | 1280×704, 25-121 f, cfg 5 | clean (no timing given) | n/a | [verified: comfyui#15921, 2026-08-27] |
| W4 | M5 Max 128 GB | MLX-Gen, Wan2.2 A14B T2V | 480×240, 101 f, 20-25 steps | ~30 min | n/a | [verified: mlx-gen docs/wan-video.md] |
| W5 | M5 Max 128 GB | MLX-Gen, TI2V-5B | 1280×704, 101 f, 25 steps | ~30 min (≈ W4) | n/a | [verified: same] |
| W6 | M5 Max 128 GB | MLX-Gen, A14B T2V BF16 | 384×224, 33 f, 12 steps | 152.7 s | 27.7 GiB MLX, 33.0 GiB physical | [verified: mlx-gen README] |
| W7 | M-series 128 GB | MLX-Gen, **Wan2.1-VACE-1.3B** BF16 `--low-ram` | 448×256×17 f/16 st; 832×480×17-33 f/20 st; 832×480×81 f/30 st | 239 s; 10-24 min; **1 h 56 min** | 11-12; 19-26; 31.7 GiB | [verified: same] |
| W8 | M5 Max | MLX/Metal, Wan2.1-T2V-1.3B causal | 480×832, 81 f | 57-69 s wall; VAE decode 72-79 % of the time | n/a | [reported: https://dev.to/kkjcodes/measuring-diffusion-video-performance-on-a-macbook-one-speedup-and-a-large-gap-4e4k, 2026-08] |
| W9 | M5 Pro 24 GB | mlx-video, Wan2.1-1.3B q4 | 480×480, 17 f, 8 steps | 165 s total, of which umt5 encode 128.5 s | n/a | [verified: mlx-video#54, 2026-09-16] |
| W10 | M1 Pro 32 GB | Wan2GP MPS, Wan2.2 I2V 14B quanto int8 | n/a | ~520 s/step, then crash | n/a | [verified: Wan2GP#2014, 2026-07-18] |
| W11 | M1 Max 64 GB | Wan 2.2 5B GGUF | 832×480, 2 s | 82 min | n/a | [reported, secondhand: https://tech.grahammiranda.com/macbook-pro-m5-pro-64gb-local-ai-guide/, 2026-08-15] |
| W12 | M5 iPad 16 GB | Draw Things MFA v2.5, Wan 2.2 A14B | 448×768, 5 s | fits in 16 GiB (time only in charts) | <16 GiB | [reported: Draw Things blog, 2025-11-10] |

No timed report of Wan VACE-14B or Wan2.2 Fun-Control A14B on any Mac was found.

### MiniMax H3

| # | Machine | Runtime / setup | Job | Time | Peak memory | Tag, date |
|---|---|---|---|---|---|---|
| H1 | MacBook Air 32 GB (chip not stated) | ComfyUI 0.34.2 MPS, H3 Ref2VA INT8 ConvRot DiT, GGUF text encoder, Turbo 4-step LoRA, SolAttn-MPS, AppleSilicon-FP8, ComfyUI-GGUF | 352×608, 3 s, 24 fps, with audio | sampling 8:43, total 11:53 | fits 32 GB | [reported: comfyui#15967 comment, 2026-08-30] |
| H2 | M5 Max 48 GB | ComfyUI MPS, DiT GGUF Q8_0 (20.8 GB) + TE (15.4 GB) + video VAE (5.0 GB) | 672×1024, 56 f, 4 steps | 124.48 s/it, 12:13 total (CUDA cloud: 21.94 s/it, 207 s); video guide ignored | sequential loads | [verified: comfyui#16673, 2026-09-30] |
| H3 | M4 Max 128 GB | ComfyUI Desktop MPS, official T2V template | 20 steps | 16.15 s/it; black output (I2V and Ref2V OK) | n/a | [verified: comfyui#15315, 2026-08] |
| H4 | M3 Ultra | yshenaw MLX, Turbo4, Sol-Attn, Qwen8 TE | 864×480, 124 f (5.2 s) | 239.27 s for the 24 GB streaming preset, "10.35% longer than resident" (≈217 s) | Core4 resident: 15.6 GB MLX, **24.70 GB process footprint**; Core8 (≈21 GB INT8): **32.21 GB** | [verified: yshenaw README] |
| H5 | M5 Max | h3.c BF16 | 864×480 forward | 2.14 s resident, 2.68 s SSD-streamed | DiT 36.5 → 2.1 GiB with streaming | [verified: h3.c README] |
| H6 | M4 Max dev host | WeeTodd Swift H3 | 768×448, 73 f | 740 s | 8.10 GB | [reported: WeeTodd README] |
| H7 | same | WeeTodd experimental H3 Fun ControlNet (canny), 4 Euler steps, no Turbo | 384×256, 73 f | 663 s | 11.80 GB | [reported: same; "proves execution rather than approved control quality"] |

### This chip class (images, LLM; used to scale the numbers above)

| # | Machine | Job | Result | Tag |
|---|---|---|---|---|
| C1 | **M6 Mac mini 32 GB** | MLX 0.32.3 prefill, Qwen3-8B 4-bit | 976-1,174 tok/s; 4.1-4.8× M4 Pro (Low Power); 10-min sustained, no throttle | [reported: HiQS #5, 2026-09-29] |
| C2 | M6 vs M4 Mac mini | FLUX.1 image | 36 s vs 94 s; 38 W vs 44 W | [reported: https://wccftech.com/apple-m6-vs-m4-ai-performance-benchmarks/ (Alex Ziskind), 2026-09-22; tool not named] |
| C3 | M6 Mac mini **16 GB** | Draw Things, FLUX.2 9B, 20 steps | 1 min 40 s (M4 Pro 48 GB ~20 s faster; 16 GB likely memory-bound) | [reported: https://zeerawireless.com/blogs/news/mac-mini-m6-local-ai-16gb-vs-24gb-vs-32gb citing WIRED, 2026-09-22] |
| C4 | M5 Pro 20c vs M4 Max 40c | 4.5B transformer, bf16, MLX and MPS | 2-2.5× faster on M5 Pro | [reported: rkinas/basal#7, 2026-10-02] |

---

## 5. Estimates for our job (question 3, continued)

### 5.1 Workload

From `../sources/shot_frames.csv`: 62 shots, **5,154 frames = 214.75 s** as cut; **5,982 frames = 249.2 s with
handles** (47-232 frames per shot, median ≈105). Rounded up to each model's frame grid: LTX (8k+1) 6,206 frames
(258.6 s); Wan (4n+1) 6,066 (252.8 s); H3 (17n+5) 6,413 (267.2 s). [measured-local]

### 5.2 Scaling assumptions [inference]

- M6 (12 cores with Neural Accelerators) under **MLX**: ≈18-20 TFLOPS effective on large matmuls (C1 and the
  per-core spec). Diffusion also spends time in attention, VAE conv3d and weight streaming, which gain less. I use
  **M6 ≈ 2-3× an M2 Pro 19-core, ≈ 1.0-1.4× an M4 Max 40-core, ≈ 0.3× an M5 Max 40-core, ≈ 0.5-1× an M3 Ultra**.
  These ratios fit C2 (2.6× an M4 base), C4 (M5 Pro ≈ 2-2.5× M4 Max, so 12 M6 cores ≈ 1.2-1.5× M4 Max) and L7.
- Under **PyTorch MPS** with GGUF: ≈ M4 Max class at best, often worse (per-layer dequant; compare H2: GGUF Q8 on
  M5 Max was 5.7× slower than CUDA per step). 
- Night = 10 h; **derate 25 %** for model loads, failed or repeated clips, VAE decode spikes and the OS.

### 5.3 Per-route throughput

| Route | Settings | Per-clip estimate on M6 | Compute per output second | Whole film (with handles) | **Finished video per 10-h night** |
|---|---|---|---|---|---|
| **A. LTX-2.3 + Union IC-LoRA** (ltx-2-mlx, q8 `--low-ram`, default two-stage, depth from Blender, frame-0 anchor) | 1280×704, ~97 f | 300-450 s (L1 900 s ÷ 2-3) | 75-110 s | 258.6 s → **5.4-7.9 h** | **≈245-360 s of 720p** (≈1 full pass of 62 shots) |
| A′ same at 960×544 | | ≈0.5× of A | 40-55 s | 2.9-4.0 h | ≈490-675 s (≈2 passes) |
| A″ `--single-stage` (full-res, tightest control) | 1280×704 | ≈2× of A | 150-220 s | 11-16 h | ≈120-180 s |
| **B. H3-Base Turbo4, 4-bit core** (yshenaw MLX), FL2VA / Ref2VA, no dense control | 864×480, 124 f | 220-480 s (H4 ≈217 s × 1-2) | 43-93 s | 267 s → **3.2-6.9 h** | **≈290-630 s of 480p** |
| B′ H3 INT8/BF16 via h3.c `--ssd-streaming` | 864×480 | B × 1.3-1.9 | 55-175 s | 4-13 h | ≈155-490 s |
| B″ H3 + Fun ControlNet-Union (v1 +10 %, v2 +20 % compute) | | only experimental MLX code (H7); quality not qualified | ≥ B × 1.1-1.2 | n/a | unproven |
| C. Wan 2.1 VACE-14B / Wan2.2 Fun-Control A14B, ComfyUI MPS, GGUF Q4/Q5, lightx2v 4-6 steps, euler | 832×480, 81 f | 17-28 min (≈2.1e15 FLOP/forward ÷ 6-10 TFLOPS, ×4 steps, + 3-5 min encode/decode) | 5-8 min | 21-34 h | **≈75-120 s of 480p** (film = 2-3.5 nights) plus silent-corruption risk |
| D. Wan2.2 A14B SDEdit v2v (MLX-Gen, strength 0.5-0.6, 20 steps, CFG) | 480×240 | ≈100 min per 4 s (W4 × 3.3) | ≈25 min | days | not viable, and A14B needs ~28 GiB MLX peak |
| E. H3 in ComfyUI MPS (GGUF) | 352×608 or 672×1024 | H1: 12 min per 3 s at 352×608 | ≈240 s+ at a tiny size | 17 h+ | ≈100 s; and video guides are ignored on MPS |

Notes on route A: I assume the 15-min anchor is wall time including text encoding and decode (the doc gives
only "≈ 15 min"); our median clip (≈105 frames)
is close to the anchor's 97. Long shots (189 and 232 frames with handles) cost more than linear because of
attention; split them or use `--tile-frames 2`. Delivery at 1080p needs an upscale after the 1280×704 output
(Real-ESRGAN ncnn is installed; SeedVR2 runs in mflux); budget roughly 0.5-1 h per pass for that
[inference, not measured].

Quality/motion caveats that matter more than speed: the 4-step Lightning recipe cannot keep the source's
gesture timing in Wan SDEdit v2v (strength 0.5-0.6 at 20 steps kept r = 0.90; Lightning re-synthesized
gestures) [verified: mlx-gen docs/wan-video.md]. LTX's default IC-LoRA refine is "control-blind"; use
`--refine-steps N` (control-aware refine) or `--single-stage` on shots where hands/feet drift [verified:
PIPELINES.md].

---

## 6. Memory math for 32 GB (question 4)

**Ceiling:** 26.8 GB GPU working set by default (≈78 % of 32 GB) [measured-local]. macOS plus a terminal needs
about 4-6 GB [inference]. A model process that peaks above ~26 GB on this machine either fails with
`kIOGPUCommandBufferCallbackErrorOutOfMemory` (MLX) or swaps and crawls; one llama.cpp run on a 24 GB Mac hung
outright when oversubscribed [reported: HiQS #5].

| Component | Size | Fits with what? |
|---|---|---|
| **LTX-2.3 22B DiT** | bf16 ~44-46 GB; MLX q8 pack ~26 GB; q4 ~12 GB | Resident q8 + activations is over budget; **`--low-ram` streaming peaks at ~2.8 GB for the transformer (q8)**, and bf16 runs on 32 GB with streaming [verified: ltx-2-mlx]. q4 resident fits |
| Gemma 3 12B text encoder (LTX-2.3) | MLX 4-bit ~7.5 GB | Encoded first, freed before the DiT loads [verified: ltx-2-mlx CLAUDE.md] |
| LTX video VAE decode | auto-tiles to a budget of half of unified memory (16 GB here) | `LTX2_VAE_DECODE_BUDGET_GB` [verified] |
| LTX-2.5 (Gemma 4 TE) | q8 pack 75 GB on disk | streaming only; no control LoRA anyway |
| **Wan 2.x 14B expert** | bf16 28 GB; Q8_0 ≈15 GB; Q5_K_M ≈10.5 GB; Q4_K_M ≈9 GB (each of the two A14B experts) [inference from parameter count] | One Q4/Q5 expert + VACE blocks + activations ≈18-20 GB at 832×480×81: fits; both experts resident does not leave room |
| VACE-14B blocks | ≈3B params: ~6 GB bf16, ~3.5 GB Q8 [inference] | adds to the expert |
| umt5-xxl (Wan TE) | bf16 11.4 GB (measured 11.36 GB); fp8 6.7 GB unusable on stock MPS; GGUF Q8 ~6 GB | encode then offload. mlx-video upcasts it to fp32 (22.7 GB) unless patched (#54) |
| Wan VAE | small weights; 720p decode needs tiling (INT_MAX error) | tile |
| Wan at 720p (1280×720×81 ≈ 75k tokens) | activations ≈2.3× of 480p and quadratic attention | not practical on this Mac |
| **MiniMax H3-Base DiT (33.1B)** | BF16 ~66 GB; INT8 ~21 GB (Comfy int8_convrot; GGUF Q8_0 loaded 20.8 GB); Draw Things i6x 27-30 GB, i8x 34.4 GB; **4-bit core + pruned AdaLN 11.3 GB** | **INT8 resident: 21.35 GB + ~4.3 GB activations = 25.6 GB MLX peak, 32.2 GB process footprint at 864×480×124 → does not fit**. 4-bit core: 24.7 GB footprint → fits with nothing else open. INT8/BF16 only with streaming (h3.c SSD streaming 2 GiB DiT; yshenaw stream2/stream5 24.7-25.8 GB footprint) [verified: yshenaw, h3.c] |
| H3 text encoder (Qwen3-VL-32B, first 50 layers) | int8 26.6 GB (DT); NVFP4 ~15.4 GB loaded (Comfy); MLX 8-bit subset staged 25+25 layers (yshenaw) | Must run alone, then be freed; this is why H3 runs are sequential stages |
| H3 video VAE / audio VAE | 5.0 GB fp16 / 0.6 GB fp32 | after the DiT is released |
| H3 Fun ControlNet-Union | v1 6.8 GB, **v2 13.5 GB** (bf16; v2 = 10 control blocks) [verified: https://huggingface.co/alibaba-pai/MiniMax-H3-Fun-Controlnet-Union-2.0] | INT8 DiT + v2 = 34.9 GB of weights: impossible resident. 4-bit core + v1 quantized (~3.4 GB) could fit [inference]; no proven Mac runtime |

**Raising the wired limit:** `sudo sysctl iogpu.wired_limit_mb=28672` takes effect immediately and resets at
reboot; to persist, put `iogpu.wired_limit_mb=28672` in `/etc/sysctl.conf` (absent on this Mac today). Apple's
rule quoted by guides: it must stay strictly below total memory; ~26-28 GB is the usual "safe" range on 32 GB, in
small steps, with other apps closed [reported: https://modelpiper.com/blog/iogpu-wired-limit-mb-mac,
https://github.com/ivanopcode/devnote-override-macos-metal-vram-cap,
https://github.com/ggml-org/llama.cpp/discussions/2182]. On this machine that gains at most ~1-2 GB over the
default 26.8 GB, which does not rescue INT8 H3 (needs ~6 GB more). Streaming is the better lever.
`PYTORCH_MPS_HIGH_WATERMARK_RATIO=0.0` removes PyTorch's own cap; it lets a run start, but pushes the system into
swap instead of failing fast [inference].

---

## 7. Keyframe image models on this Mac (question 5)

| Model | Runtime | Notes and speed |
|---|---|---|
| **FLUX.2 [klein] 9B / 9B-KV edit** (Jan 2026) | mflux ≥0.19 (`mflux-generate-flux2-edit`, multi-reference; KV cache reuses reference attention), Draw Things | ~15 s per 1024² on M5 Max in Draw Things [reported: https://note.com/tamilab/n/n89032ac3645d, via search snippet]; M6 estimate **≈45-60 s** at 4 steps [inference: ×0.3]. 9B weights ~32 GB download; quantize to 8/4-bit. 16 GB M6: 1 min 40 s for 20 steps (C3) |
| FLUX.2 [klein] 4B | mflux, Draw Things | M1 Max fp16 compute 5.0 s/step at q4 [verified: mflux common README]; M6 ≈10-20 s per image [inference] |
| **Qwen-Image-Edit-2511** (+ Lightning 4/8-step LoRA) | mflux (`mflux-generate-qwen-edit` now uses 2511), Draw Things (since 1.20251223.0) | 20B; full weights ~58 GB, run q4-q6. M6 estimate ≈1-3 min per 1024² edit with Lightning [inference] |
| Qwen-Image 2.1 reference edit (Sep 2026, up to 10 refs) | mflux 0.20+ (`mflux-generate-qwen-2.1-edit`), Draw Things 26.0924.0 | M5 Max ~1.5 s/step at 1024² (t2i, bf16, 46 GB peak). 8-bit 2-reference edit at 896×1152, 25 steps: 446 s and **31.5 GB peak** on an M4 Max 128 GB → too big for 32 GB unless `--low-ram` brings it down [verified: mflux qwen21 README and VALIDATION.md]. Avoid ComfyUI for it on Mac (VAE encode broken on MPS, #16433) |
| FLUX.1 Kontext [dev] | mflux (already installed: `mflux-generate-kontext` in 0.9.6), Draw Things | Works today but without NA on the installed mlx 0.26.1. Legacy quality |
| Z-Image Turbo, Krea 2, Boogu, Lens (text-to-image) | mflux | Not edit models; useful for references |
| Depth for control videos | Blender (exact Z/Mist pass, Freestyle lines) is better than any estimator. If needed: MLX Video Depth Anything (121 f at 768×512 in ~5 s on M4 Max, WeeTodd), mflux Depth Pro | [reported: WeeTodd README] |

M6 image anchors: FLUX.1 36 s (C2), FLUX.2 9B 20 steps 1 min 40 s on a 16 GB M6 (C3).
Action implied (not done here): upgrade mflux in its own venv (`uv tool install --upgrade mflux` or the
`~/.venvs/mflux` venv) to get mlx ≥0.30 and the Neural Accelerators; `.venv-mv` is untouched.

---

## 8. Practical gotchas for 10-hour runs (question 6)

1. **Thermals:** this is a fan-cooled Mac mini. A 10-minute sustained MLX run on the same M6 model showed no
   thermal state change; M6 peak package power ≈38 W in a looped test [reported: HiQS #5; wccftech]. 10-hour
   diffusion has not been reported on an M6 [unverified]; log `pmset -g therm` every few minutes.
2. **Metal GPU watchdog** (`kIOGPUCommandBufferCallbackErrorImpactingInteractivity`, ~10 s per command buffer)
   kills long MLX graphs; it trips more when the display is active and when Spotlight/`mds_stores`, Siri or
   other GPU users queue work. ltx-2-mlx splits graphs (`LTX2_DIT_EVAL_EVERY=8`, `LTX2_GEMMA_EVAL_EVERY=1`) and
   documents `AGX_RELAX_CDM_CTXSTORE_TIMEOUT=1`; "on some machines running with the display off is the only
   reliable workaround" [verified: ltx-2-mlx PIPELINES.md, CLAUDE.md]. So: keep the system awake but let the
   display sleep: `caffeinate -ims <cmd>` (not `-d`), and set `displaysleep` to a few minutes (it is 0 now).
   Exclude model and output folders from Spotlight and pause Time Machine overnight.
3. **Swap kills speed.** At check time 4 GB of swap was in use. Quit Blender, browsers, other agents' tools,
   Draw Things/ComfyUI servers you are not using; run one model process at a time; watch
   `sysctl vm.swapusage` and `memory_pressure`. Draw Things measured that loading half the weights on demand is
   faster than swapping on small-RAM Macs [verified: release notes 1.20250509.0].
4. **First-run costs:** NA shader specialization can take 10 s+ per new shape (Draw Things) and MLX compiles per
   shape; keep resolutions and frame counts on a few fixed buckets so later clips reuse compiled kernels.
5. **Silent corruption checks:** several MPS failures finish "successfully". Gate every clip with a cheap check
   (mean luma not black, per-frame saturation drift, frame count = requested) before moving on; the scripts in
   comfyui#15793 describe such metrics.
6. **Sampler choice on MPS:** never `uni_pc` for Wan on MPS (use `euler`); never `--force-fp16` for Wan;
   `--use-split-cross-attention` for LTX in ComfyUI.
7. **Precision on NAX:** MLX 0.32 TF32 default lowers fp32 conv3d precision on M5-class GPUs (mlx#4595);
   if VAE output looks noisy, retry with `MLX_ENABLE_TF32=0` (slower).
8. **Builds:** MLX did not build from source with Xcode 27 until a fix (mlx#4533, closed 2026-10-01); use pip
   wheels. ComfyUI-AppleSilicon-FP8's NA kernels need `ninja` and Xcode CLT.
9. **Disk (182 GB free):** LTX route ≈35-40 GB (q8 pack 26 GB, Gemma 4-bit ~7.5 GB, Union IC-LoRA, upsampler);
   LTX-2.5 q8 adds 75 GB; yshenaw H3 setup needs ~105 GB free while building; h3.c BF16 snapshot ~144 GB;
   Draw Things H3 ≈66 GB (DiT i8x 34.4 + TE 26.6 + VAE 5.5); Wan VACE-14B GGUF stack ≈20-30 GB. Each full pass of
   frames as PNG at 1280×704 ≈10-15 GB [inference]. Realistically one H3 stack and the LTX stack at once, not more.
10. **Downloads:** Hugging Face is fast on this network, GitHub release assets crawl (per user notes); all the
    weights above are on HF.

---

## 9. Suggested first local test (no purchase, ~1 evening)

1. Separate env for ltx-2-mlx (`uv sync` in its clone); pull `dgrauet/ltx-2.3-mlx-q8`, the Gemma 4-bit encoder,
   and `Lightricks/LTX-2.3-22b-IC-LoRA-Union-Control`.
2. Export a Blender depth (Mist/Z normalized) video for 3 shots: shortest (N23), a moving-camera wide, a close-up.
3. Restyle frame 0 of each shot photoreal (FLUX.2 klein 9B-KV edit or Qwen-Image-Edit-2511).
4. `ltx-2-mlx ic-lora -p "<beat prompt>" --lora Lightricks/LTX-2.3-22b-IC-LoRA-Union-Control 1.0
   --video-conditioning depth.mp4 1.0 --image frame0_real.png 0 1.0 -H 704 -W 1280 -f <8k+1>
   --frame-rate 24 --low-ram -o out.mp4` under `caffeinate -ims`; record wall time, `vm.swapusage`, peak RSS.
5. Compare default vs `--single-stage` vs `--refine-steps 3` on the close-up. The measured seconds per output
   second replace the 75-110 s estimate in section 5.

---

## 10. Gaps and unverified items

- No public run of any video model on an **M6** yet; all M6 video figures here are scaled estimates.
- No timed Mac run of Wan VACE-14B, Wan2.2 Fun-Control A14B, or H3 Fun ControlNet-Union with quality checks.
- Draw Things video speeds on M5/M6 besides L7 are only in chart images.
- Whether ComfyUI-AppleSilicon-FP8's M5 kernels engage on an M6 (chip-name gate) is untested.
- Whether stock PyTorch MPS attention (not just matmul) uses the Neural Accelerators is not documented.
- Reddit threads were not readable from this environment (403).

## 11. Source list

Primary repos/docs (read 2026-10-05):
- https://github.com/dgrauet/ltx-2-mlx · https://github.com/dgrauet/ltx-2-mlx/blob/main/docs/PIPELINES.md · https://github.com/dgrauet/ltx-2-mlx/blob/main/CLAUDE.md
- https://github.com/mrbizarro/Phosphene
- https://github.com/yshenaw/ComfyUI-MiniMax-H3-MLX-SolAttn
- https://github.com/antirez/h3.c
- https://github.com/wee-todd/WeeTodd-Studio
- https://github.com/lpalbou/mlx-gen · https://github.com/lpalbou/mlx-gen/blob/main/docs/wan-video.md
- https://github.com/Blaizzy/mlx-video (issues 40, 44, 54)
- https://github.com/mflux-community/mflux (flux2, qwen, qwen21, qwen21/reference/VALIDATION.md, common READMEs)
- https://github.com/pawel-mazurkiewicz/ComfyUI-AppleSilicon-FP8
- https://github.com/james-see/ltx-video-mac · https://github.com/Acelogic/LTX-2-MLX
- https://github.com/ml-explore/mlx/releases · https://github.com/ml-explore/mlx/issues/4595 · /4533 · /3196
- ComfyUI issues: https://github.com/Comfy-Org/ComfyUI/issues/16644, /15793, /15921, /16573, /15010, /14837, /15804, /15818, /16107, /13200, /16284, /16458, /16673, /15967, /15315, /16433, /11628, /14763
- https://github.com/pytorch/pytorch/issues/179352
- https://github.com/deepbeepmeep/Wan2GP/issues/2014
- https://github.com/BlackMixture/Mix-Studio/issues/28
- https://github.com/HiQS-Labs/HiQS-AI-Resolve-Catalog/issues/5
- https://github.com/rkinas/basal/issues/7
- https://drawthings.ai/downloads/ (release notes) · https://wiki.drawthings.ai/wiki/LTX-2 · https://releases.drawthings.ai/p/metal-flashattention-v25-w-neural · https://huggingface.co/drawthingsai/MiniMax-H3
- https://huggingface.co/alibaba-pai/MiniMax-H3-Fun-Controlnet-Union-2.0
- https://machinelearning.apple.com/research/exploring-llms-mlx-m5 · https://machinelearning.apple.com/research/starflow-v-video-modeling
- https://tzakharko.github.io/apple-neural-accelerators-benchmark/

Secondary (blogs, press, X via search snippets):
- https://x.com/ivanfioravanti/status/2033907708617699328 · https://x.com/drawthingsapp/status/2099511868935254079 · https://x.com/drawthingsapp/status/2098562413239095349
- https://wccftech.com/apple-m6-vs-m4-ai-performance-benchmarks/ · https://www.mindstudio.ai/blog/m6-mac-mini-benchmarks-review · https://zeerawireless.com/blogs/news/mac-mini-m6-local-ai-16gb-vs-24gb-vs-32gb
- https://tech.grahammiranda.com/macbook-pro-m5-pro-64gb-local-ai-guide/ · https://kingy.ai/blog/m5-pro-mac-mini-70b-llm-ai-video-mac-studio/
- https://dev.to/kkjcodes/measuring-diffusion-video-performance-on-a-macbook-one-speedup-and-a-large-gap-4e4k
- https://rapidmlx.com/docs/models/families/video · https://lilting.ch/en/articles/flux2-klein-apple-silicon · https://note.com/tamilab/n/n89032ac3645d
- https://modelpiper.com/blog/iogpu-wired-limit-mb-mac · https://github.com/ivanopcode/devnote-override-macos-metal-vram-cap · https://github.com/ggml-org/llama.cpp/discussions/2182
