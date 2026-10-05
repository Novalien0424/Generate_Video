# MiniMax H3 on this Mac: native (non-Python) runtimes

Research date: 2026-10-05. Read-only: nothing was downloaded, installed, built, signed into or paid for.
Evidence comes from repo sources, READMEs, issues and PRs (via `gh` and raw GitHub), HF model cards and
APIs, and one X post read in the research browser.
Scope: native engines (C, Objective-C/Metal, C++, Swift/MLX, Zig) that can run H3-Base for the "Y sin
embargo" restyle on the M6 Mac mini (12-core GPU, 32 GB, 26.8 GB GPU working set, macOS 27.0, 182 GB free).
Python-MLX ports (yshenaw, mrbizarro/Phosphene, TensorFold) and ComfyUI-on-MPS are covered in
`../MAC_RUNTIMES.md` and `../H3_COMMUNITY_TOOLS.md`. They appear here only for comparison.

Tags: **[verified: URL]** = read today in the primary source (code, README, issue text).
**[reported: URL]** = someone's own measurement or claim, not reproduced. **[inference]** = my reasoning,
with assumptions stated. Star counts and push dates are from the GitHub API on 2026-10-05.

---

## 0. Answer in brief

**Ranked for our job (best quality in 32 GB, then how well a Blender render can drive it):**

1. **h3.c, run as a patched fork with `--ssd-streaming`.** This is the best-quality native H3 in 32 GB.
   - Precision: SSD streaming disables every int8 path, so the DiT runs as pure BF16 math from the official
     checkpoint, with only ~2 GiB of DiT resident [verified: h3_dit.c L1633-1641].
   - Proven on 32 GB machines: an M1 Max 32 GB rendered 1344×768×124 at a 12.7 GB peak footprint with no
     swap [reported], and an M5 Air 32 GB also ran it [reported].
   - Conditioning: FL2VA first/last frame, or Ref2VA with ≤9 images, videos and audio. No ControlNet, no
     mid-clip keyframes, no masks. Video-to-video exists only in one fork (`--refine-video`, below).
   - Must be patched first, for two correctness reasons:
     - It treats an "Apple M6" as a pre-M5 GPU (the gate is a device-name match).
     - On non-M5 paths its MPSGraph attention silently degrades or corrupts long sequences. Query-blocked
       SDPA fixes this (§2).
   - Upstream is unmaintained: last commit 2026-08-11, no maintainer replies to any issue.
2. **vpipe (tgo-app-dev, C++/Metal, Apache-2.0, ★186, active).** An independent engine with streaming,
   BF16 or 8-bit weights, FL2VA, Ref2VA (images, clips, soundtracks), runtime LoRA and long chains.
   - In one cross-check it rendered clean fur at 1344×768 where h3.c showed a mosaic [reported].
   - Its maintainer fixes bugs within days.
   - No ControlNet, no video-to-video.
   - The safest second engine, and the most likely upstream to accept a ControlNet port [inference].
3. **stable-diffusion.cpp (Metal, GGUF).** Covers FL2VA and Ref2VA, including reference *videos* (frame
   folders), with LoRA via prompt tags.
   - It explicitly rejects `control_frames` for H3 [verified].
   - Quantized-only in practice on 32 GB; earlier quality complaints were partly a ggml-variant problem.
4. **Draw Things.** The most polished app, scriptable through `draw-things-cli` and gRPC.
   - H3 support covers T2VA, FL2VA and Ref2VA reference images (plus audio through the CLI).
   - It takes **no reference video and no ControlNet**, and runs at 6-bit or 8-bit S, or SpinQuant 4-bit.
   - A reproducible crash with the 6-bit FL2VA model on an M4 Pro is open (#130).
   - Fine for keyframe-anchored shots, but it cannot follow a render.
5. **mere.run (Swift/MLX).** It has the one native feature we would most want after ControlNet:
   **`--h3-frame FRAME:PATH`**, which pins FL2VA keyframes at exact output frames (up to 12).
   - But weights stay resident: BF16 needs ≥96 GB-class Macs, and Ref2VA ships at 8-bit only. On 32 GB it
     would be the Q4/Q8 FL2VA package at best, unproven.
6. **WeeTodd Studio (Swift/MLX worker).** The only native engine with **H3 Fun ControlNet-Union** code.
   - Limits: experimental, **T2VA only** (no Ref2VA references with control), one 384×256×73 Canny run,
     "proves execution rather than approved control quality".
   - Useful as a reference implementation, not as a production runtime.

Not usable here:
- MiniMax-H3-Swift needs 96 GB+.
- TensorFold is Python and needs 128 GB+.
- h3c-app's app/API offers only fixed canvases: 672×384 native, or 1344×768 *upscaled from* 672×384.
- mlx-serve's H3 is 4-bit at ~26 GB RAM, borderline and without control.
- h3.c-ane is a text-to-video research proof of concept.
- RobZombAI/H3MLX is hype (§10).

**Quality and memory verdict.**
- The only way to run H3-Base at reference precision on a 32 GB Mac is BF16 SSD streaming: h3.c (patched)
  or vpipe's unquantized path.
- 8-bit is the next step down. Third parties report it as "near-identical" (MLX 8-bit 27.6 dB vs BF16), and
  it is the lowest precision Sawfwair would publish for Ref2VA. 4-bit shows visible artifacts.
- Memory is not the wall at 768p with streaming. The wall is **time**:
  - My M6 estimate is ≈185-365 s per denoising step at 1344×768×124 frames.
  - At 20 steps that is ≈1-2 h per shot, or **≈7-14 ten-hour nights for the film at native 768p**.
  - With an 8-step 768p Turbo LoRA it is ≈3-6 nights. At 864×480 and 20 steps it is ≈2-3 nights
    [inference, §6].

**Blender-drive fit.**
- **No native runtime today drives H3 frame by frame from a Blender pass with identity references.**
  Native options, from tightest structure lock to loosest:
  - (a) WeeTodd's experimental Swift Fun ControlNet. Dense, frame-aligned, T2VA only, unqualified.
  - (b) Sparse frame-exact keyframes:
    - mere.run `--h3-frame` (up to 12 indices).
    - MiniMax-H3-Swift `--keyframes img@N` (needs 96 GB+).
    - h3.c first and last frame only.
  - (c) LachlanStuart's h3.c fork `--refine-video`: VAE-encode the Blender render, then denoise only the
    last N of M schedule steps. This is SDEdit-style, frame-exact by construction, experimental, ★0.
  - (d) Ref2VA with the render as `<Video 1>` (h3.c, vpipe, sd.cpp, mere.run). In-context only, not bound to
    output pixels. In h3.c the Qwen encoder fails past ~90-107 output frames with a reference video (#47).
- Timing is exact everywhere in one sense: every runtime snaps to the 17k+5 grid (most round up), and we
  trim. Structure is only *guaranteed* by (a), and by (c) at low denoise.

**Is porting Fun ControlNet realistic?** Yes, but it is a real engineering job.
- ComfyUI core does it in **~340 lines of Python**:
  - `comfy/ldm/minimax/controlnet.py`: 87 lines.
  - The patch and node in `comfy_extras/nodes_minimax_h3.py`: ~230 lines.
  - A loader hook in `nodes_model_patch.py`.
- WeeTodd does it in **~456 lines of Swift** (3 files) plus a 273-line Python MLX version.
- Both reuse the base DiT block. The ControlNet is a side stream of 5 (v1) or 10 (v2) ordinary H3 blocks,
  started from the block-0 input plus a projected control latent. Its output is added back after base
  layers 0/10/20/30/40 (v1) or every 5th layer (v2), on video rows only.
- In h3.c I estimate ~600-1,200 lines of C/Objective-C and no new Metal kernels, plus a parity test
  harness. That is about 1-2 focused weeks with validation [inference, §8].
- Compute cost: +10% (v1) or +20% (v2) per step. Weights: 6.8 GB (v1) or 13.5 GB (v2) BF16.

---

## 1. Cross-cutting facts that decide everything on the M6

### 1.1 h3.c sees an M6 as "not M5"
- Every M5 fast path in upstream h3.c is gated by `[device.name rangeOfString:@"M5"]`: TensorOps/NAX kernels,
  the int8 MLP/QKV/attention-out engines, zero-copy mapped weights, the GPU sampler, the Qwen prefetch depth
  and the command-buffer split [verified: h3_gpu.m L364-373, L531-535, L617; h3_dit.c L216, L2584;
  h3_text_encoder.c L137 — https://github.com/antirez/h3.c].
- "Apple M6" does not contain "M5". So on this Mac h3.c takes the **portable MPSGraph BF16 path** that
  M1-M4 use [inference from the code]. For quality that is fine: it is the close-reference path. For speed
  it gives up M5-tuned kernels.
- Two forks replace the name gate:
  - JunzoKamahara/h3.c gates on `MTLGPUFamilyMetal4` capability, defaults scheduling to an actual M5 only,
    and exposes `H3_GPU_CLASS=m5` and `H3_FORCE_TENSOROPS=1`. On an M4 Max, int8 TensorOps measured ~8%
    slower than BF16 MPS, and the image shifted (21 dB vs the MPS render) [verified commit, 2026-08-31:
    https://github.com/JunzoKamahara/h3.c].
  - JunzoKamahara/h3c-app gates on `MTLGPUFamilyApple10`, so an M6 would probably take its M5 int8 path
    [verified code; inference that the M6 reports Apple10].
- With `--ssd-streaming`, int8 is off on any chip: `int8_mlp = !ssd_streaming && …`, and the same for QKV and
  attention-out [verified: h3_dit.c L1633-1641]. **Streaming means BF16 math everywhere.**

### 1.2 The non-M5 attention path is the main correctness risk
- h3.c computes all DiT self-attention with one MPSGraph `scaledDotProductAttention` over the whole packed
  sequence [verified: h3_gpu.m L1448-1520]. How MPSGraph lowers that op differs by GPU and by macOS version.
- Reports on other non-M5 GPUs:

  | GPU | What happens | Source |
  |---|---|---|
  | M4 Pro 48 GB | Above N ≈ 9,100 rows the error jumps to 10-15× the bf16 floor. At 640×352×124 frames the output is checkerboard noise. It aborts with "too large for kernel" at N ≈ 12,370 (2^33 score elements). A float64 oracle shows query-blocked SDPA (256-row blocks) is exact at every N and costs nothing measurable. | [reported: https://github.com/neokree/h3.c/blob/main/docs/720p-blocked-attention.md, 2026-09-14] |
  | M2/M3 Ultra | Silent garbage above ~15k rows. The boundary moves between sessions. Splitting into 2,048-row query blocks fixes it (PR #64, unmerged), but at high step counts the split's MPSGraph intermediates can trigger a jetsam kill; `--ssd-streaming` offsets that. | [reported: https://github.com/antirez/h3.c/issues/16, 2026-08-27/29, Apple FB24605554] |
  | M3 Max 64 GB | "too large for kernel" at S ≈ 9-12k; silent latent corruption at S ≈ 6.5-9k | [reported: https://github.com/antirez/h3.c/issues/67, 2026-09-15] |
  | M2 Max 32 GB | "Structured noise" at 480×864×124 for some prompts and at 704×1280×124 for all tested, exit 0 | [reported: https://github.com/antirez/h3.c/issues/72, 2026-10-04]. These sizes sit in the bands above [inference] |
  | M3 Ultra | Ref2VA with one reference image gives full-frame noise at 864×480 (clean at 512×288). PR #64 does *not* fix it. | [reported: #16 comment, 2026-09-28] |

- Counter-examples, also non-M5:
  - The M1 Max 32 GB rendered 1344×768×124 (N ≈ 37k) [reported].
  - An M4 Pro 24 GB rendered 1344×768×124 with a folded Turbo LoRA and judged it "natural" [reported:
    https://github.com/antirez/h3.c/issues/51].
- So the behaviour is chip- and session-dependent. **The M6 is a new GPU family that nobody has tested.**
  Before any night run:
  1. Build a fork with query-blocked SDPA (neokree's, or PR #64 with `H3_SDPA_SPLIT_MIN_ROWS=0`).
  2. Run neokree's float64 oracle test (`tests/test_sdpa_blocking.c`) on the M6 [inference].

### 1.3 Other h3.c correctness items (all open upstream, fixed in forks)
- Qwen causal-GQA softmax reduction race (write-after-read hazard). It makes the **text encoder**
  nondeterministic: 29 of 30 runs differed in a VLM test. PR #63 adds a one-line barrier, open
  [reported: https://github.com/antirez/h3.c/issues/52; https://github.com/antirez/h3.c/pull/63].
  LachlanStuart's fork carries the fix [verified README change map].
- Seven H3 dialogue/audio control tokens are missing from the vocabulary (PR #56, open)
  [verified PR title]. The LachlanStuart fork includes it [verified].
- Qwen scaled queries are rounded to BF16 before QK (PR #4, open) [verified]. In the LachlanStuart fork
  [verified].
- Run-to-run nondeterminism at ≥640×352×124, traced to MPSGraph's attention reduction, with the same binary
  and seed [reported: neokree docs/720p-blocked-attention.md, docs/nondeterminism.md]. Small canvases are
  byte-identical [reported].
- A rectangular mosaic in dense fur at 1344×768, present in the raw PPM frames, even with
  `--use-slower-bf16-mlp`. vpipe (8-bit) renders the same prompt with clean strands. The root cause is not
  found [reported: https://github.com/antirez/h3.c/issues/70, M5 Pro 48 GB, 2026-09-26].
- Repacked or misaligned single-file weights render garbage; the official sharded snapshot works
  [reported: https://github.com/antirez/h3.c/issues/18]. Ref2VA needs the exact `Ref2VA/transformer/`
  tree. The shared encoder and VAEs can be symlinked from FL2VA, which saves ~80 GB
  [reported: https://github.com/antirez/h3.c/issues/36].
- PR #14 Turbo fold tool: folds made before its QKV reordering fix put the QKV deltas on the wrong rows
  [verified: neysay fork README]. The cuijfboy M1 Max numbers used folded weights; whether they predate the
  fix is unknown [inference].
- `--profile peak=` counts only DiT tensor storage, not MPSGraph intermediates or the process footprint.
  Measure with `footprint`/`/usr/bin/time -l` [reported: #16 comment; neokree 720p-baseline.md].

---

## 2. Runtime table

| Runtime | ★ / last push / activity | Precision options in 32 GB | 768p × 124-209 f in ≤25 GB? | Text | FL2VA | Mid-clip keyframes | Ref2VA images | Ref2VA video | Fun ControlNet | Denoise<1 / v2v | LoRA | Scriptable |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **antirez/h3.c** (C/ObjC/Metal, MIT) | 2,817 / 2026-08-11 / no maintainer comments; 64 open issues, ~30 open PRs | BF16 via `--ssd-streaming` (DiT ~2 GiB) | 124 f: yes (12.7 GB, M1 Max). 209 f: likely with blocked SDPA [inference] | ✓ | ✓ first+last | ✗ | ✓ ≤9 | ✓ (`--ref-silent-video`), output capped ~90-107 f with a video ref (#47) | ✗ | ✗ | ✗ (fold-only tool, PR #14) | CLI, interactive REPL |
| LachlanStuart/h3.c fork | 0 / 2026-09-08 / one dev | BF16 streaming; Comfy pruned int8 ConvRot needs M5 TensorOps | as upstream | ✓ | ✓ (+ "hybrid" anchors with refs on a community int8 checkpoint, M5 only) | ✗ | ✓ | ✓ | ✗ | **✓ `--refine-video`, `--restart-steps N`, `--restart-schedule-steps M`** (experimental) | runtime Turbo adapters (ModelTC/PAI profiles) | CLI, process mutex |
| neokree/h3.c fork | 1 / 2026-09-24 | BF16 streaming | **1280×704×124 measured at 9.8 GB flat** (M4 Pro) | ✓ | ✓ | ✗ | ✓ | ✓ | ✗ | ✗ | **✓ runtime LoRA on the streaming path** | CLI + resume from checkpoint |
| JunzoKamahara h3.c / **h3c-app** | 0 / 2026-09-29; app 1 / 2026-10-05 | int8 attention cache (M5-class), resident, or BF16 SSD streaming | the app exposes only 672×384, or 1344×768 rendered at 672×384 and upscaled | ✓ | ✓ | ✗ | ✓ | ✓ | ✗ | ✗ | ✓ stack of ≤8, all modes | macOS app + HTTP API :8420 (one job, `seconds` 1-15) |
| neysay/h3.c fork | 0 / 2026-09-26 | BF16 | as upstream | ✓ | ✓ | ✗ | ✓ | ✓ (+ `--ref-video-size`) | ✗ | ✗ | `--lora` ×8, **not with `--ssd-streaming`** | CLI, JSON events, settings sidecars |
| QuixiAI/h3.c fork | 4 / 2026-08-25 | **native in-place GGUF** (unsloth) + BF16 | untested on 32 GB | ✓ | ✓ | ✗ | ✓ | ✓ | ✗ | ✗ | ✗ | CLI + `h3 ui` queue/resume |
| yangweijie/h3.c fork | 0 / 2026-09-17 | int8 ConvRot, int6, VAE streaming | claims 16/24 GB work | ✓ | ✓ | ✗ | ✓ | ✓ | ✗ | ✗ | multi-adapter merge | CLI + ComfyUI bridge |
| **tgo-app-dev/vpipe** (C++/Metal, Apache-2.0) | 186 / 2026-10-03 / releases every few days, issues fixed in 1-3 days | BF16 (Comfy repack) streamed, 8-bit (recommended), 4-bit; adaptive block residency | 768p×124 on a 16 GB M5 (author). On a 24 GB M4 Pro it was refused or stalled (#3, #9). 32 GB likely OK [inference] | ✓ | ✓ | ✗ | ✓ ≤9 | ✓ ≤3 clips (truncated to output length) | ✗ | ✗ | ✓ runtime (ai-toolkit/Comfy/Civitai), FP8 checkpoints | CLI `vpipe --launch x.vpipeline` (JSON), web UI, host API |
| **leejet/stable-diffusion.cpp** (C++/ggml Metal) | 7,529 / 2026-09-27 | GGUF Q2-Q8, safetensors; `--offload-to-cpu` meaningless on unified memory | Q4-Q6 likely; untested on 32 GB Mac | ✓ | ✓ (`-i`, `--end-img`) | ✗ | ✓ | ✓ (frame folders + paired WAV) | **✗ ("control_frames are not implemented")** | ✗ | ✓ `<lora:…>` | `sd-cli`, C API |
| **Draw Things** (Swift, s4nnc/MFA) | community repo 578 / 2026-10-04; app 26.0924.0 (2026-09-25) | i8x 34.4 GB, i6x 27-30 GB, q8p/q6p, SpinQuant 4-bit S; on-demand weight loading | no 768p report on 32 GB | ✓ | ✓ (canvas = first, moodboard = last) | ✗ | ✓ (canvas + moodboard) | **✗** (graph has image and audio refs only) | **✗** | img2img strength on the first frame only | ✓ H3 LoRAs | `draw-things-cli`, gRPC server |
| **sawfwair/mere-run** (Swift/MLX) | 78 / 2026-10-03 | resident Q4/Q8/BF16 FL2VA; Ref2VA Q8 only; adapters need resident BF16 | Q4 FL2VA peaked 27.8 GB at 512²×56 → **doubtful** | ✓ | ✓ | **✓ `--h3-frame N:img` ×12** | ✓ | ✓ | ✗ | ✗ | Turbo/LightX2V adapters (resident BF16) | CLI + OpenAI-style API |
| wee-todd/WeeTodd-Studio (Swift/MLX worker + Python) | 13 / 2026-10-05 | paged Q8 / BF16, low-memory streaming | 768×448×73 at 8.1 GB footprint [reported] | ✓ | ✓ | ✓ (keyframe indices) | ✓ | ✓ | **✓ experimental, T2VA only, v1/v2** | ✗ | ✓ | Swift headless worker, ComfyUI nodes, JSON recipes |
| loading-awesome/MiniMax-H3-Swift | 3 / 2026-08-29 | BF16 resident | **no** (87.2 GB peak at 864×480×124) | ✓ | ✓ | ✓ `--keyframes img@N` | ✓ | ✓ | ✗ | ✗ | ? | CLI |
| ddalcu/mlx-serve (Zig + Swift) | 1,749 / 2026-10-05 | H3 4-bit "26 GB RAM", 8-bit 44 GB | borderline (needs `--skip-mem-preflight` on 32 GB per prior notes) | ✓ | ✓ | ? | ? | ? | ✗ | ✗ | ✓ (Turbo in pack) | HTTP `/v1/video` |

Wrappers over the h3.c binary (no engine of their own):
- skaiy/h3.c-studio: ★5, 2026-09-23. Web GUI, storyboard, chain-last-frame.
- Henninges/h3-studio: ★4.
- janishar/h3c-studio: Go, ★12.
- skaiy/wild-h3c-comfyui: "Wild H3C", ★6, 2026-09-24. Text-to-video and Ref2VA nodes, ≤9 images + 1 audio,
  **no reference-video input**, tested on a 128 GB MacBook Pro.
- james-see/ltx-video-mac: ★428, 2026-09-08. A Swift app that calls `./h3`, with a REST queue on :8420.
- cuijfboy/minimax_h3_on_m1_max: ★0, 2026-10-05. Deploy scripts that patch both studios to force
  `--ssd-streaming` on 32 GB.

[verified: READMEs and source at the URLs in §12]

---

## 3. Runtime details

### 3.1 antirez/h3.c (upstream)
- **Maintenance.**
  - 2,817★, 220 forks, MIT, created 2026-08-09, last commit 2026-08-11 ("Add original-BF16 SSD-streamed
    DiT mode").
  - The commit log is a dense 5-day sprint. Upstream has had no commits in 7 weeks, and antirez has posted
    no issue comments [verified: gh API].
  - Community fixes sit in about 30 open PRs and in forks.
- **What it is.** C plus Objective-C/Metal. Kernels compile at runtime (`MTLMathModeSafe`), so the offline
  Metal toolchain is not needed. Needs FFmpeg/FFprobe on PATH. Loads the official `FL2VA/` and `Ref2VA/`
  trees. Phases (Qwen encoder streamed per layer, then DiT, then VAEs) load and release separately
  [verified README].
- **Conditioning** [verified README and `h3_cli.c`]:
  - T2VA.
  - `--first-frame` and/or `--last-frame` (FL2VA).
  - Ordered `--ref-image` (≤9), `--ref-silent-video`, `--ref-video`, `--ref-video-audio`, `--ref-audio`
    (2-15 s, ≤3, total ≤15 s); ≤12 references in all.
  - References and first/last anchors are mutually exclusive.
  - No LoRA, no ControlNet, no init-video or strength, no masks, no mid-clip keyframes.
- **Frames and seed.**
  - `--frames N` rounds up to 5+17n; `--seconds` converts at 24 fps.
  - `--seed` (default 42).
  - Steps default to 20, with `--reuse` and `--layers` as speed knobs. Keep `--layers 50 --reuse 1` for
    quality.
- **Low-step quality.** The 4-step schedule scored 0.556 full-video SSIM against a 29-pass reference on the
  fox test [verified README].
- **32 GB evidence.**

  | Machine | Settings | Result | Source |
  |---|---|---|---|
  | M5 base MacBook Air 32 GB, fanless | 512²×22 f, 20 steps, `--layers 45 --reuse 2`, streamed | DiT 128 s; DiT peak 1.97 GiB; VAE peak 9.45 GiB | [reported: https://github.com/antirez/h3.c/issues/30, 2026-08-14] |
  | M1 Max 32 GB | 1344×768×124 f, 6 steps (folded Turbo), streamed | Denoise 5,180 s (≈863 s/step); total 5,485 s; peak footprint 12.71 GB; 0 swaps | [reported: https://github.com/cuijfboy/minimax_h3_on_m1_max benchmarks/bench-768p-124f.log, 2026-10-04] |
  | M1 Max 32 GB | 864×480×124 f, 6 steps | 1,377 s | [reported: same repo] |
  | M2 Max 32 GB | 480×864×124 f, 8 steps, streamed | DiT 1,694.5 s, RSS 1.5-4.4 GiB, VAE peak 9.4 GiB; **some prompts decode to noise** | [reported: https://github.com/antirez/h3.c/issues/72] |

- **Bigger-machine timings (scaling anchors).**

  | Machine | Settings | Result | Source |
  |---|---|---|---|
  | M5 Max 128 GB | 1344×768×124, 20 steps, streamed (BF16) | Denoise 2,176 s (109 s/step), wait-dominated | [reported: https://github.com/antirez/h3.c/issues/13] |
  | M5 Pro 24 GB | 960×544×124, 6 steps, streamed | Denoise 5:00, total 7:11, peak 11.6 GB | [reported: https://github.com/tgo-app-dev/vpipe docs/MINIMAX-H3.md] |
  | M4 Pro 24 GB | 1344×768×124, 6 folded steps | 75.5 min | [reported: https://github.com/antirez/h3.c/issues/51] |
  | M4 Pro 24 GB | 832×480×124, 6 folded steps | 19.4 min | [reported: same] |
  | M4 Pro 48 GB | 1280×704×124, blocked SDPA, streamed | 579 s per evaluation, 9.8 GB flat footprint | [reported: neokree] |

- **Quality evidence.**
  - Streamed BF16 is "byte-identical" to resident BF16 [verified README].
  - The M5 int8 default changes framing and fine detail, which is one reason to prefer streaming
    [verified README].
  - Issues #70 (mosaic) and #72 (noise) are open against it [reported].
- **Known limits.**
  - #47: the Qwen causal GQA keeps a whole score row in 32 KB of threadgroup memory, so the sequence must
    stay under ~7,700 tokens. A reference video adds ~1,000 tokens per second, so output with a video
    reference must stay ≤ ~90 frames (120 failed). `H3_MPS_GQA=1` caused system watchdog panics, and so
    did video + ≥2 images [reported: https://github.com/antirez/h3.c/issues/47].
  - #15/#67: "too large for kernel" on M3-class GPUs [reported].
- **Install.**
  - `make -j8`.
  - Disk: FL2VA tree ~144 GB (DiT 66 + Qwen 67 + VAE 10.4 + audio 0.6). Adding the Ref2VA DiT (+66 GB, with
    symlinks) totals **~210 GB, more than the 182 GB free**. Use an external SSD for one tree, or keep only
    Ref2VA [inference].
  - Streaming from an external drive costs I/O: 36 GiB per evaluation at 1.2 GB/s is ~30 s/step
    [reported: #18 comment]. That is ~10-15% on a 768p step on the M6 [inference].

### 3.2 h3.c forks with real changes (66 of 219 forks pushed after forking; 31 are ahead of upstream)
Found with `gh api repos/antirez/h3.c/forks` plus `compare/main...fork:main` [verified 2026-10-05].

- **neokree/h3.c** (★1, pushed 2026-09-24, M4 Pro 48 GB). This is the correctness fork.
  - Query-blocked DiT SDPA (`H3_SDPA_QUERY_BLOCK`, default 256).
  - A float64 oracle test.
  - Runtime LoRA on the `--ssd-streaming` path: ComfyUI, kohya and "convention-B" names; F32 pairs.
  - Resume an interrupted denoise from a checkpoint.
  - Overridable sigma shifts.
  - A 720p feasibility study ("4 evals with turbo LoRA is usable").
  [verified: commit list; docs/720p-blocked-attention.md, docs/lora.md]
- **LachlanStuart/h3.c** (★0, pushed 2026-09-08). Superset of upstream plus open PRs #1, #4, #7, #14, #34,
  #35, #44, #56, and:
  - Qwen GQA race fix and ConvRot text-refiner layout fix.
  - FP16 VAE encoder and decoder.
  - Euler/beta default sampler, plus RES.
  - Runtime acceleration adapters (ModelTC 4/8-step at 544/768p, PAI Acc 8-step).
  - Inline latent upscale (needs a Python sidecar for the upscaler).
  - Hybrid frame anchors with references.
  - Audio-only output.
  - **`--refine-video PATH`, `--restart-steps N`, `--restart-schedule-steps M`**: VAE-encodes an MP4, mixes it
    with seeded noise at the restart sigma, and runs the last N transitions.
  - Restart requires `--freeze-audio`, an audio stream in the source (≥ one 800-sample hop), the final
    canvas (no render-width) and H.264 output. Its validation does not forbid `--ref-image`.
  - The README calls it "experimental" and built for high-res restart refinement, not CG-to-photoreal
    [verified: README change map, main.c L44-47, h3.c L649-712]. Still name-gated on "M5" [verified].
- **JunzoKamahara/h3.c → h3c-app** (app ★1, pushed 2026-10-05). Native SwiftUI app on a `libh3.a` fork:
  - Model downloader, LoRA library (≤8 stacked, all formats, applied on the GPU as weights stream).
  - Three compute modes: int8 attention cache (~18 GiB file), resident, or SSD streaming.
  - Speed presets.
  - Optional ccv int8 FlashAttention "fast mode" (M5 only; 1.44× on a 768²×15 s clip).
  - int8 video VAE on M5 (46 dB vs F32).
  - HTTP API on 127.0.0.1:8420.
  - M5 24 GB timings: 512²×5 s×20 steps in 5:59 standard, 512²×15 s in 30:08 [reported].
  - **API limits:** fixed `size_profile` values (256², 512², 672×384, 384×672, or 1344×768 rendered at
    672×384 and upscaled); `seconds` 1-15 as integers; first/last and references mutually exclusive.
  - Not suitable for our canvas.
  [verified: https://github.com/JunzoKamahara/h3c-app README and GenerationModels.swift]
- **neysay/h3.c** (2026-09-26): `--lora` (≤8; native, diffusers and FastH3 delta layouts) *not with
  `--ssd-streaming`*; `--shift`; `--ref-video-size auto|match`; reference-video rotation and truncation
  fixes; JSON events; reproducible settings sidecars ("replaying a sidecar … byte for byte") [verified README].
- **QuixiAI/h3.c** (★4, 2026-08-25): native in-place GGUF Metal GEMM (unsloth GGUF), a CUDA backend, and an
  `h3 ui` queue with resume. Benchmarked on an M3 Ultra and RTX 3090s [verified README].
- **yangweijie/h3.c** (2026-09-17, Chinese commit log):
  - Turbo LoRA merge, ModelScope int8 ConvRot weights, int6, VAE streaming.
  - First-block cache, windowed SDPA mask, FlashAttention kernel.
  - VDN-H3 multi-adapter, persistent conditioning cache.
  - A 15 s memory-wall diagnostic with segmented generation, two-stage latent upscaling, and a ComfyUI
    bridge.
  - Unreviewed and large (252 files) [verified commit list].
- Smaller forks:
  - nunez: `h3_server`, launchd plist, Turbo, Ref2VA API.
  - ldoroshe: ComfyUI/"graft" checkpoints, selectable sampler.
  - Shedrackeze002/h3.c-int8: Comfy single-file int8 loader.
  - janishar: denoising previews.
  - Backends: matrixfede, SimeoneVilardo and JustLoveBen (CUDA); zihaomu (ROCm); luffydream (MACA).
  - maderix/h3.c-ane: every DiT block as an ANE MIL graph; T2V only; 24 GB M4, 2.1 GB RAM, 8.5 min for 4 s
    at 6 steps; a PoC.
  - teslamint (ANE docs).
  [verified: compare API]
- **No fork implements Fun ControlNet, VACE-style control, mid-clip keyframes or masks**
  [verified: commit messages of all 31 ahead forks; `gh search issues controlnet` on antirez/h3.c returned
  nothing].

### 3.3 vpipe (tgo-app-dev/vpipe)
- **Maintenance.** C++20 pipeline engine with its own Metal H3 kernels: transformer .cc 360 KB, video VAE,
  audio VAE, reference encoder, VDN branch. Apache-2.0, ★186, signed .dmg (v0.1.80, 2026-09-29) or CMake
  build. H3 bugs were fixed within 1-3 days:
  - #5: 768p VAE tail-frame band.
  - #2: SwiGLU order.
  - #23: Ref2VA image refs reserving video rows.
  - #10/#4: BF16 residency.
  [verified: issues]
- **Weights and memory.**
  - Recommended path: quantize once to 8-bit (~65 GB kept for FL2VA, +60 GB for Ref2VA; ~180 GB peak while
    preparing). The unquantized BF16 Comfy repack also runs, streamed.
  - "Adaptive residency" keeps as many blocks as free RAM allows.
  - Refuses a forward rather than thrash. Activation scratch is ~7.5-8 GB at 1344×768×124 (38-41k rows)
    [verified docs; reported #3].
- **Conditioning** [verified: docs/MINIMAX-H3.md]:
  - FL2VA first+last.
  - Ref2VA: ≤9 images, ≤3 clips, ≤3 soundtracks. A reference clip is truncated to the generated length and
    by default resized to a 1344×768 canvas, where it takes 58% of rows in their example.
  - "Ref2VA-like" (references on FL2VA weights).
  - Four-part 40 s extension chain written lossless.
  - Runtime LoRA, including Civitai/ai-toolkit formats; LoRA-format issue #34 open.
  - FP8 checkpoints, HyperFlow 8-step, VDN linear branch.
  - Opt-in lossy speedups: `i8_gemm`, `sage_attn`, `sol_attn`, `motion_cache`, ANE tiers.
  - No ControlNet, no init video.
- **Timings.**
  - M5 Air 16 GB, 960×544×124, 5 Turbo steps: 11:25 [reported, docs].
  - M5 Pro 24 GB: 5:00 [reported, docs].
  - M3 Pro 18 GB: FL2VA 8-bit 1280×736×56×16 steps ≈ 71 min; Ref2VA 1280×736×107×16 steps ≈ 6 h 47 min
    [reported: https://github.com/tgo-app-dev/vpipe/issues/17].
- **Quality.**
  - Clean fur where h3.c showed a mosaic [reported: h3.c #70].
  - A 4-bit Laplacian sharpness of 227 vs 422 for mlx-serve 4-bit [reported: vpipe #3]. The author notes
    sharpness depends on Turbo and focus. Use 8-bit or BF16 for finals [inference].
- **M6.** `i8_gemm` is for "matrix-core GPUs (M5 and newer)". How it detects the M6 was not checked
  [unverified].

### 3.4 stable-diffusion.cpp (leejet)
- **Support.** H3 is in core: `src/model/diffusion/minimax_h3.hpp` (1,186 lines) plus video and audio VAEs
  [verified]. Flags:
  - `--init-img` and `--end-img` (I2VA/FL2VA).
  - `-r/--ref-image`, `--ref-video` (a directory of frames, 24 fps), `--ref-video-audio`, `--ref-audio`.
  - `--video-frames` rounds up to 17k+5; width and height round up to multiples of 32.
  - LoRA via `<lora:name:w>` with `--lora-model-dir`.
  [verified: https://github.com/leejet/stable-diffusion.cpp/blob/master/docs/minimax_h3.md]
- **Not supported:** keyframes combined with references, and `control_frames` ("MiniMax-H3 control_frames
  are not implemented"). The video `strength` is used only for LTXAV conditioning [verified:
  src/pipeline/video.cpp L485-510, L750].
- **Mac evidence.** On an M5 Max, H3 runs with the Metal tensor API on: 22 f at 864×480, 20 steps in ~2 min
  [reported: https://github.com/leejet/stable-diffusion.cpp/issues/1990]. No 32 GB Mac report found.
- **Quality.** #1871 "poor video and audio quality" on CUDA Q4_K_M at 1280×768; a commenter said switching
  from ggml-org to leejet/ggml fixed it [reported]. 2026-09 fixes include text-conditioning graph cuts,
  mmapped weights through Metal buffers, and audio sampling [verified commit log].
- **Fit.** A GGUF Q6_K/Q8_0 pruned DiT (16.6/21.4 GB) plus activations is a tight fit for resident sampling
  in 26.8 GB [inference]. It does not take reference video as MP4 (frame folders only).

### 3.5 Draw Things
> Superseded and corrected by `DRAW_THINGS.md` (2026-10-05). In short: i6x was removed and i4x (25.9 GB) added; the
> CLI produces noise on M5 GPUs under macOS 27; strength < 1 replicates the canvas still across all frames.

- **Support.** H3 since 26.0910.1 (2026-09-11, with LoRAs and TeaCache). 26.0924.0 (2026-09-25) added Sol
  Attention and a SpinQuant 4-bit S variant [verified: https://drawthings.ai/downloads/].
- **Usage** [verified: https://x.com/drawthingsapp/status/2099511868935254079, read in the research browser]:
  - Canvas = first frame, Moodboard = last frame. T2VA, I2VA and FL2VA.
  - Ref2VA takes images through Canvas and Moodboard as `<Picture N>`.
  - No last-frame-only mode. Audio references were not supported at the post's date; the CLI now has
    `--audio` for Ref2VA.
- **Code.** In `MiniMaxH3.swift` the rotary layout covers reference images and reference audio only, with
  **no reference-video rows and no control branch**. In `LocalImageGenerator.swift`, FL2VA takes the canvas
  plus at most one shuffle (the last frame) [verified: draw-things-community
  Libraries/SwiftDiffusion/Sources/Models/MiniMaxH3.swift, LocalImageGenerator L1170-1230, L3620-3660].
- **Files** [verified: HF API drawthingsai/MiniMax-H3]:
  - FL2VA/Ref2VA DiT: i6x 27.3/30.4 GB, i8x 34.4 GB, q6p 30.2 GB, q8p 35.0 GB.
  - Qwen 50-layer i8x 26.6 GB; VAE f16 5.5 GB.
  - SpinQuant 4-bit is not on HF.
- **Bugs.**
  - #130: reproducible MFA precondition-failure crash with the 6-bit FL2VA model in both CLI and GUI on an
    M4 Pro 48 GB, v26.0910.1, open.
  - #131: gRPC audio hints decoded as Float16, so audio references return an empty result, open.
  [verified: https://github.com/drawthingsai/draw-things-community/issues/130, /131]
- **Scripting.** `draw-things-cli generate --model … --image first.png --image ref2.png --frames N
  --width/--height (multiples of 64) --seed --strength --audio`. A gRPC server also exists [verified:
  Apps/DrawThingsCLI/DrawThingsCLI.swift].
- **No public precision-vs-BF16 data for H3.**

### 3.6 mere.run (sawfwair/mere-run)
- **Packages.**
  - Compact FL2VA BF16 ("maximum fidelity"), Q8, legacy Q4, FastH3 Q8; Ref2VA Q8 only, described as "8-bit
    is the published Ref2VA quality floor".
  - Bundled source-bound AdaLN caches, so the 13B AdaLN branch is skipped.
  - Weights resident: "MacBooks below 96 GiB keep quantized weights resident by default".
  - H3 adapters require `--h3-weight-mode resident-bf16`.
  [verified: docs/runtime/video.md]
- **Frame-indexed keyframes.** `--h3-frame FRAME:PATH` adds an FL2VA keyframe "at an exact zero-based output
  frame", up to the "released 12-frame condition limit". `--h3-window-frames/-overlap` gives resident
  long-form generation [verified].
- **Evidence.** Q4 FL2VA at 512²×56×31 steps took 18:54 at a 27.8 GB peak on an M4 Max 128 GB; Ref2VA Q8
  at 512×320×124 took 1,724 s [reported: HF cards Sawfwair/MiniMax-H3-FL2VA-MLX-4bit, -Ref2VA-MLX-8bit].
- **32 GB.** Not shown, and doubtful for Ref2VA Q8 (21 GB DiT resident + activations) [inference].

### 3.7 WeeTodd Studio (H3 Fun ControlNet in Swift)
- **Code.** `integrations/weetodd-mlx/Sources/H3MLX/H3FunControl.swift` (234 lines), `H3FunControlLayout`
  (134) and `H3FunControlMedia` (88). It supports v1 (5 blocks) and v2 (10 blocks) injection layouts,
  strength 0-1, audio rows suppressed [verified source].
- **Recipe limits.** `components.task="t2va"` with exactly one preprocessed Canny/depth/HED/MLSD/pose video.
  Cached, sparse, VDN and layer-thinned combinations "fail closed" [verified README L1282-1288]. So **no
  Ref2VA identity references with control** in the native path.
- **One run.** Direct 384×256×73 Canny, 4 Euler evaluations, no Turbo: 663 s at an 11.8 GB peak. "Proves
  execution rather than approved control quality" [reported, README L427-433; host not stated per run].
- The project is mostly Python plus Swift (★13, pushed 2026-10-05). Treat it as a reference implementation.

### 3.8 Others (brief)
- **loading-awesome/MiniMax-H3-Swift** (★3, 2026-08-29): needs 96 GB+ (87.2 GB peak at 864×480×124). Has
  `--keyframes b.png@48` [verified README]. Not for us.
- **ddalcu/mlx-serve** (★1,749, Zig + Swift): H3 4-bit "26 GB RAM (40 GB download)", 8-bit 44 GB
  [verified README]. An 8-bit M5 Max 1344×768×124×30-step run: 26:39 at a 71.4 GB peak
  [reported: https://note.com/tamilab/n/n90d2348f81ee].
- **TensorFold H3 pack** (drowzeys, ★21): Python on ashhart/TensorFold. "128 GB+ of memory, measured on
  256 GB only" [verified README]. Not native, not 32 GB.

---

## 4. Conditioning capability (what our pipeline needs)

| Need | h3.c (+forks) | vpipe | sd.cpp | Draw Things | mere.run | WeeTodd Swift |
|---|---|---|---|---|---|---|
| Exact frame count | 17k+5 rounded up; trim | same | same | `--frames` | same | same |
| First + last frame | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Frame-indexed guide images | ✗ | ✗ | ✗ | ✗ | **✓ ≤12** | ✓ (keyframes) |
| Frame-indexed guide clips (AddGuide-style) | ✗ | ✗ | ✗ | ✗ | windows only | ? |
| Ref2VA images (identity) | ✓ ≤9 | ✓ ≤9 | ✓ | ✓ | ✓ (Q8) | ✓ |
| Ref2VA reference **video** | ✓; with h3.c, output ≤~90-107 f (#47) | ✓ ≤3; truncated to output length | ✓ frame folders | ✗ | ✓ | ✓ |
| Audio references | ✓ (discard output audio) | ✓ | ✓ | CLI `--audio` (gRPC bug #131) | ✓ | ✓ |
| Fun ControlNet depth/pose (dense) | ✗ | ✗ | ✗ (rejected) | ✗ | ✗ | **experimental, T2VA only** |
| Denoise<1 / video init | **LachlanStuart `--refine-video` only** | ✗ | ✗ | first-frame strength | ✗ | ✗ |
| Masks / inpaint | ✗ | masked inserts? (not verified) | ✗ | ✗ | ✗ | ? |
| LoRA (Turbo, Realism-People, Character-Swap) | neokree (streaming), h3c-app (all modes), neysay (resident only) | ✓ runtime | ✓ | ✓ | adapters, resident BF16 | ✓ |
| Full fine-tune checkpoints (Viggle-Animate) | not supported (Viggle needs a frozen-embedding input path) | not found | not found | not found | not found | not found |
| Seed / determinism | `--seed`; nondeterministic at large canvases (MPSGraph attention), GQA race | "same seed ⇒ same clip" | `--seed`, `--rng cpu` | `--seed` | `--seed` | recipes |
| Overnight 62-shot queue | CLI loop; neysay JSON events; neokree resume; studios | `vpipe --launch` per JSON graph; host API | `sd-cli` loop | `draw-things-cli` loop / gRPC | CLI / API | headless worker |

Viggle row: [inference from source review; no native port found by search].

---

## 5. M6 estimates for our film [inference]

Assumptions:
- h3.c on the M6 takes the MPSGraph BF16 path (§1.1) with `--ssd-streaming`, layers 50, reuse 1.
- MPSGraph matmuls use the M6 Neural Accelerators about as well as on an M5 Pro running streamed h3.c.
  The M5 Pro core count was not stated.
- Two anchors:
  - (a) M5 Pro: 960×544×124 at 50 s/step. Scaled to 12 cores, ≈67-83 s/step.
  - (b) M5 Max 40-core: 1344×768×124 at 109 s/step. ×40/12 gives ≈363 s/step.
- From 960×544 to 1344×768 at 124 f, rows grow 18.9k → 37.3k. With ≈60/40 MLP/attention at the smaller
  size, the cost grows ≈2.75×.

| Canvas × 124 f | s/step on M6 | 20 steps (base) | 8 steps (768p Turbo LoRA) | Film, 62 shots, ×1.1 for long shots |
|---|---|---|---|---|
| 1344×768 | ≈185-365 | ≈62-122 min | ≈25-49 min | 20 steps ≈ 70-140 h (**7-14 nights**); 8 steps ≈ 28-56 h (**3-6 nights**) |
| 864×480 | ≈50-62 | ≈17-21 min | ≈7-8 min | 20 steps ≈ 19-24 h (**2-3 nights**) |

Not included: Qwen streaming (seconds to a minute per clip), video VAE decode (283 s at 768p×124 on the
M1 Max), and retakes.

Memory at 768p:
- ~10-13 GB process footprint at 124 f with streaming and blocked SDPA [reported: neokree, cuijfboy].
- At 209 f (≈62.5k rows), blocked SDPA scores are ~1.8 GB per block pass, and activations roughly double,
  so ≈15-20 GB [inference]. Under the 26.8 GB ceiling.

The fan-cooled Mac mini should hold clocks. Let the display sleep: h3.c encodes a whole denoise step into
one or two command buffers, and a GPU-watchdog kill was seen when two instances ran [reported: #72]. Set
`H3_DIT_COMMAND_BLOCKS` to split further [verified env var].

---

## 6. Driving H3 from our Blender render, natively

From strongest to weakest structure lock:

1. **Dense control (Fun ControlNet).**
   - Natively, only WeeTodd's experimental T2VA path exists. To get control *and* identity references
     together, the options are ComfyUI core (MPS, unproven on Mac; see `../MAC_RUNTIMES.md`) or a port to
     h3.c/vpipe (§8).
   - Blender gives exact depth, pose and Canny/outline passes. Frame i of the control drives frame i of the
     output; the control is trimmed or its last frame held to the target length [verified: ComfyUI
     `_fit_frames`].
2. **Partial-denoise video-to-video from the EEVEE beauty pass** (LachlanStuart `--refine-video`).
   - Frame-exact by construction: the latent comes from the render itself.
   - The `N/M` ratio is the denoise knob. Low keeps CG structure *and* the CG look; high gets photoreal but
     drifts.
   - Can likely be combined with `--ref-image` identity sheets on the Ref2VA tree (validation allows it;
     untested).
   - The source MP4 needs an audio track (add silence).
   - ★0, one developer, not built for this purpose. Test before trusting [inference].
3. **Sparse frame-exact keyframes.**
   - Restyle a Blender frame every ~12-24 frames with an image model and pin each at its index: mere.run
     `--h3-frame`, up to 12 per window.
   - Timing is locked at the keys; motion in between is the model's.
   - Not available in h3.c (first/last only), vpipe, sd.cpp or Draw Things.
   - Adding arbitrary-index keyframes to h3.c is a smaller change than ControlNet. FL2VA condition rows
     already exist for first and last [inference].
4. **First + last frame only** (every runtime): exact at the ends; no lock in between.
5. **Ref2VA with the render as `<Video 1>`.**
   - In-context only: the reference sits before the target on the RoPE time axis and is not pixel-bound
     [verified in the H3_OPEN_WEIGHTS notes].
   - h3.c caps the output at ~90-107 frames with a video reference (#47).
   - vpipe resizes reference clips to a 1344×768 canvas, which costs most of the token budget.

Frame counts: render each shot to its 17k+5 length (or the next one up), generate that length, and trim
by index. All runtimes round up, so a request already on the grid is exact.

---

## 7. Precision and quality evidence (all H3, Mac or MLX)

| Comparison | Result | Tag |
|---|---|---|
| h3.c streamed BF16 vs resident BF16 | byte-identical (2 checks) | [verified README] |
| h3.c M5 int8 MLP/QKV vs BF16 | same subject and motion; "small edge and fur details can differ", "quantized attention can change framing" | [verified README] |
| h3.c int8 TensorOps on M4 Max vs MPS BF16 | 21 dB, image shifted | [reported: JunzoKamahara commit] |
| h3c-app int8 VAE vs F32 | 46 dB | [reported README] |
| MLX 8-bit vs BF16 (256², teacher-forced) | 27.6 dB, "near-identical"; 4-bit 22.0 dB, "artifacts visible"; 3-bit destroyed | [reported: pipenetwork card, via H3_OPEN_WEIGHTS] |
| Sawfwair Ref2VA | 8-bit is the lowest precision meeting their quality bar | [reported: HF card] |
| h3.c BF16 vs vpipe 8-bit, 1344×768 fur | h3.c rectangular mosaic; vpipe clean strands | [reported: h3.c #70] |
| vpipe 4-bit vs mlx-serve 4-bit | Laplacian 227 vs 422 (sharpness, not fidelity) | [reported: vpipe #3] |
| h3.c folded Turbo vs mlx-serve 4-bit | fold judged more natural; mlx over-sharpened halos | [reported: h3.c #51] |
| Turbo at 6 steps vs standard 20 | more artifacts in eyes and fingers; "for close-up faces / finals I stay on Standard" | [reported: h3.c #51 comment] |

Bottom line [inference]: for faces in our medium shots, use BF16 streamed (h3.c patched, or vpipe BF16) at
20+ steps, or 8-bit as the fallback. Keep Turbo for drafts.

---

## 8. Porting Fun ControlNet-Union to a native engine

**Reference implementations.**
- ComfyUI core [verified: https://github.com/Comfy-Org/ComfyUI master, 2026-10-05]:
  - `comfy/ldm/minimax/controlnet.py`: **87 lines**. `MiniMaxH3FunControl` = `control_proj_in` (F32
    Linear, 49×(1·2·2) → 5376), N `ControlDiTBlock`s (an ordinary H3 `DiTBlock` plus `after_proj`; block 0
    adds `before_proj`), injection layers (0,10,20,30,40) for v1 and every 5th layer for v2.
  - `comfy_extras/nodes_minimax_h3.py` L405-637 (**~230 lines**): `MiniMaxH3FunControlPatch` and
    `…BlockPatch` and the `MiniMaxH3FunControlNetApply` node.
  - `nodes_model_patch.py`: ~25 lines for loading and curve-basis detection.
- WeeTodd Swift: **456 lines** (§3.7). Python MLX `src/minimax_h3_mlx/controlnet.py`: 273 lines.

**Algorithm** [verified from Comfy code]:
1. VAE-encode the control video to the exact target latent shape (24 channels). Add an optional mask
   channel and a masked-source latent (24 channels) for inpaint, giving 49 channels. Without inpaint the
   extra channels are zero.
2. Patchify the control latent. Rows for references, keyframes and text get zero control.
3. At block 0, take the block's *input* stream `h`. Replace the image rows with
   `control_proj_in(control_rows)`, then `c = before_proj(c) + h`.
4. After base block L_i (i-th injection layer), run control block i on `c` with the same timestep
   modulation, mod segments and RoPE. Then `skip = after_proj(c)`; zero the audio rows;
   `img += strength * skip`.
5. Apply only inside a sigma window (`sigma_start`/`sigma_end`).

**h3.c work items** [inference]:
1. Load v1 (6.81 GB) or v2 (13.55 GB) alibaba-pai safetensors. Their full `adaln_proj` per control block
   must go through h3.c's AdaLN precompute. Alternatively, stream control blocks the same way the DiT is
   streamed.
2. Encode the control video through the existing video-VAE encoder (already used by
   `--ref-silent-video`/`--first-frame`) at target geometry.
3. Add F32 `control_proj_in` and BF16 `before/after_proj` linears with the existing tiled kernels.
4. Add a hook in the DiT block loop with a second hidden stream (+N×5376 BF16 ≈ 0.4-0.7 GB at 768p), using
   h3.c's packed-row maps for the video, audio and reference row ranges.
5. Add CLI flags: `--control-video`, `--controlnet`, `--control-strength`, `--control-sigma-range`.
6. Validate: per-block parity against PyTorch CPU on one block's real weights (fits in RAM). Then the
   "control honoured" A/B: a wrong control must change the clip.

Size: ~600-1,200 lines of C/Objective-C, probably no new Metal kernels; 1-2 weeks of careful work. Runtime
cost: +5 or +10 block forwards per step (+10%/+20%). Main risks: the AdaLN-curve vs full-AdaLN variants,
and Ref2VA row layout.

**Where to land it.**
- neokree's fork already has blocked SDPA and streaming LoRA. It is the right base for h3.c.
- vpipe already injects a side branch (VDN) into its transformer, and its maintainer is responsive. Asking
  upstream for Fun ControlNet is cheap [inference].

---

## 9. Pre-flight checklist for any native H3 night on this M6 [inference]
1. Use a fork with **query-blocked SDPA**. Run neokree's float64 SDPA oracle on the M6 at N = 9k, 15k, 37k
   and 63k.
2. Add the GQA race fix (PR #63) and the control-token PR (#56), or use the LachlanStuart fork's versions.
3. Use the official sharded weights only. Ref2VA needs the exact tree (#36). Plan disk: 210 GB for both
   trees vs 182 GB free.
4. Run `--ssd-streaming` (BF16). Watch the real footprint (`footprint -p`), not `--profile peak=`.
5. QA-gate every clip: frame count, no grid noise (h3.c #72), no mosaic in hair, cloth or rain (#70),
   last-frames band check (vpipe #5 class), and seed reproducibility on a small canvas.
6. With a reference video in h3.c, keep the output ≤90 frames, or the Qwen encoder aborts (#47).
7. Let the display sleep; run one instance at a time (watchdog, #72).

---

## 10. Hype and risk flags
- **RobZombAI/H3MLX** (★24): "Master Suite", "symplectic flow matching", "100% Fixed"; derived from h3.c
  `8974cc0`. Treat as hype [verified README tone; matches the H3_COMMUNITY_TOOLS flag].
- **cuijfboy/minimax_h3_on_m1_max** (★0, 2 days old): useful real 32 GB logs, but it also scripts paid
  official API nodes (Context-IR, 2K). Avoid those per project rules [verified README].
- **yangweijie/h3.c**: a 252-file, mostly AI-driven change set with no review; mine it for ideas only.
- **LachlanStuart/h3.c** `--refine-video`: off-label for CG-to-photoreal; one developer, 0★.
- **h3c-app**: polished signed app, but canvas-limited. Its int8 cache on an M6 would trade fidelity
  [inference].
- **Upstream h3.c**: high adoption, no maintainer activity since 2026-08-11. Several silent-corruption
  classes are open (§1.2-1.3).
- **Draw Things H3**: crash on M4 Pro 6-bit (#130) and audio-reference gRPC bug (#131) open, ~2 weeks old.

## 11. Gaps (not verified)
- No H3 run on any **M6** in any runtime. Every M6 number is scaled.
- How MPSGraph lowers SDPA on `applegpu_g18g` (M6), and whether it hits the M4 Pro or Ultra thresholds.
- Whether vpipe and h3c-app treat the M6 as M5-class.
- Whether `--refine-video` works with `--ref-image` and `--ssd-streaming` together (the code permits it;
  untested).
- Draw Things H3 quality vs BF16, and its speed on M5/M6.
- sd.cpp H3 on a 32 GB Mac.
- No public Mac run of H3 + Fun ControlNet with identity references.

## 12. Sources (read 2026-10-05)
- h3.c: https://github.com/antirez/h3.c (README, h3_gpu.m, h3_dit.c, h3_cli.c, main.c); issues
  https://github.com/antirez/h3.c/issues/13, /15, /16, /17, /18, /28, /30, /36, /37, /41, /47, /51, /52,
  /67, /70, /72; PRs /pull/4, /14, /55, /56, /63, /64
- Forks:
  - https://github.com/neokree/h3.c (docs/720p-baseline.md, docs/720p-blocked-attention.md, docs/lora.md)
  - https://github.com/LachlanStuart/h3.c (README, main.c, h3.c)
  - https://github.com/JunzoKamahara/h3.c (commit "Gate Metal 4 fast paths on capability")
  - https://github.com/neysay/h3.c, https://github.com/QuixiAI/h3.c, https://github.com/yangweijie/h3.c,
    https://github.com/nunez/h3.c, https://github.com/maderix/h3.c-ane
  - fork compare API for all 66 pushed forks
- Apps and wrappers: https://github.com/JunzoKamahara/h3c-app (README, GenerationModels.swift, h3_gpu.m) ·
  https://github.com/skaiy/h3.c-studio · https://github.com/skaiy/wild-h3c-comfyui ·
  https://huggingface.co/MiniMaxAI/MiniMax-H3/discussions/109 · https://github.com/cuijfboy/minimax_h3_on_m1_max
  (README, benchmarks/*.log, patches/*) · https://github.com/james-see/ltx-video-mac ·
  https://github.com/Henninges/h3-studio · https://github.com/janishar/h3c-studio
- vpipe: https://github.com/tgo-app-dev/vpipe (README, docs/MINIMAX-H3.md, issues #2-#48)
- sd.cpp: https://github.com/leejet/stable-diffusion.cpp (docs/minimax_h3.md, src/pipeline/video.cpp,
  src/model/diffusion/minimax_h3.hpp, issues #1871, #1952, #1990, commit log)
- Draw Things: https://drawthings.ai/downloads/ · https://x.com/drawthingsapp/status/2099511868935254079 ·
  https://github.com/drawthingsai/draw-things-community (MiniMaxH3.swift, LocalImageGenerator.swift,
  DrawThingsCLI.swift, .agents/skills/use-drawthings-cli/SKILL.md, issues #130, #131) ·
  https://huggingface.co/drawthingsai/MiniMax-H3
- mere.run: https://github.com/sawfwair/mere-run (README, docs/runtime/video.md) ·
  https://huggingface.co/Sawfwair/MiniMax-H3-FL2VA-MLX-4bit · https://huggingface.co/Sawfwair/MiniMax-H3-Ref2VA-MLX-8bit
- WeeTodd: https://github.com/wee-todd/WeeTodd-Studio (README; H3FunControl*.swift;
  src/minimax_h3_mlx/controlnet.py)
- Others: https://github.com/loading-awesome/MiniMax-H3-Swift · https://github.com/ddalcu/mlx-serve ·
  https://github.com/drowzeys/keys-Mac-TensorFold-MiniMax-H3-MLX · https://github.com/RobZombAI/H3MLX ·
  https://note.com/tamilab/n/n90d2348f81ee
- ComfyUI reference: https://github.com/Comfy-Org/ComfyUI (comfy/ldm/minimax/controlnet.py,
  comfy_extras/nodes_minimax_h3.py, comfy_extras/nodes_model_patch.py) ·
  https://huggingface.co/alibaba-pai/MiniMax-H3-Fun-Controlnet-Union (6.81 GB) · -2.0 (13.55 GB) ·
  https://huggingface.co/Viggle/Viggle-Animate
