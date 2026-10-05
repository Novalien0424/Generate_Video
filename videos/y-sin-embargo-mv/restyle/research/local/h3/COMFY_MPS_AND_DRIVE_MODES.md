# H3 in ComfyUI on PyTorch MPS (32 GB), and which conditioning mode turns our Blender film photoreal

Research date: 2026-10-05. Extends `../H3_OPEN_WEIGHTS.md`, `../H3_COMMUNITY_TOOLS.md`, `../MAC_RUNTIMES.md`,
`../LOCAL_ROUTE_REPORT_2026-10-05.md` and `../REVIEW_FABLE_2026-10-05.md`; it does not repeat them.
Nothing was downloaded (no weights), installed or run. Read: GitHub source/issues via `gh`, HF API and model cards,
raw files, two public ComfyUI workflow JSONs (Mickmumpitz free post, Bambushu), YouTube metadata and captions via
yt-dlp (`--skip-download`). Scratch copies: `/private/tmp/claude-501/.../scratchpad/{bambushu,comfy,asfp8,yt,...}`.

Tags: **[verified: URL]** read in the primary source; **[reported: URL]** someone's claim I could not reproduce;
**[inference]** my reasoning. Machine: Mac mini M6 base (`sysctl machdep.cpu.brand_string` = "Apple M6"
[measured-local]), 12-core GPU, 32 GB, 26.8 GB GPU working-set ceiling, macOS 27.0.

---

## 0. TL;DR

**Best conditioning mode for this film (evidence-weighted, still untested on any Mac):**
"hybrid" **Ref2VA checkpoint + Fun ControlNet-Union 2.0 driven by our exact Blender depth (plus a rig-drawn pose
pass on character shots) + 3-6 reference pictures** (age-specific character sheet, a face close-up, Uncle Hai's sheet,
and a photoreal "look plate" of the shot made with FLUX.2 Klein from the beauty frame). Then a **FaceRefine** pass on
medium shots and **NativeAudioLock** (vocal stem locked into the audio latent) on singing shots.
- Why: it is the only mode with a frame-aligned structural lock (control latent is forced to the target latent shape
  [verified: nodes_minimax_h3.py `_encode`]), it adds no reference-video tokens (cheapest on a Mac), references still
  work on top of the control [verified: ComfyUI 02aa7078 "Allow using references with MiniMax-H3 Fun Union"], and
  the source's CG faces never enter the model (depth/pose carry no face).
- Runner-up and A/B partner: **Mickmumpitz's recipe** (Ref2VA, render as `<Video 1>`, no ControlNet; §2.2). It gives
  more holistic adherence (hair, expression, background follow the source [reported: note.com sepiablue]) but doubles
  the token count on a Mac, follows the camera as guidance, not a lock, and risks copying CG faces if we feed EEVEE
  beauty instead of clay.
- Not for us: Viggle-Animate (it "won't replace your background", so a CG set stays CG [reported: Fuzz Puppy]),
  seitanism fractional V2V (tuned on live footage; CG residue risk), FL2VA + keyframes alone (no structure between keys).

**ComfyUI-MPS 32 GB recipe (inferred, nobody has run H3 + Fun ControlNet on a Mac):** ComfyUI master at or after
2d6b7328 (2026-10-01), torch 2.13/2.14, city96 ComfyUI-GGUF at 6ea2651 + `gguf==0.18.0`, ComfyUI-AppleSilicon-FP8
1.3.4 (mtlflashattn), KJNodes. DiT **Abiray Ref2VA-Pruned Q5_K_M (14.07 GB)** + **Fun CN 2.0 pruned int8_convrot
(4.53 GB)**, or Q4_K (11.4) + CN 2.0 bf16 (8.38) if int8 fails. TE realrebelai Qwen3-VL Q4_K_M GGUF (14.6 GB, own
phase). Video VAE fp16. **20 steps, no Turbo, no EasyCache/Spectrum/sparse attention**, sigma shift 12/3, 864x480,
`--use-pytorch-cross-attention --cache-none --disable-smart-memory`. Expected sampling peak about 23-26 GB at
864x480x124-209; 1344x768x124 is borderline; 1344x768x209 is not realistic on 32 GB. About 45-55 min per 124-frame
clip at 480p, so roughly 4-5 nights per film pass [inference]. Main risks: no Mac run of the ControlNet exists;
macOS 27 temporal jumps at 17-frame boundaries (Bambushu #2); multi-frame VAE encodes silently ignored on MPS
(#16673, likely the MPSGraph pad bug, which our macOS 27 probe did not reproduce).

---

## 1. Part 1: ComfyUI on PyTorch MPS for H3

### 1.1 Bambushu/minimax-h3-mac, read in full (README, RELEASE_VALIDATION, WORKFLOWS, installer, 2 issues, history)

29 stars, MIT, created 2026-08-07, last push 2026-09-15, releases v2026.09.15 and v2026.09.15.1
[verified: https://github.com/Bambushu/minimax-h3-mac].

**Hardware and stack.** 48 GB M5 Pro, MPS. Main install ComfyUI `0a33ed6c` (v0.34.0 + 11 commits), frontend
1.51.9, torch 2.13.0; clean-install check on the v0.34.0 tag with torch 2.14.0. Node packs pinned: ComfyUI-GGUF
**city96 6ea2651** (not leejet's fork) with `gguf==0.18.0` ("IMPORT FAILED without this exact version"),
ComfyUI-AppleSilicon-FP8 74734a1, PlagueKind-Nodes aaec055, comfyui-obvpm 704fe3e, Motion-Context 5335715,
ClipProj c01ba8f. "Smaller-memory Macs have not been validated." [verified: README, RELEASE_VALIDATION.md]

**Launch:** `ASFP8_INT8_EXT=1 python main.py --port 8288 --reserve-vram 10 --cache-none --disable-smart-memory`;
"H3 loads three models in sequence and never needs two at once, hence the memory flags." Note: **no**
`--use-pytorch-cross-attention` [verified: README at 46054af3 and current].

**Current default (Parasyte lane):** DiT `MiniMax-H3-FL2VA-Pruned-Q5_K_M.gguf` (Abiray, 14.1 GB) via
`UnetLoaderGGUF`; TE `qwen3vl-32B-MiniMax-H3-Q4_K_M.gguf` (realrebelai, 14.6 GB) via `CLIPLoaderGGUF` type
`minimax`; video VAE fp16 5.2 GB; audio VAE fp32 0.6 GB (≈37 GB disk). Parasyte Turbo LoRA strength 1.5 →
`H3AdaLNLoRAFix` mode `strip` (drops 51 `adaln_proj` keys the pruned GGUF lacks) → SigmaShift 12/3; 8 steps,
`er_sde`/`beta57`. Base-quality lane: no LoRA, **20 steps Euler/Simple, shift 6/3** [verified: README].

**Measured times (one run each, warm session, M5 Pro 48 GB, 2026-09-14):** Parasyte 8 steps, 124 frames:
352x608 **6 m 54 s**; 480x864 **12 m 52 s** (incl. load, sample, decode, save) [verified: README].
Older lanes: int8 base, 20 steps, 0.5 MP, Spectrum on: 3 s I2V ≈14 min, 5 s T2V ≈24 min, chained link ≈39 min;
lightx2v Turbo GGUF 0.6 MP: 3 s silent 4 steps ≈7 min, 4 s spoken 6 steps ≈11 min; MacMax 608x1056, 5.17 s,
20 steps: 31:48 [verified: README at 46054af3, WORKFLOWS].

**Memory:** "wired memory during sampling sits at the DiT plus VAEs (measured 21-24 GB at 0.6 MP)" with the 20.9 GB
int8 DiT; ComfyUI frees the GGUF TE after encoding. "32 GB works too, reported by users rather than tested here;
expect to stay at the shorter durations" [verified: README at 46054af3]. The token-sizing section ("22k tokens
comfortable on 48 GB, 37k at ~3x the clock near the memory floor"; 5 s vs 8 s at 4 steps = 27 vs 89 min) was later
**removed as wrong** by the author (commit e24f200e "drop the wrong Sizing section") [verified: commit log]. Treat
those numbers as retracted.

**Dead ends and verdicts (author's):**
- EasyCache: -34 % wall but "smears mouths and teeth" at ≤0.6 MP with faces; failed visual review with Parasyte.
- Spectrum: -27 % wall, faces held on the base path, but visible artifacts with Parasyte; v0.1.5 degraded audio.
- "ASFP8 int8 kernel, mtlflashattn: **no measurable gain on H3 shapes**"; SageAttention and Sol-Attn CUDA-only.
- `history_storage=vram` buys nothing on unified memory (22.2 vs 21.9 min, bit-identical).
- int8_convrot DiT loads on MPS but "has no LoRA patch path: a bf16 LoRA forces it toward full precision and OOMs"
  → use GGUF whenever a LoRA is needed.
- Sampler `euler`, not the templates' `res_multistep`; Turbo "is for volume and previz, not the hero render"; base
  path "scene detail is visibly finer".
- "Previz at the **final** resolution": halving area changed layout (correlation 0.26-0.36), one prompt, T2V.
- ClipProj (Qwen3-VL-8B fp8 + projection on CPU) saves ≈3.7 GB, but mangles proper nouns.
- Foxydit port: RIFE node broken, frame-rate link fixed to 24.
[all verified: README/WORKFLOWS history]

**Open problem on our OS.** Issue #2 (2026-09-21, M5 Max 128 GB, **macOS 27.0**): a previously good Q5_K_M +
Parasyte I2V (576x1024x124) now shows "fragmented lettering, melting flower details and temporal jumps, often near
17-frame boundaries"; a boundary-jump ratio (median adjacent-frame difference at 17-frame boundaries ÷ elsewhere)
went 0.97 (good, macOS 26.6.2) → 3.17 (bad). CPU decode of the same latents is also bad, so it is upstream of the
VAE; their 5D `F.pad` probe on macOS 27 did **not** reproduce the pad bug. No answer yet
[verified: https://github.com/Bambushu/minimax-h3-mac/issues/2]. **Adopt that ratio as a QA gate** [inference].

### 1.2 ComfyUI core state (releases since 0.35, H3 code in the last three weeks)

Releases: v0.35.0 (09-09), v0.36.0 (09-15), v0.37.0 (09-21, tags to .4), v0.38.0 (09-29), v0.38.1 (09-30),
**v0.38.2 (10-02)** [verified: `gh release list`, tags]. v0.38.1/.2 contain no H3 fixes.

| Change | Where | Matters for us |
|---|---|---|
| Disable int8 weight-only quant on devices without `torch._int_mm` (MPS crash fix) #16130 | v0.35 | int8 files run through dequant on MPS |
| Fun ControlNet as a model patch #15975; references allowed with Fun Union #16020; "fix h3 fun controlnet with comfy compiler" #16240 | v0.35/0.36 | CN + Ref2VA refs in one graph |
| H3 VAE optimizations #16187 (comfy-kitchen fused pad/norm, **eager fallback off-CUDA**), lower VAE usage #16332 | v0.36 | MPS keeps the eager `F.pad` path |
| Blend VAE tiles against composited neighbours #16436 (removes seams at tile crossings) | v0.38.0 | fewer tile seams |
| **Fun-ControlNet-Union 2.0 support #16471** | **v0.38.0** | CN 2.0 needs ≥ v0.38.0 |
| VAE rms_rope crash on offloaded qk_norm_scale #16485 | v0.38.0 | |
| Light (LynnReal) VAE #16657; "Fix minimax vae offload issue" #16698 (follows #16686 device-mismatch in v0.38.0 decode); **release embedding temporaries before blocks, −161 MiB peak** (2d6b7328, PR #16677) | **master only** (09-29 to 10-01) | pin master ≥ 2d6b7328, or v0.38.2 + cherry-picks |
[verified: release notes; `gh api compare v0.38.0...master`; PR bodies]

Issue and PR status on 2026-10-05:

| # | State | What | Read |
|---|---|---|---|
| 16673 | open, 0 comments | `MiniMaxH3AddGuide` and video img2img inject (FaceRefine) **ignore a multi-frame video guide on MPS**; single image works. M5 Max 48 GB, **macOS 26.5.2**, torch 2.13, `--use-pytorch-cross-attention`, GGUF Q8 DiT 124.5 s/it vs CUDA 21.9 s/it | [verified] |
| 15902 | open | Replace temporal `F.pad(constant)` in H3 VAE `CausalConv3d` with `torch.cat` (MPS silent encode corruption above ~224x480) | [verified]; master still has the `F.pad` line on the non-kitchen path (vae.py l.99) |
| 16458 / PR 16451 | open | MPS native INT8 disabled unconditionally; #16451 re-enables for torch ≥ 2.15 | [verified] |
| 15967 | open, stale-marked 10-02 | M3 Max question; the 32 GB MacBook Air success comment (352x608, 3 s, 11:53) is still the only 32 GB ComfyUI report | [verified] |
| 15315 | closed 08-10 | M4 Max T2V black video/NaN audio; fixes reported: drop `--force-fp16`; INT_MAX in `attention_sub_quad` at 1.0 MP 20 s | [verified] |
| 16589 | open | Ref2VA reference-fidelity regression; PlagueKind: much better after removing `--fast fp16_accumulation` | [reported] |
| 16279 | open | Pruned CN on an unpruned (full-AdaLN) base raises "adaln width 8 vs 2688": **pair pruned CN with pruned DiT** | [verified: controlnet.py `init_stream`] |
| 16344 | open PR | Sparse attention applied after Fun CN **silently drops the ControlNet** on touched layers | [verified] |
| 16230 / 16468 | open | Fun CN aborts at step 1 on some CUDA setups; `--disable-comfy-compiler` / disabling kitchen CUDA fixes | [reported] (CUDA) |
| 16283 | open PR | per-frame ease-in/out of CN strength | [verified] |
| 14837 | open | silent MPS corruption for large attention matrices | [verified] |

**New root-cause reading of #16673 [inference, from code + PyTorch history].** In master `CausalConv3d.forward`,
`front = 0 if x.shape[2] == 1 else pad_t * 2`, so a single image never takes the temporal `F.pad`, but any
multi-frame encode does. That is exactly the bug in pytorch#194922 (MPSGraph pads rank-5 tensors wrongly when
H·W ≥ 65 536, filed with Apple as FB24527244). The PyTorch fix 72bca5e6 (#195147, 2026-08-31, also fixes
reflection/replication pad3d) is on main but **not in 2.14.0 or 2.14.1** (release branch cherry-picks contain no pad
fix) [verified: `gh api compare`, commit list]. The reporter ran macOS 26.5.2. Our MAC_RUNTIMES probe found 0 % bad
values on this M6/macOS 27/torch 2.8, and Bambushu #2's probe on macOS 27 was also clean. So on macOS 27 the
multi-frame paths (Fun CN control video, Ref2VA `<Video 1>`, AddGuide clips, FaceRefine inject) probably encode
correctly, but **this must be the first test** ("deliberately wrong control video must change the output").
Applying PR #15902's 4-line patch locally is cheap insurance [inference].

### 1.3 Attention on MPS: the real 32 GB enabler

- ComfyUI on MPS defaults to **sub-quadratic** attention; PyTorch SDPA only with `--use-pytorch-cross-attention`
  [verified: model_management.py l.462-474].
- yshenaw (M3 Ultra): at 864x480x124 Turbo4, latents were "100 % non-finite **without** PyTorch SDPA" and also with
  SDPA plus forced FP16 [reported: https://github.com/yshenaw/ComfyUI-SolAttn-MPS]. Bambushu ran fine without the flag
  on 48 GB [verified launch line]. Conflicting; the yshenaw, MacOS-H3-Speedrun and #16673 setups all use the flag.
- Stock MPS SDPA "materializes the full Lq×Lk score matrix … and is silently inaccurate at length"
  [reported: AppleSilicon-FP8 README]. At our sizes that is 56 heads × S² × 2 B ≈ 27 GB at S = 15.5k: it cannot fit
  [inference]. **ComfyUI-AppleSilicon-FP8 1.3.4 (2026-09-23)** reroutes `F.scaled_dot_product_attention` to
  `mtlflashattn` (O(L·D) memory, v2r kernel on M5+/macOS 27, bf16, head dim 128 OK) when S ≥ 4096 or the score matrix
  would be ≥ 12 GB [verified: README, flash_attn_mtl.py; mtlflashattn README]. Its chip gate is
  `re.match(r"^Apple M(\d+)")` ≥ 5, unknown chips pass, so **the M6 passes** [verified: _patches/_caps.py].
  Bambushu's "no gain" is consistent with Bambushu never calling SDPA [inference].
- Recipe: `--use-pytorch-cross-attention` + AppleSilicon-FP8 (mtlflashattn). Fallback: KJNodes
  `MiniMaxLowVRAMAttention` (head_chunks 8-56; pure PyTorch) [verified: kijai minimax_nodes.py].
- SolAttn-MPS (yshenaw, 6★, last push 08-21): Metal sparse attention, 1.3-1.7× end-to-end on M3 Ultra; first step dense.
  **Do not combine with Fun CN** until "control honoured" is shown (core sparse attention silently drops CN, #16344)
  [inference].

### 1.4 Node packs asked about

| Pack | Status for H3 on a Mac | Evidence |
|---|---|---|
| **leejet/ComfyUI-GGUF** (166★, 09-25) | Fork adds `minimax` to the arch list (one line) and Qwen3-VL mmproj mapping; **Qwen3-VL now requires a matching mmproj GGUF next to the TE** (raises otherwise). Issue #2 "Does not support MinimaxH3 ggufs" (no detail). | [verified: commits 5a947d3, 373048b] |
| **city96/ComfyUI-GGUF 6ea2651** | Loads Abiray H3 DiT GGUF and realrebelai TE GGUF on MPS in practice (Bambushu, incl. a Ref2VA picture test); #16673 also ran GGUF on MPS. Per-layer dequant, ~5.7× slower per step than CUDA at Q8. | [verified: Bambushu pins; #16673 log] |
| **AppleSilicon-FP8** (139★, v1.3.4) | Not H3-specific (README names MiniMax Music 3 only). Gives: int8/fp8 loaders, mtlflashattn SDPA, fused RMSNorm/RoPE, TE on MPS (`te_device_mps`), on M5+ int8 W8A8 / fp8 / conv3d-im2col Metal kernels (self-tested, fall back). Issue #1 on Bambushu: nvfp4_awq and int8 TE load with 1.3.2+. | [verified; reported] |
| **vizart-vj/…-LongMedia** (274★, v0.6.63, 09-29) | Streamed Sol attention, compressed-KV exact attention (`key_chunk=1024`), MLP chunking are pure PyTorch, and `torch.cuda` calls are wrapped in try/except (falls back to a "16 GB GPU" assumption). But the docs require Dynamic VRAM/AIMDO (unsupported on Darwin), the Sol kernel dir is sm120, no MPS code or Mac report, commits are "Add files via upload". **Not a Mac foundation.** | [verified: source grep; inference] |
| **Carasibana/ComfyUI-H3-FaceRefine** (452★, 1.1.2, 09-13) | Very relevant: tracks the face per frame, crops it to fill a 512-768 canvas, re-generates with H3 (img2img inject + per-frame denoise scaled by face size, base 0.40, multipliers 1.0 small / 0.35 large, face_px 30→120), stitches back. "H3 renders faces poorly when the head occupies a small fraction of the frame … persists at 720p and above." Deps: ultralytics (YOLO face_yolov8m), insightface (onnxruntime, CPU on Mac; or `clip_vision` identity), scipy, scenedetect. No CUDA calls besides an ONNX provider list. **Its inject node is the multi-frame encode that #16673 says MPS ignores (macOS 26).** Denoise warning: at shift 12, denoise 0.25 = sigma 0.80 (rewrites the frame). | [verified: README, nodes.py; #16673] |
| **KJNodes MiniMax nodes** | `MiniMaxChunkFeedForward` (chunks, seq_threshold 4096), `MiniMaxLowVRAMAttention` (head_chunks), `MiniMaxH3TokenCounter`; pure PyTorch; last fix 09-06 | [verified] |
| EvolvingLMMs-Lab/MacOS-H3-Speedrun (22★) | Its 32 GB tier is MLX Core4 (24.70 GB footprint measured on M3 Ultra), not PyTorch; PyTorch BF16-pruned graph only at 96 GB+. No ControlNet. (Other agent's scope.) | [verified: README] |
| Shrek3OnVH5 NativeAudioLock (99★) | Locks the supplied audio into the AV latent (noise mask 0 on audio), so the video branch lip-syncs to it; "trim the song to the exact clip"; prompt "mouth closed" on non-vocal stretches. Used by FaceRefine for lipsync. | [verified: README] |

### 1.5 Weights for a 32 GB Mac

- **DiT (pruned, curve-basis AdaLN, matches the pruned CN):** Abiray Ref2VA/FL2VA-Pruned Q3_K_M 8.90, Q4_K_M 11.56,
  Q5_K_M 14.07, Q6_K 16.73, Q8_0 21.58 GB (270k downloads); unsloth Q4_K 11.38, Q5_0 13.89, Q6_K 16.55, Q8_0
  21.41 GB; leejet Q4_K_M 11.42 [verified: HF API]. realrebelai DiT GGUFs (19.9 GB Q4_K_M) are unpruned: don't pair
  them with the pruned CN (#16279) [inference].
- **Quant quality:** I found **no published H3 quant-vs-quant quality comparison** (checked unsloth/leejet/Abiray
  cards, wildminder performance guide, YHK-AI and jo-nike benchmarks) [verified absence]. Rule of thumb from other
  DiTs: Q8 ≈ bf16, Q6/Q5 small loss, Q4 visibly softer fine texture [inference]. Bambushu chose Q5_K_M.
- **Fun ControlNet patches:** 2.0 pruned bf16 8.38 GB / int8_convrot 4.53 GB; v1 pruned bf16 4.22 / int8 2.30 GB
  [verified: Comfy-Org and Kijai repos]. v2.0 = 10 control blocks (every 5th layer, ≈+20 % compute, tighter
  adherence) and adds Scribble, Layout, **Gray** [verified: alibaba-pai card]. The int8 patch on MPS runs through
  comfy's weight-only int8 path (int8 base checkpoints are proven on MPS by Bambushu and the 32 GB Air)
  [inference; untested for the patch]. No GGUF of the CN exists [verified: HF search].
- **TE:** realrebelai `qwen3vl-32B-MiniMax-H3-Q4_K_M.gguf` 14.58 GB (Q2_K 8.49) works with city96 on MPS incl.
  picture refs [verified: Bambushu]. unsloth/leejet TE Q4_K_M 18.22 GB needs leejet's fork plus mmproj
  [inference from 373048b]. nvfp4_awq (15.7 GB) is the CUDA template default.
- **VAE:** fp16 5.21 GB (int8 3.17 GB, LynnReal light int8 2.14 GB is a distilled decoder: reconstruction differs,
  skip for quality) [verified]. Audio VAE fp32 0.61 GB.
- **Turbo vs 20 steps:** Mickmumpitz: "20 … slower, more faithful, softer. The turbo LoRA oversharpens"; Bambushu:
  base 20-25 steps "visibly finer". larryvrh Turbo fails as plastic skin/over-sharp grain [reported]. The official
  CN template ships 20 steps `res_multistep` with an optional 4-step LoRA [verified: template JSON]. For quality use
  20 steps, no Turbo; Turbo 8 only for previews [inference].

### 1.6 Token math, memory and time at our sizes [inference unless tagged]

Tokens ≈ (W/32)·(H/32) per latent frame; 17k+5 frames → 5k+2 latent frames; plus ≈500-700 text/audio rows
(checks: yshenaw 15,485 at 864x480x124; mrbizarro 37,966 at 1344x768 5 s [reported]).

| Canvas × frames | Target tokens | + Ref2VA `<Video 1>` | 
|---|---|---|
| 864x480 × 124 | ≈15.5k | +15.0k if the ref video is pre-scaled to 864x480; **+37k if fed at 1920x1080**, because the node encodes ref videos at `adapt_canvas(vw, vh)`, not the target size [verified: nodes_minimax_h3.py l.322-330] |
| 864x480 × 209 | ≈25.7k | +25k |
| 1344x768 × 124 | ≈38k | +37k |
| 1344x768 × 209 | ≈63k | +62k |

Each picture ref at `match` adds ≈1 latent frame (≈405 tokens at 480p) [verified: code scales to target area].

Peak during sampling (TE in its own phase; `--cache-none --disable-smart-memory`; flash attention):

| Config | Weights | Activations (est.) | Peak (est.) | Verdict |
|---|---|---|---|---|
| 864x480 × 124, Q5_K_M + CN2 int8 | 18.6 | 3-4 | **≈23-24 GB** | fits |
| 864x480 × 124, Q4_K + CN2 bf16 | 19.8 | 3-4 | ≈24-25 GB | fits, tight |
| 864x480 × 209, Q5_K_M + CN2 int8 (+ChunkFF) | 18.6 | 5-6 | ≈25-26 GB | at the ceiling; Q4_K gives 3 GB slack |
| 1344x768 × 124, Q4_K + CN2 int8 (+ChunkFF) | 15.9 | 7-9 | ≈24-26 GB | borderline |
| 1344x768 × 209, Q4_K + CN1 int8 (+ChunkFF, head chunks) | 13.7 | 11-13 | ≈26-28 GB | **not realistic on 32 GB** |

Add ≈1-2 GB for ComfyUI/torch. Reported anchors: 32 GB MacBook Air ran Ref2VA int8 (21 GB) + GGUF TE + Turbo at
352x608x73 [reported: #15967]; M4 Pro 64 GB Mac mini: DiT 20.0 + TE 14.96 + VAE 4.97 GB loads, 608x352 5 s 10 steps
≈18 min [reported: https://note.com/joh_luck/n/n93791ea89a2e, 2026-08-05].

**Time:** Bambushu 480x864x124 at 8 steps = 12:52 on an M5 Pro → ≈70 s/step. Assume the M6 base is 1.3-2× slower
and CN 2.0 adds 20 %: **≈110-170 s/step → 20 steps ≈ 40-60 min per 124-frame 480p clip, ≈1.5-2 h at 209 frames,
≈3 h+ at 1344x768x124.** Film at 480p (6,413 grid frames) ≈ 40-60 h ≈ 4-6 nights; Turbo 8 ≈ 2 nights.

### 1.7 The recipe, the flags and the first night

1. ComfyUI master ≥ 2d6b7328 (or v0.38.2 + 83071e1a + 2d6b7328) in its own venv, torch 2.13.x or 2.14.x (the two
   Bambushu validated; 2.15 nightly carries the MPS pad fix, use it only if pad problems show). Optional local patch:
   PR #15902. Keep this env separate from `.venv-mv` (torch 2.8 pin).
2. Nodes: city96 ComfyUI-GGUF 6ea2651 + `gguf==0.18.0`; AppleSilicon-FP8 1.3.4 (+ `mtlflashattn`, `ninja`); KJNodes;
   VideoHelperSuite (turn off its animated sampling previews, an OOM source [reported: #16705]); later FaceRefine and
   NativeAudioLock.
3. Launch: `PYTORCH_ENABLE_MPS_FALLBACK=1 PYTORCH_MPS_HIGH_WATERMARK_RATIO=1.0 python main.py
   --use-pytorch-cross-attention --cache-none --disable-smart-memory --reserve-vram 4` under `caffeinate -ims`.
   Never `--force-fp16`, `--fp16-unet`, `--fp16-text-enc` (black/NaN [reported: #15315, yshenaw]) or
   `--fast fp16_accumulation` (#16589). Watermark 1.0 makes overflow fail instead of swap (first runs only).
   `--reserve-vram` 4 is a guess (Bambushu used 10 on 48 GB).
4. Graph: `UnetLoaderGGUF` (Ref2VA-Pruned Q5_K_M) → [optional LoRA] → `MiniMaxH3FunControlNetApply` (ModelPatchLoader
   CN 2.0 int8, depth video, strength 0.8-1.0, end 0.6-0.8) → [optional 2nd apply: pose ≤0.4, end ≤0.6; keep summed
   strength ≈1] → `MiniMaxH3SigmaShift` 12/3 → BasicGuider; `CLIPLoaderGGUF` (TE) → `MiniMaxH3ReferenceToVideo`
   (864x480, grid length, `ref_image_size=match`, 3-6 pictures, **no `<Video 1>`**) → SamplerCustomAdvanced
   (`euler` or `res_multistep`, simple, 20 steps) → VAE decode (fp16) → trim to the cut.
5. Night-one tests in order: (a) control honoured (swap in a wrong depth video, output must change); (b) single shot
   N05 at 864x480x124: peak, s/step, frame count, NaN check; (c) 17-frame boundary jump ratio ≤1.3; (d) same shot
   at 209 frames; (e) int8 vs bf16 CN patch; (f) Q5 vs Q8 only if memory allows.

---

## 2. Part 2: which conditioning mode?

### 2.1 Evidence per mode

**(a) Ref2VA + Fun ControlNet-Union (depth/pose/gray/canny/layout).**
- Official: strength 1.0 "strongest control", "raise strength above 1 only if the output drifts", guidance 1.0,
  frame count snaps down to 17n+5 [verified: alibaba-pai card; ComfyUI docs/template]. Samples at 40 steps, 704x1280.
- Smart Vision (2026-08-30, v1 CN): pose follows exactly; **end_percent 0.4-0.6** removes skeleton traces; with two
  controls treat strength as a shared budget (pose 0.7 + depth 0.3); at depth 0.7 "even the person from the depth
  video starts to appear"; control frame count and size must match [reported: https://youtu.be/oH72JWQmMiI].
- AI Late to Class (2026-08-29): FL2VA image-to-video + DWPose control, 0.4 MP, Turbo 8: "identity is exact", walk
  transferred under a long dress [reported: https://youtu.be/N6NUZaT71KM].
- note.com sepiablue (2026-08-31, RTX 4070, 704x1280x124): CN (pose) and Ref2VA mimic motion "equally well"; CN lets
  background, hair, expression change; Ref2VA copies them too [reported: https://note.com/sepiablue/n/n890e5b6cfdfd].
- RunComfy: depth 0.6-1.0, depth+pose summed ≤1.0, end ≈0.6 [reported, in prior notes].
- ReShot (Maosika, 47★): depth transfers "who stands where, how big, every move and its timing, the cuts, the
  camera"; not faces, clothes, lighting, colour, anything smaller than a hand; depth normalized once per clip,
  **near = white** [reported: https://github.com/maosika-ai/reshot].
- **Gray** (luminance) and **Layout** are new in 2.0; no CG→photoreal test of Gray exists. Gray from the beauty pass
  is the H3 analogue of "beauty as control" (fal 3DREAL): it would carry our rain streaks, lamp pools and theatre
  light that depth cannot [inference]. Test it at 0.3-0.5 with end ≈0.5 against CG-look leakage.
- Known traps: pruned CN needs pruned DiT (#16279); sparse attention after CN silently drops it (#16344).
- No Mac run with ControlNet exists [verified absence: GitHub issue search; prior notes].

**(b) Ref2VA with the render as `<Video 1>` (no ControlNet).** This is Mickmumpitz's mode (§2.2).
- Strengths: holistic adherence (sepiablue); Mick's camera tracking "practically flawless" on fast moves; free
  water/explosion synthesis.
- Weaknesses: "slippage" when the background is empty (no ground reference); extreme moves break; camera follows
  as guidance [reported: Mick]. "Video 1 owns every output timestamp's motion, framing and environment"; identity
  reverts to the source after cuts; seed lottery returns the source unchanged [reported: MacroSony]. Official issue
  #69: "动作迁移效果不好" (motion transfer poor), still open [verified]. A depth video as `<Video 1>` needs "its grey
  depth look is not transferred" or "you may get a grey film back" [reported: ReShot].
- Cost on a Mac: tokens double (§1.6); TE also sees the video at 2 fps [verified: code].

**(c) seitanism V2V fractional latent residue (0.9995)** keeps a faint source latent plus `<Video 1>`; tuned on
live footage, untested on CG; memory-heavy ("OOM even on a 5090" with its upscale stage); needs the multi-frame
encode that #16673 flags [verified/reported in prior notes; inference]. No new evidence since.

**(d) Viggle-Animate** (driving video + one repainted frame, no TE, 3 passes). Character replacement only: "It won't
replace your background … you have to like the background of your control video"; fails when the new character is
very different; at 720p "the face is a total mess" until a face refiner pass [reported: Fuzz Puppy,
https://youtu.be/LxV9Irklw4g, 2026-09-09]. Card: quality drops with several characters, close interaction, cuts
[verified]. **Wrong job for a whole-frame CG→photoreal restyle.**

**(e) FL2VA with AddGuide keyframes.** AddGuide pins an image or a 17k+5 clip at any frame index [verified: code].
Single-image guides work on MPS, multi-frame did not on macOS 26 (#16673). Clean single-frame pins sit at frame
0, 17, 34 …; elsewhere a guide bleeds into ≈4 neighbouring frames [reported: seitanism #17]. FL2VA "typically yields
better raw output" than Ref2VA [reported: MiniMax integration index]; Bambushu ships FL2VA as default even through the
R2V node [reported: WORKFLOWS v20]. Alone it has no structure between keys. With Fun CN (works with fl2va [verified:
docs]) it becomes a strong variant: CN for structure, a photoreal frame 0 for look and identity.

**(f) "3d-to-video" / greybox recipes for H3.** Mickmumpitz (§2.2, the only fully documented one); Sean Magnee
(§2.3, recipe behind a paywall); CowOfSteel "Blender to MiniMax H3 – Initial Testing" (2026-09-03, 0.2 MP, Civitai
"ever so slightly modified default workflow", RTX 3090 Ti) [reported]; Bhawika ID "3D Blockout Experiment"
(2026-08-08, RunningHub, Ref2VA pruned int8 + INT8 TE, SageAttention, EasyCache, 30 steps, "alternative to Seedance
2.0") [reported]; sepiablue `h3-3D-camera-guide` (RGB mannequin guide video into Ref2VA) [verified README]; ReShot
(depth as `<Video 1>` or into CN pose/depth) [verified README]; auvra-showcase (product page only). The hosted fal
`h3-max/3d-to-video` has no open recreation [prior notes].

### 2.2 Mickmumpitz's exact H3 recipe (video 2026-08-12, 55k views; free workflow v1.1)

Source: transcript (yt-dlp, auto-translated captions) and the free Patreon attachment
`MICKMUMPITZ_MINIMAX-H3_AI-RENDERER_1-1.json`, parsed node by node [verified: https://youtu.be/Q2oVBVQNQ_U;
https://www.patreon.com/posts/166463119].
- **Checkpoint:** `minimax_h3_ref2va_pruned_int8_convrot` (21 GB; "the ref2va model, not fl2va"); option Kijai
  `ref2va_pruned_w4a8_mixed` (11.8 GB, ≈9 % faster, ComfyUI ≥0.31). The video's "cut-down ~12 GB" model is this.
- **TE** `qwen3vl_32b_minimax_h3_nvfp4_awq` (15.7 GB, CUDA-only; on a Mac swap for the GGUF); VAE fp16 + audio fp32.
- **Input:** one clay video as `<Video 1>`: Blender **Workbench, matcap** (optionally cavity/contours), 24 fps,
  length rounded **down** to the grid (90…362). For some shots a **contour pass** (flat black matcap, white contours)
  "gives the model more freedom" (explosion spheres, snow). "Only ever load one reference video."
- **References:** optional look plates `<Picture 1-3>` (bypassed by default): character sheets, environment. A look
  plate "is a still, not a frame from the clay video. It sets material and colour, not layout." To save time he bakes
  all refs into one look plate: frame 1 of the clay video + refs through **FLUX.2 Klein 9B** edit.
- **Settings:** `MiniMaxH3ReferenceToVideo` 1344x768 ("1.0x native"), length from clay, `ref_image_size=match`;
  SigmaShift **12 / 5**; Turbo LoRA `joyfox minimax_h3_fl2va_4step_lora` (752 MB) at 1.0, **4 steps**, `er_sde`,
  `simple`, seed fixed; EasyCache present but bypassed in v1.1. Quality mode: LoRA off, **20 steps `res_multistep`**
  ("slower, more faithful, softer. The turbo LoRA oversharpens"; 6 turbo steps cost 44 % more "and look the same").
  **No ControlNet**, no depth or edge extraction.
- **Prompt template (verbatim start):** "<Video 1> is an untextured grey clay render from Blender, it defines layout,
  staging and animation. Follow the composition, subject positions and timing of <Video 1> exactly, frame by frame.
  Keep the geometry, layout and animation unchanged and give them material, colour and lighting from the description
  below." Then the scene, a `Timeline:` "[0s-6.58s] …", "The camera move comes entirely from <Video 1>. Match its
  path, speed, height and framing exactly … One continuous take.", an `Audio:` line, and "Render every frame fully.
  No on-screen text." Rules: "Instructions work, bans do not"; "Timeline must reach the end of the clip".
- **Audio/lip-sync:** voice only via `ref_video_audio_0` (the clay video's soundtrack); pad to the exact clip length;
  quote the line in the prompt "once and only once"; speech start moves with seed.
- **What fails (his words):** slippage with white/empty backgrounds (add a floor grid or block the set); extreme
  camera moves "still break down because the model only understands reference images" (he expected a ControlNet
  later); 4 references are slow. Advanced paid version adds more refs and SeedVR2 upscaling to 2K/4K.

### 2.3 Sean Magnee (2026-09-11, 3.2k views, 110 s)

The narration only lists three paid ($5 Gumroad) workflows: 01 API (paid per generation, "some of the best
results"), 02 local simple, 03 local + upscaler; tested on an RTX 4090 24 GB. **No checkpoint, steps, resolution
or ControlNet details are disclosed** in narration, description or the product page [verified:
https://youtu.be/UCSsnPPsJOE captions; https://seanmagee.gumroad.com/l/minimax-h3-workflows]. Hype flag: a
tutorial that is an ad.

### 2.4 Realism LoRAs: do any help CG → photoreal?

None is trained on CG→real pairs (no H3 counterpart of fal's LTX 3DREAL) [verified: HF search for
real/3d/render/cg/clay H3 repos].

| LoRA | What it is | Verdict for us |
|---|---|---|
| fal/MiniMax-H3-Realism-People-LoRA (131 MB, 76k dl, 453 likes, 08-10) | People realism: skin texture, micro-expressions; T2V/I2V/R2V; attention projections only; trigger `r34l1sm`, strength 0.6-1.0; card shows 19 same-seed A/B pairs; "motion gains a subtle handheld quality" | **Best candidate**; A/B at 0.6-0.8 on a face shot. Watch for handheld drift against our locked cameras [verified card; inference] |
| LiseTY/Minimax-H3-ref2v_Anime_2_Realism (310 MB, 09-25) | Ref2VA LoRA: "Recreate the anime reference in a natural photorealistic live-action style, preserving subjects, pose, composition, clothing, setting, lighting, palette" (trigger LumiReal) | Closest in intent; anime, not 3D; card has no evidence. Worth one A/B [verified card] |
| prithivMLmods/Facial-Realism-CloseUp (75 MB, rank 16, 480x832) | Experimental face close-up LoRA; "may generate artifacts"; shown with 4-6 step H3 Fast | Maybe for singing close-ups; low priority [verified card] |
| RunningHubAI digicam-realism-improve (155 MB, 10-02) and rh-h3realismolora | No description beyond the name; "digicam" = consumer-camera look | Skip [verified card] |
| SOLRICKS 3D-Animation-Style (gated, 09-27) | Pushes outputs **toward** 3D animation | Opposite direction; skip |

LoRAs need a GGUF DiT on a Mac (int8 + bf16 LoRA OOMs [reported: Bambushu]); pure attention LoRAs avoid the pruned
AdaLN issue that Parasyte needed `strip` for [inference].

### 2.5 Modes side by side for our film

| Mode | Structure | Identity from refs | Small faces | Timing exactness | Mac memory (864x480x124) | Mac runtime |
|---|---|---|---|---|---|---|
| **(a) Ref2VA + Fun CN 2.0 (depth ± pose ± gray)** | Frame-locked depth/pose; camera exact | Up to 9 refs work with CN; face close-up ref needed | H3 weak below ~1/8 frame; FaceRefine pass | Exact (control latent = target shape; trim) | ≈15.5k tokens; +4.5-8.4 GB weights; ≈23-25 GB | ComfyUI MPS only (WeeTodd Swift CN experimental) |
| (a') FL2VA + Fun CN + photoreal frame 0 | Same | Frame 0 only ("identity exact" for one shot); weaker across 62 shots | Same | Exact | Same | ComfyUI MPS |
| (b) Ref2VA, render as `<Video 1>` (Mick) | Strong guidance, not locked; slippage on empty sets | Refs + look plate; CG face may leak if beauty pass | Same | Grid + trim; motion "guidance" | ≈31k tokens if ref pre-scaled (≈53k if not); no CN weights | ComfyUI MPS; h3.c `--ref-video` (Metal TE caps ~90 frames with refs, #47); sd.cpp |
| (c) seitanism fractional V2V | Residue + guidance | Refs | Same | Exact (frame selection) | ≈31k tokens + memory-heavy | ComfyUI only |
| (d) Viggle-Animate | Strong pose/camera | One repainted frame; background stays source | "face total mess" at 720p | Exact (node trims) | Q4 GGUF 11.6 GB, no TE; tokens ≈ (b) | ComfyUI (unofficial 0★ node) |
| (e) FL2VA + AddGuide keyframes | Only at keys | Keyframes | Same | Exact | Cheapest | ComfyUI, h3.c, MLX runtimes, Draw Things (FL2VA) |

### 2.6 Recommendation and A/B plan [inference]

1. Primary: **(a) hybrid** = Ref2VA-Pruned GGUF + Fun CN 2.0 depth (Blender Z → inverse depth, normalized once per
   shot, near = white, sizes multiple of 32) at 0.8-1.0, end 0.7; add a rig-drawn DWPose pass (0.3-0.4, end ≤0.6) for
   dance and hands; refs: FLUX.2 Klein photoreal look plate of the shot + age-specific sheet + face close-up + Hai.
   Prompt in Mick's form ("give them material, colour and lighting"), `subject_definitions` first.
2. A/B on N05 (two characters, rain) and N16 (singing close-up), same seed: (a) vs (a)+Gray 0.4 vs Mick's (b) with a
   Workbench clay pass pre-scaled to 864x480, then +fal Realism-People 0.7. Score: edge overlay vs Blender outline,
   ArcFace vs refs, 17-frame boundary ratio, CG-look leakage by eye.
3. Medium shots: FaceRefine at 512-768 canvas (≈9-16k tokens: cheap) after the main pass; singing shots:
   NativeAudioLock with the vocal stem, "mouth closed" outside vocals.
4. Stay at 864x480 on this Mac; 768p only for close-ups that fit, upscale afterwards (per Fable S7, video-aware).

---

## 3. Gaps and flags

- Nobody has published H3 + Fun ControlNet on any Mac, nor GGUF DiT + Fun CN on MPS (AI Late to Class says GGUF
  works, on CUDA) [verified absence / reported].
- No H3 quant-quality study exists; Q5 vs Q8 choice is unmeasured.
- Sub-quad vs SDPA on MPS: yshenaw (NaN without SDPA) vs Bambushu (fine without) conflict unresolved.
- macOS 27 boundary-jump regression (Bambushu #2) has no cause or fix.
- The Bambushu token-sizing claims are retracted by the author; MacOS-H3-Speedrun peaks are M3 Ultra measurements.
- Hype/caution: Sean Magnee (ad, no recipe); LongMedia (CUDA-centric, upload-only commits); RunningHub LoRAs (no
  cards); "3dxdev" ControlNet article (no parameters); SEO quant pages (hellogen, willitrunai) not used.
- Reddit not read; X not searched (research browser not used per user rule; WebSearch found no X posts).

## 4. Sources (read 2026-10-05)

- Bambushu: https://github.com/Bambushu/minimax-h3-mac (README, RELEASE_VALIDATION.md, WORKFLOWS.md at 15ced832 and
  46054af3, install_node_packs.sh, issues 1-2)
- ComfyUI: releases v0.35.0-v0.38.2; `comfy/ldm/minimax/{vae,model,controlnet}.py`, `comfy_extras/nodes_minimax_h3.py`,
  `comfy/model_management.py` (master 2026-10-05); issues/PRs 16673, 16458, 16451, 15967, 15315, 15902, 16589, 16279,
  16344, 16230, 16468, 16283, 16686, 16698, 16677, 16657, 16485, 16436, 16187, 16130, 14837, 16705
- PyTorch: https://github.com/pytorch/pytorch/issues/194922, commit 72bca5e6 (#195147), v2.14.0/2.14.1 compare
- GGUF: https://github.com/leejet/ComfyUI-GGUF (5a947d3, 373048b, issue 2); https://github.com/city96/ComfyUI-GGUF;
  HF: Abiray/MiniMax-H3-Pruned-GGUF, unsloth/MiniMax-H3-GGUF, leejet/MiniMax-H3-GGUF, realrebelai/MiniMax-H3_GGUFs,
  Comfy-Org/MiniMax-H3, Kijai/MiniMax-H3-experimental, stdstu123/LynnReal-Onmi-light-vae
- https://github.com/pawel-mazurkiewicz/ComfyUI-AppleSilicon-FP8 (README, _caps.py, flash_attn_mtl.py);
  https://github.com/pawel-mazurkiewicz/mtlflashattn
- https://github.com/vizart-vj/ComfyUI-MiniMax-H3-LongMedia (README_EN, SAMPLER_OPTIMIZATION_EN, nodes.py, sol_h3_accel.py)
- https://github.com/Carasibana/ComfyUI-H3-FaceRefine (README, nodes.py, requirements, issues)
- https://github.com/kijai/ComfyUI-KJNodes/blob/main/nodes/minimax_nodes.py
- https://github.com/yshenaw/ComfyUI-SolAttn-MPS ; https://github.com/EvolvingLMMs-Lab/MacOS-H3-Speedrun
- https://github.com/Shrek3OnVH5/MiniMax-H3-NativeAudio-MusicVideo-Workflow
- https://huggingface.co/alibaba-pai/MiniMax-H3-Fun-Controlnet-Union-2.0 ;
  https://docs.comfy.org/tutorials/video/minimax/minimax-h3-fun-controlnet ;
  https://github.com/Comfy-Org/workflow_templates/blob/main/templates/video_minimax_h3_fun_controlnet_union.json
- Mickmumpitz: https://youtu.be/Q2oVBVQNQ_U ; https://www.patreon.com/posts/166463119 (free workflow JSON v1.1)
- Sean Magnee: https://youtu.be/UCSsnPPsJOE ; https://seanmagee.gumroad.com/l/minimax-h3-workflows
- Smart Vision https://youtu.be/oH72JWQmMiI ; AI Late to Class https://youtu.be/N6NUZaT71KM ; Fuzz Puppy
  https://youtu.be/LxV9Irklw4g ; CowOfSteel https://youtu.be/eC4suwNIl50 ; Bhawika ID https://youtu.be/KQKU3ec28nE ;
  遇見AI https://youtu.be/Hgdf8s4t9cc (no captions; links only)
- https://note.com/sepiablue/n/n890e5b6cfdfd ; https://note.com/joh_luck/n/n93791ea89a2e ;
  https://huggingface.co/Comfy-Org/MiniMax-H3/discussions/24
- https://github.com/maosika-ai/reshot ; https://github.com/sepiablue-ai/h3-3D-camera-guide ;
  https://github.com/seitanism/ComfyUI-H3-Motion-Context-MultiRef/issues/17 and /22
- Viggle: https://huggingface.co/Viggle/Viggle-Animate
- LoRAs: https://huggingface.co/fal/MiniMax-H3-Realism-People-LoRA ; https://huggingface.co/LiseTY/Minimax-H3-ref2v_Anime_2_Realism ;
  https://huggingface.co/prithivMLmods/MiniMax-H3-Facial-Realism-CloseUp ;
  https://huggingface.co/RunningHubAI/rh-minimax-h3-digicam-realism-improve-lora ;
  https://huggingface.co/SOLRICKS/3D-Animation-Style-MiniMax-H3
- MiniMax-AI/MiniMax-H3 issues 56, 69, 77, 84; https://github.com/wildminder/awesome-minimax-H3 performance guide;
  https://jo-nike.github.io/h3-turbo-eval/ ; https://github.com/YHK-AI/MiniMax-H3-Benchmark
