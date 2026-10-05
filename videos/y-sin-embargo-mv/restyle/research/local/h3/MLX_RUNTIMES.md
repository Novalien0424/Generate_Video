# MiniMax H3 on MLX: runtimes and weight packs for a 32 GB M6 Mac mini

Research date: 2026-10-05. Read-only: nothing was downloaded (except READMEs, model cards, configs and small
source files read through `gh`, the HF API and raw URLs), installed, signed into or paid for.
Extends `../H3_OPEN_WEIGHTS.md`, `../H3_COMMUNITY_TOOLS.md`, `../MAC_RUNTIMES.md`,
`../LOCAL_ROUTE_REPORT_2026-10-05.md` and `../REVIEW_FABLE_2026-10-05.md`. h3.c (C + Metal, not MLX) and
ComfyUI-on-MPS are covered there and appear here only as baselines.

Tags: **[verified: URL]** = read today in the primary source (README, model card, source file, issue, HF API).
**[reported: URL]** = someone's claim or measurement that I could not reproduce. **[inference]** = my reasoning.
Stars, downloads and dates come from the GitHub and HF APIs on 2026-10-05. HF "dl30" = downloads in the
last 30 days, "dlAll" = all-time.

The machine (from `../MAC_RUNTIMES.md`, measured-local): M6 base, 12-core GPU with Neural Accelerators,
32 GB unified memory, **26.8 GB GPU working-set ceiling**, 182 GB free disk, macOS 27.0.
**Target for this note:** H3 at 768p, 124-209 frames, process footprint ≤25 GB; 480p as the fallback.

---

## 0. Verdict

1. **No MLX runtime offers what ComfyUI core offers: Ref2VA identity images and Fun ControlNet in one
   generation.** The only MLX Fun ControlNet is WeeTodd's. It is experimental, runs the v1 five-block patch
   only, and only on the text-to-video (T2VA) branch, so there are no identity reference images in the same
   run [verified: https://github.com/wee-todd/WeeTodd-Studio/blob/main/studio/README.md §Native H3 Fun
   ControlNet]. No MLX runtime does denoise<1 (SDEdit-style video-to-video) from an outside video, masks, or
   Viggle-Animate [verified: READMEs and source below; HF/GitHub search for "viggle mlx" found nothing].
2. **On MLX, a Blender render can drive H3 through Ref2VA**: the EEVEE beauty render goes in as
   `<Video 1>` and up to 9 images lock identity, plus frame-indexed timeline guides or keyframes. This keeps
   in-context structure, not pixel alignment. Two runtimes expose it in a form that can fit 32 GB:
   - **WeeTodd**: paged Q8 weights, Ref2VA images, video and audio, Timeline Visual Guides, timed keyframes,
     a LoRA stack and headless recipes.
   - **mlx-serve**: on 32 GB only with 4-bit weights, which is below the Ref2VA quality bar that Sawfwair
     reports.
3. **Best picture quality that fits 32 GB, by runtime:**
   - **Argus BF16 streaming** has the highest numerical fidelity: original BF16 DiT and text encoder,
     15.8 GB peak at 1344×768×124 on a 24 GB M4 Pro. It is **text-to-video only** in low-memory mode, so it
     cannot be driven from Blender.
   - **WeeTodd's Q8-extended paged** transformer is the highest-fidelity pack that also supports Ref2VA.
     It is a mixed recipe: only 82 modules are quantized and blocks 0-20 stay at source precision. Its Q8
     VAE scores 60.3 dB against BF16.
   - **All 4-bit routes risk identity.** Sawfwair's Q4 turned a character into "a helmeted figure"
     (SSIM 0.665).
4. **Most proven:**
   - **mlx-serve**: 1,749★ app, more than 40 H3 issues from real users, the most-downloaded MLX packs
     (10.2k all-time for FL2VA 8-bit), and Ref2VA in real use.
   - **Phosphene**: a 75-second film rendered overnight, but it needs at least 36 GB.
   - **On 32 GB machines specifically**, only these runs are on record:
     - appautomaton `mlx-h3` (datehoer fork) with the 2-bit text encoder and 4-bit DiT, on an M1 Max 32 GB;
     - Argus BF16 streaming on a 24 GB M4 Pro;
     - h3.c (not MLX) on a 32 GB M5 Air and a 32 GB M1 Max.

   **Nobody has published a Ref2VA run with a reference video on a 32 GB Mac.**

**Ranked for our job (MLX only):** WeeTodd (try first, high risk) > mlx-serve 4-bit (proven, quality risk) >
appautomaton/datehoer (proven on 32 GB, no guides) > Argus (T2V-only quality reference) > the rest
(they don't fit 32 GB, are T2V only, are abandoned, or are hype). Details in §6.

---

## 1. Facts that decide fit on 32 GB

- **The H3 active core is about 20.1B parameters once the 13B AdaLN branch is precomputed.**
  - BF16 is 40.3 GB resident, 8-bit about 21.5 GB, 4-bit about 11.5 GB.
    [verified: https://github.com/PipeNetwork/minimax-h3-mlx README "AdaLN precompute"]
  - Two ways to remove the AdaLN branch:
    - an **exact table** for a fixed schedule (pipenetwork, Sawfwair/mere.run, mlx-serve, FastVideo);
    - Comfy-Org's **rank-8 "pruned" curve approximation** (yshenaw's pruned profiles, Phosphene's compact
      engine).
  - mere.run measured interpolated against exact tables: 88.4% of values exact, max abs error 0.125
    [verified: https://github.com/sawfwair/mere-run/blob/main/docs/runtime/video.md].
- **The text encoder must be staged or paged.** A Qwen3-VL-32B 50-layer subset is 28.2 GB at Q8
  (`text_encoder.safetensors` in the ddalcu and Sawfwair packs), 15.8 GB at 4-bit and 9.6 GB at 2-bit
  [verified: HF API sizes]. A resident Q8 encoder alone exceeds the 26.8 GB working set: SceneWorks
  measured a 27.01 GB conditioning peak (Q8, 576×320×124)
  [verified: https://github.com/SceneWorks/SceneWorks/blob/main/docs/calibration/sc-22738/minimax-h3-q8-mlx-evidence.json].
- **Ref2VA conditioning is where memory explodes.**
  - SceneWorks Ref2VA at 576×320×124 measured a **58.7 GB** conditioning-stage peak at both Q4 and Q8
    [verified: `minimax-h3-ref-q4-mlx-evidence.json`, `-ref-q8-`].
  - An mlx-serve user (M4 Max 128 GB, REF2VA 8-bit, 544×960×192, one image plus a 192-frame video plus
    audio) logged "encoder resident 56.75 GB" and "dit resident: 52.07 GB mlx-active"
    [reported: https://github.com/ddalcu/mlx-serve/issues/424].
  - So **a Blender render used as `<Video 1>` is the heavy case**. Only a runtime that pages Qwen
    (WeeTodd) or lowers reference density can take it on 32 GB [inference].
- **Our shot lengths add to that.** At 768p, a 209-frame target plus a same-size reference video is
  roughly 2×63k packed rows. pipenetwork measured 24.4 GB of activations for 109k rows (15 s at
  1344×768) [verified: PipeNetwork README]. That will not fit beside any weights on 32 GB. **Plan Ref2VA
  video conditioning at 480p, or at reduced reference density at 768p** [inference].

---

## 2. Capability matrix (runtimes)

Legend: ✔ supported · ✗ not supported · ~ partial/experimental · ? not documented.

| Runtime | ★ / last push | T2V | First/last frame | Mid-shot frame-indexed guides | Ref2VA images | Ref2VA video | Fun ControlNet | Denoise<1 from source video | LoRA | Fits 32 GB? |
|---|---|---|---|---|---|---|---|---|---|---|
| **WeeTodd Studio / Nodes** (Swift + MLX, ComfyUI nodes) | 13 / 2026-10-05 | ✔ | ✔ | ✔ Timeline Visual Guide (image or 17k+5 clip at a target frame), timed keyframes (≤8) | ✔ | ~ (experimental) | ~ v1, T2VA only, unqualified | ✗ (refines H3 output only) | ✔ stack ≤8 | **likely** (paging; 21.7 GB measured at 640×384 Ref2VA) |
| **mlx-serve** (Zig/Swift app + HTTP) | 1,749 / 2026-10-05 | ✔ | ✔ | ✗ | ✔ ≤9 | ✔ ≤3, cut to target length | ✗ | ✗ | ✔ ≤8 + Turbo | **4-bit only** (author claim; 2-bit TE card says `--skip-mem-preflight`) |
| **appautomaton mlx-h3** (+ datehoer fork) | 32 / 2026-09-13 | ✔ | ✔ | ✗ | ✔ | ✔ | ✗ | ✗ | Turbo only | **yes** with 2-bit TE + 4-bit DiT (M1 Max 32 GB run) |
| **Argus minimax-h3-mac** (+ ComfyUI nodes) | 45 (+8) / 2026-08-12 | ✔ | ~ (not in low-memory mode) | ✗ | ✗ | ✗ | ✗ | ✗ | Turbo only | **yes** (BF16 streaming, 15.8 GB) — T2V only |
| **yshenaw ComfyUI-MLX-SolAttn** | 4 / 2026-08-19 | ✔ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | Turbo only | yes (24.70 GB footprint, measured on M3 Ultra) — T2V only |
| **mere.run** (Sawfwair, Swift) | 78 / 2026-10-03 | ✔ | ✔ | ✔ `--h3-frame N:img` (≤12) | ✔ | ✔ | ✗ | ✗ | pinned adapters | **no** (Q8 25.6 GiB Metal peak at 416×256; Q4 rejected by its author) |
| **Phosphene** (mrbizarro, Pinokio app) | 246 / 2026-10-02 | ✔ | first frame | ✗ | ✗ (feature request #63) | ✗ | ✗ | ✗ | ✔ 1 (stack ≤4 on new runner) | **no** (36 GB floor) |
| **PipeNetwork minimax-h3-mlx** (+ mrbizarro fork) | 80 (27) / 2026-08-10 (09-17) | ✔ | ~ (unmerged fix PRs) | ✗ | ~ (user patch, unmerged) | ✗ | ✗ | ✗ | merge script | no (resident) |
| **FastVideo MLX (FastH3)** | 4,547 / 2026-10-04 | ✔ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | "validated on M4 Max 36 GB" |
| SceneWorks (AGPL app) | 245 / 2026-10-05 | ✔ | ✔ | ? | ✔ | ✔ | ✗ | ✗ | ? | no (Q8 cond. 27.0 GB; Ref2VA cond. 58.7 GB) |
| VincentGourbin minimax-h3-swift-mlx | 1 / 2026-08-23 | ✔ | ✔ | ✗ | ✔ | ? | ✗ | ✗ | ? | no (96 GB) |
| loading-awesome MiniMax-H3-Swift | 3 / 2026-08-29 | ✔ | ? | ✗ | ? | ? | ✗ | ✗ | ? | no ("96 GB, realistically 128") |
| lpalbou mlx-gen | 34 / 2026-09-21 | ✔ | first frame | ✗ | ✗ | ✗ | ✗ | ✗ | Turbo | no (128 GB, 80 GB peak) |
| drowzeys TensorFold H3 | 21 / 2026-10-05 | ✔ | first frame | ✗ | ✗ | ✗ | ✗ | ✗ | Turbo | no (128 GB+, 65-103 GB peak) |
| nanguoyu Minirun | 61 / 2026-09-12 | — | — | — | — | — | — | — | — | no H3 runtime yet ("on the way") |
| RobZombAI H3MLX (C/Metal fork of h3.c, not MLX) | 24 / 2026-09-06 | ✔ | ✔ | ✗ | ✗ | ✔ `--ref-video` | ✗ | ✗ | ✗ | M5 Max 128 GB only; **hype** (§8) |
| *Baseline: antirez h3.c (C/Metal)* | 2,817 / 2026-08-11 | ✔ | ✔ | ✗ | ✔ | ✔ (~90-frame cap with refs) | ✗ | ✗ | ✗ | yes (SSD streaming) |

Sources for each row are in §3.

---

## 3. Runtime cards

### 3.1 WeeTodd Studio / WeeTodd Nodes (wee-todd)
- **Repo.** https://github.com/wee-todd/WeeTodd-Studio (13★, created 2026-08-06, pushed 2026-10-05,
  Apache-2.0, 0 open issues). `wee-todd/WeeTodd-Nodes` redirects to the same repo. The weights are on HF as
  **Vayden/** (gated auto-approve).
  [verified: gh API; https://huggingface.co/Vayden/MiniMax-H3-MLX-q8-extended-paged]
- **Mac evidence.** None on a 32 GB machine; the author says so repeatedly.
  - T2V, Q8-extended paged transformer plus paged Qwen, 640×384, 4 evaluations: "Complete-process peak was
    14.951 GB" [verified: Vayden q8-extended card].
  - **Ref2VA**, paged, 640×384, 124 frames, 1 image, 19 evaluations: **21.70 GB** complete-process peak in
    ComfyUI, 21.26 GB headless. Measured "on an M3 Ultra with 256 GiB … not a physical 36GB Mac"
    [verified: WeeTodd-Studio README §Experimental H3 reference paging].
  - Q8 video VAE: decode peak 7.66 → 5.38 GB at 640×384×124
    [verified: https://huggingface.co/Vayden/MiniMax-H3-Video-VAE-MLX-Q8].
  - Fun ControlNet: 384×256×73 Canny, 4 Euler evaluations, **663.45 s, 11.80 GB** worker peak
    [verified: README].
  - **Risk.** The ControlNet *encoder* on a 768×768, 22-frame guide peaked at 32.7 → 27.6 GB MLX after a
    fix (process 37.8 → 32.7 GB). At 768p the control encode alone breaks 32 GB unless it is tiled.
    [verified: https://github.com/wee-todd/WeeTodd-Studio/blob/main/STATUS.md "H3 control encoder buffer
    lifetime 2026-10-03"]
- **Fits 32 GB?**
  - Likely at 480-640p with paging. It "Start[s] with the H3 speed profile … on a 32 GB system" [verified:
    README §Memory guidance].
  - 768p×124-209 frames with references is unmeasured [inference].
- **Quality evidence.**
  - The q8_extended recipe quantizes **only 82 modules**: both MLP projections in blocks 21-37 and all four
    core projections in blocks 38-49. "Other tensors retain their source precision." It pages a 4-block
    window. [verified: Vayden card]
  - This is the most BF16-heavy pack that fits [inference].
  - The paged Qwen is "bit-exact" against the resident Q8 Qwen (27.78 → 2.60 GB peak)
    [verified: https://huggingface.co/Vayden/Qwen3-VL-32B-H3-MLX-q8-paged].
  - Q8 VAE: 60.32 dB PSNR, cosine 0.999943 against BF16 [verified: VAE card].
  - The Ref2VA paged transformer card says "no generation or full model parity test was performed for
    publication" [verified: https://huggingface.co/Vayden/MiniMax-H3-Ref2VA-MLX-q8-extended-paged].
- **Conditioning.** Text; FL2VA First/Last/First+Last; **H3 Frames** (first, last plus ≤6 numbered middle
  images); **H3 Timed Keyframe / Encode Timed Keyframes** (≤8 sparse FL2VA images at exact 24 fps
  timestamps); **H3 Reference Image / Video / Audio** (Ref2VA; reference video "Experimental"); **H3
  Timeline Visual Guide** ("Place one image or an aligned H3 clip on the Ref2VA target timeline. A clip
  must contain 5, 22, 39, ... frames"); H3 Reference Strength (experimental); **H3 Fun ControlNet-Union
  Loader + Encode Fun Control Video** (v1 "5-block", Canny/depth/HED/MLSD/pose; route "uses the supported
  T2VA branch", "no motion context"; "broad control quality remains open"); H3 LoRA Loader (ordered stack,
  ≤8 adapters, explicit QKV layout); motion-continuation latent windows; latent Hi-Res Fix.
  [verified: README node catalog; studio/README.md]
- **Denoise<1.** It exists only as "Motion Fidelity / De-Roping" repair of an **H3 T2VA output**, plus
  full-latent refinement that "uses accepted complete-latent artifacts, not a movie as a latent substitute"
  [verified: studio/README.md]. A Blender render cannot be used as an init latent.
- **Exact frames, seed, scriptability.** 17k+5 grid plus trim nodes, seed exposed, headless
  `render_headless.py --recipe`, ComfyUI API graphs, Studio job export [verified: README].
- **Bugs and risk.**
  - One developer.
  - Almost every H3 feature is labelled "Experimental" or "unqualified".
  - Very low adoption: the q8-extended transformer has 164 all-time downloads, the Ref2VA paged one 8.
  - The README runs to 229 KB.
  [verified: HF API; README]
- **Install.** Heavy: ComfyUI custom nodes or the Swift Studio app, Vayden gated downloads, or local
  conversion scripts [verified].
- **License.** Code Apache-2.0; weights MiniMax H3 Community License; the Fun ControlNet checkpoint has the
  same territorial terms [verified].

### 3.2 mlx-serve (ddalcu) — the most-used H3 MLX runtime
- **Repo.** https://github.com/ddalcu/mlx-serve (1,749★, 177 forks, 58 open issues, pushed 2026-10-05, MIT).
  Native Zig server plus the signed "MLX Core" app. H3 landed in PR #122 (merged 2026-08-04).
  [verified: gh API; https://github.com/ddalcu/mlx-serve/pull/122]
- **Mac evidence.**
  - **Mac mini M4 Pro 64 GB**, FL2VA 4-bit, Turbo 4: 768×448×124 in 11 min 44 s; 960×544×124 in
    20 min 14 s; 1344×768×124 in **53 min 20 s**. "About 4 minutes 20 seconds per step."
    [reported: https://note.com/sane_weasel8589/n/n50fafc452948]
  - M5 Pro 48 GB, 4-bit + Turbo, 832×480×124 in 247 s ("~15 TFLOPS effective", High Power Mode needed)
    [reported: https://huggingface.co/uetuluk2/minimax-h3-mlx-rebuild].
  - M4 Max 128 GB: 8-bit staged peak "~28 GB"
    [reported: https://github.com/SawadaShusaku/minimax-h3-mlx-studio].
  - The 4-bit staged peak is computed as **22.83 GiB** [reported: https://github.com/ddalcu/mlx-serve/issues/126].
- **Fits 32 GB?**
  - Author: "H3 fits comfortably on a 32 GB machine" with the 4-bit pack [reported: PR #122].
  - The 2-bit text-encoder card: "a 32 GB Mac needs `--skip-mem-preflight`"
    [verified: https://huggingface.co/antocorr/MiniMax-H3-FL2VA-MLX-Serve-2bit-text-encoder].
  - smeltcore "cannot reproduce" the 32 GB claim [reported:
    https://smeltcore.com/recipes/minimax-h3-on-apple-m2-max-native-mlx-video-with-synchronised-audio/].
  - There is no layer streaming: the text encoder loads whole and then frees, and the DiT is resident.
    So on 32 GB use the **4-bit DiT with the 4-bit or 2-bit encoder**. The 8-bit encoder (28.2 GB) exceeds
    the 26.8 GB working set. [verified: `src/minimax_h3.zig` "STAGED residency"; inference]
- **Quality.**
  - The `"fast"` recipe (velocity cache 0.05 + attention broadcast k=2) is **on by default**. Send
    `"fast": false` for finals.
    [verified: https://github.com/ddalcu/mlx-serve/blob/main/src/minimax_h3.zig ~line 3510]
  - Quantization is plain affine g64 with AdaLN tables precomputed [verified].
  - User reports on the REF2VA 8-bit pack:
    - Ref2VA at 768×1024 / 10 s gave black output; 960×544 worked; "16 steps is too few … I've used 30"
      [reported: https://github.com/ddalcu/mlx-serve/issues/170, closed].
    - The lightx2v Ref2V 8-step Turbo LoRA comes out "pixelated" [reported: issue #453, open].
    - Reference video encoding regressed after mlx 0.32.2, and the issue was later closed
      [reported: issue #424].
- **Conditioning.**
  - **FL2VA pack:** text, `first_frame_image`, `last_frame_image`.
  - **REF2VA pack:** `ref_images` ≤9, `ref_videos` ≤3, `ref_audios` ≤3, ≤12 total. A reference video "is
    snapped down to the frame ladder and truncated to the length you are generating".
  - `lora_paths`/`lora_scales` ≤8, stackable with `"turbo"`; `chain_windows` ≤6 (FL2VA only, pixel
    handoff); `seed`; `num_frames` snapped up to 17k+5; width and height multiples of 32.
  - **No init video, no denoise, no masks, no mid-shot guides, no ControlNet.**
  - [verified: `src/gen.zig handleVideoH3`; https://huggingface.co/ddalcu/MiniMax-H3-REF2VA-MLX-Serve-8bit]
- **Gotchas.**
  - "`frames` and `length` are accepted and silently ignored, defaulting to 56"; use `num_frames`
    [reported: uetuluk2 card; confirmed by the default `orelse 56` in gen.zig, verified].
  - Keyframes: the first frame is stretched to the canvas, the last is centre-covered [verified: gen.zig].
  - "Keyframe conditioning here is not latent inpainting" [reported: issue #316].
- **Scriptability.** HTTP `POST /v1/video/generations` with SSE progress; very good for a 62-shot queue
  [verified: docs/api.md]. Install is `brew` or the signed app [verified README].

### 3.3 appautomaton mlx-h3 (and the datehoer 32 GB fork)
- **Repo.** https://github.com/appautomaton/mlx-h3 (32★, pushed 2026-09-13; GitHub licence field null, HF
  card says the runtime is MIT). PyPI `mlx-h3` 0.0.1a3, "pre-alpha". Weights:
  `appautomaton/minimax-h3-base-8bit-mlx`, a 102.7 GiB bundle with both 8-bit DiTs (FL2VA and Ref2VA) and
  an 8-bit text encoder, mirrored byte-identically at `yvankob/…`.
  [verified: README; PyPI JSON; HF card diff]
- **Mac evidence on 32 GB.** M1 Max 32 GB Mac Studio, `datehoer/mlx-h3` fork. 2-bit text encoder (from
  antocorr) + 4-bit DiT (ddalcu pack) + Turbo ckpt850, **640×352×243 frames, 6 steps**:
  - DiT 1,822.6 s, video VAE 136 s, **33.4 min total**;
  - "DiT memory stayed at 11.2 GiB active, 14.5 GiB peak, 7.2 GiB cache, with zero swap."
  - [verified: https://github.com/datehoer/h3mlx README + references/verified-profile.md; 0★,
    2026-08-27]
- **Fits 32 GB?** Yes in that configuration. The stock 8-bit bundle does not: 34.8 GiB DiT file, 27.7 GiB
  encoder, default budget 70 GiB [verified: README; inference].
- **Conditioning.** T2VA, FL2VA `--first-frame/--last-frame`, Ref2VA `--ref-image/--ref-video/--ref-audio`
  (repeatable, ordered, with silent and audio-override variants), Turbo LoRA (Ref2VA Turbo "experimental").
  Frames align to 17n+5 and cap at 15 s. Seed. No guides, ControlNet or init video. [verified: README]
- **Quality.** 20-step `res_multistep` baseline; experimental M5 NAX W8A8 path. Running this on our M6
  would be a first. [verified: README]
- **Install.** `uv sync`, Python 3.13. The datehoer fork patches the loader for the 2-bit/4-bit packs
  ("Preserve or upstream that change before expecting this model pack to load") [verified].

### 3.4 Argus-AiTeam/minimax-h3-mac (+ ComfyUI-MiniMax-H3-MLX)
- **Repo.** https://github.com/Argus-AiTeam/minimax-h3-mac (45★, 7 forks, created 2026-08-10, **last push
  2026-08-12**, Apache-2.0, 2 open issues with no maintainer reply). The ComfyUI wrapper
  https://github.com/Argus-AiTeam/ComfyUI-MiniMax-H3-MLX has 8★ and one day of commits (2026-08-12).
  The code is "mainly done autonomously by" the Argus agent. It is built on the PipeNetwork port.
  [verified: gh API; README]
- **Mac evidence.**
  - "Apple M4 Pro … 24GB" MacBook Pro. **Original BF16 DiT + BF16 text encoder streamed layer by layer**,
    lightx2v Turbo v1.0 768p 4-step, **1344×768, 124 f, 5.17 s**:
    - DiT about 601 s per forward × 4;
    - video VAE 427 s;
    - **47 min 58.7 s total**;
    - "实测峰值内存 footprint：约 15.8GB" (measured peak footprint about 15.8 GB).
  - Argus INT8 + MLX Turbo v4 (8 NFE), 768×448×124: **1,378 s, max RSS about 12.0 GB**.
  - [reported: README; the example MP4s are in the repo]
- **Fits 32 GB?** Yes, by a wide margin, and at native 768p [reported].
- **Quality.** Uses the upstream BF16 weights unquantized ("满血", full precision), exact dense attention,
  no block cache in the documented runs. **The highest-fidelity runtime that fits 24-32 GB.** [reported]
- **Conditioning.**
  - **T2V only in the memory mode that fits.** The ComfyUI README: "`low_memory=true` 只支持文生视频；
    图像条件需要 … `low_memory=false`" (low-memory mode supports text-to-video only; image conditioning
    needs `low_memory=false`).
  - Issues #2/#3: 4-bit text-encoder quantization drops the vision tower, so image references fail. A user
    patch is in the comments.
  - CLI: `--image/--anchor first|last`, `--turbo-lora`, `--seed`, `-d` seconds (×24, aligned up to 17n+5).
  - No Ref2VA, guides, ControlNet, LoRA (other than Turbo) or init video.
  - [verified: https://github.com/Argus-AiTeam/ComfyUI-MiniMax-H3-MLX README;
    https://github.com/Argus-AiTeam/minimax-h3-mac/issues/2;
    `minimax_h3_mlx/generate_cli.py`, `pipeline.py`]
- **Use for us.** Only as a T2V quality reference or look test, not for Blender-driven shots [inference].

### 3.5 yshenaw/ComfyUI-MiniMax-H3-MLX-SolAttn
- **Repo.** https://github.com/yshenaw/ComfyUI-MiniMax-H3-MLX-SolAttn (4★, pushed 2026-08-19,
  Apache-2.0) [verified].
- **Mac evidence.** All on an **M3 Ultra 512 GB** host. Core4 + pruned AdaLN resident: 15.60 GB MLX peak,
  **24.70 GB process footprint**. Core8: 32.21 GB. BF16-pruned stream2: 24.70 GB. 24 GB stream2 preset:
  16.36 GB lifetime maximum. 864×480×124, Turbo4. [verified: README tables]
- **Fits 32 GB?** By its own numbers, Core4 resident or BF16-pruned stream2 do. Nothing was run on a 32 GB
  Mac [verified].
- **Conditioning.** **Text only.** The ComfyUI node and `generate_staged.py` take prompt, duration, seed,
  size and steps; `staged.py` passes `image_grid_thw=None`. `../MAC_RUNTIMES.md` listed "I2V"; that is
  **wrong**. One adapter (Turbo); "Standard ComfyUI Load LoRA … No".
  [verified: `comfyui_nodes.py`, `scripts/generate_staged.py`, `minimax_h3_mlx/staged.py`]
- **Quality.** Uses Comfy-Org's **pruned rank-8 AdaLN curve**, an approximation. Sol-Attn sparse middle
  20-90% is on by default. [verified]

### 3.6 mere.run (Sawfwair)
- **Repo.** https://github.com/sawfwair/mere-run (78★, pushed 2026-10-03, MIT). Swift/MLX [verified].
- **Mac evidence.** M4 Max 128 GB [verified: https://github.com/sawfwair/mere-run/blob/main/docs/benchmarks/minimax-h3-compact-bf16-q8-m4-max.md]:
  - Q8 at 416×256×22: "about 20.17 GiB active and 25.61 GiB peak Metal memory … 27.8 GB peak footprint".
  - BF16: 40.9 GiB Metal peak.
  - Q4 512×512×56, 31 steps: 18:54, **27.77 GB peak footprint** [verified: Sawfwair Q4 card].
- **Fits 32 GB?** **No.**
  - The resident Q8 conditioner is 28.2 GB, and Q8 already peaks at about 27.5 GB at a tiny canvas.
  - The Ref2VA Turbo adapter "expands the managed INT8 Ref2VA transformer to resident BF16".
  - A 48 GB user quotes the refusal "Requires at least 96 GB unified memory"
    [reported: https://github.com/AlexeyKorzhebin/minimax-h3-mlx-48gb].
- **Quality (best documentation of any pack).**
  - Exact AdaLN tables from official BF16 on Metal.
  - Q4 vs Q8 vs BF16 matched seeds: Q8 SSIM 0.90-0.92, PSNR 29.1-30.1. **Q4 changed the character into a
    helmeted figure** (SSIM 0.665, PSNR 18.7) and was rejected. Operator review, not a blinded panel.
  - [verified: benchmark doc]
- **Conditioning.** T2VA; FL2VA first/last; **`--h3-frame FRAME:PATH` at an exact zero-based frame**
  (repeatable to the 12-condition limit); Ref2VA `--reference image|video|audio` (ordered); resident
  sliding windows with overlap motion history; pinned Turbo/LightX2V adapters; `--h3-acceleration quality`
  dense default. No ControlNet or init video; masks are only for SCAIL-2.
  [verified: docs/runtime/video.md]

### 3.7 Phosphene (mrbizarro)
- **Repo.** https://github.com/mrbizarro/Phosphene (246★, 36 forks, pushed 2026-10-02, v4.17.4, MIT).
  Pinokio app. H3 runs through the `mrbizarro/minimax-h3-mlx` fork, branches `codex/practical-apple-silicon`
  and `codex/h3-engine-v2`. [verified: README; docs/H3_ENGINE.md; branch list]
- **Mac evidence.**
  - "The Commuter — a 75-second One Shot, rendered overnight on one Mac at native 1344×768" [verified:
    README].
  - M5 Pro 48 GB user, Q8, 3 s clips: 768×448 at 36 GB peak, 3 min 53 s; 1024×576 at 39 GB, 13 min 27 s
    [reported via docs/H3_ENGINE.md, X 2026-09-24].
  - Q8 lane: 27.3 GiB at 1024×576×124 and 32.6 GB at 243 frames [verified: H3_ENGINE.md].
- **Fits 32 GB?** **No**:
  - "36 GB+ with the Q8 DiT; 60 GB+ for full bf16";
  - "< 36 GB — Genuinely out of reach";
  - issue #78: the Q8 build is SIGKILLed on a 36 GB Mac.
  - [verified: README; H3_ENGINE.md; https://github.com/mrbizarro/Phosphene/issues/78]
- **Conditioning.** "Modes: Text and Image only" (first frame). Multi-image reference is an open feature
  request (#63). LoRA: ComfyUI and kohya layouts accepted, diffusers/PEFT refused; one adapter, up to 4
  stacked on the 2026-09-06+ runner. Chained windows use a pixel handoff. HTTP API with a batch queue.
  [verified]

### 3.8 PipeNetwork/minimax-h3-mlx (and the mrbizarro fork)
- **Repo.** https://github.com/PipeNetwork/minimax-h3-mlx (80★, 16 forks, **last push 2026-08-10**,
  Apache-2.0). 3 open PRs and 3 open issues with no maintainer reply. It is the base of Argus, Phosphene,
  MrMofer and yshenaw. [verified: gh API]
- **Mac evidence.**
  - M3 Ultra: 8.8 min per step for 5 s at 1344×768 (37,966 rows).
  - A 4-bit 15 s 1344×768 run: 7.1 h at 8 forwards.
  - [reported: README]
- **Fits 32 GB?** No as shipped: resident BF16 text encoder (50.3 GB). The user patch in issue #5 brings
  peaks to 52/30 GB on 64 GB [reported: https://github.com/PipeNetwork/minimax-h3-mlx/issues/5].
- **Conditioning.** T2VA validated. The keyframe path crashed until user fixes (issue #5, PR #6). Ref2VA was
  ported by a user and is unmerged. [verified: issues/PRs]
- **⚠ False claim in its README.** "`FL2VA/` and `Ref2VA/` are **byte-identical** … One conversion covers
  both tasks." The official LFS hashes differ (FL2VA shard 1 `0b338656…` vs Ref2VA shard 1 `902d6ae7…`) and
  have differed since the initial commit 5d9b308a. So **pipenetwork's packs, and repacks derived from them
  (nanguoyu, MrMofer), are FL2VA weights. Do not use them for Ref2VA.**
  [verified: HF API trees at `main` and `5d9b308a59`]

### 3.9 FastVideo MLX runtime (FastH3)
- **Repo.** https://github.com/hao-ai-lab/FastVideo (4,547★, pushed 2026-10-04, Apache-2.0),
  `fastvideo/mlx_runtime/minimax_h3_pipeline.py` [verified].
- **Mac evidence.** "FastH3 V1 and V2: validated on an M4 Max with 36 GB unified memory"
  [verified: docs/getting_started/installation/mlx.md].
- **Conditioning.** "MLX is T2VA only: V1 and V2" [verified: docs/cookbook/minimax-h3.md]. FastH3 is a
  4/8-step distilled student, not the base model.
- **Packs.** The official `FastVideo/…-MLX-INT8/INT6/INT4` repos contain **no weights file**; the tree lists
  only metadata, so you must convert locally [verified: HF tree API]. `MrMofer/…-MLX-INT4` is a full copy
  (89 GB) [verified]. `vanch007/FastH3-8-Step-V2-MLX-INT8/INT6` (2026-09-17, 0 downloads) claim
  "virtually 100%" and "100% visual parity" with no numbers, and ~29-31 min on an M3 Max 128 GB; flagged
  [reported].

### 3.10 Others (one line each)
- **SceneWorks** (245★, AGPL-3.0). Its desktop app has H3 T2V, FL and Ref2VA (MLX and Candle) with
  published memory calibration (M5 Max, 576×320×124) [verified: docs/calibration/sc-22738]:
  - Q4 T2V: conditioning 14.4 GB, denoise 13.4 GB;
  - Q8: 27.0 / 23.4 GB;
  - Ref2VA: 58.7 GB conditioning.

  Useful data, but the app is not for 32 GB Ref2VA.
- **VincentGourbin/minimax-h3-swift-mlx** (1★): 96 GB. Has **quantization fidelity numbers** (§5)
  [verified].
- **loading-awesome/MiniMax-H3-Swift** (3★): "96 GB unified, realistically 128 GB" [verified].
- **lpalbou/mlx-gen**: "`--quantize 8` is required on a 128 GB Mac"; 80 GB MLX peak [verified:
  docs/minimax-h3.md].
- **drowzeys TensorFold**: "128 GB+ of memory, measured on 256 GB only"; peak 103 GB during the adapter
  merge [verified].
- **AlexeyKorzhebin/minimax-h3-mlx-48gb** (1★): a 48 GB adaptation of mere.run components; 28.2 GB text
  encoder phase [verified README].
- **skymars13/minimax-h3-mlx-64gb** (3★): 64 GB field notes (i2v/Ref2VA patches, runtime Turbo).
- **SawadaShusaku/minimax-h3-mlx-studio**: mlx-serve UI and notes, M4 Max 128 GB [verified].
- **linuschen-star/minimax-h3-mlx**: 0★, workflow JSONs only [verified].
- **james-see/ltx-video-mac** (428★): runs H3 through **h3.c**, not MLX
  [verified: https://github.com/james-see/ltx-video-mac].
- **EvolvingLMMs-Lab/MacOS-H3-Speedrun**: PyTorch BF16 for 96 GB+; pointed to by yshenaw, not read further
  [verified mention].

---

## 4. Weight packs

Sizes are HF API sums. "AdaLN" says how the 13B branch is handled.

| Pack | dl30 / dlAll | Updated | Contents (GB) | Recipe | Runtime | Quality evidence | Fits 32 GB? |
|---|---|---|---|---|---|---|---|
| **ddalcu/…-FL2VA-MLX-Serve-8bit** | 2,860 / 10,192 | 2026-08-07 | DiT 35.25 (AdaLN incl.), TE 28.22, VAE 5.21+0.61, Turbo ckpt850 0.78 | affine 8-bit g64; DiT + TE quantized | mlx-serve | none published; MrMofer: its TE had "inert `condition_proj`, exploding text-encoder activations" in the PipeNetwork runtime (format, not mlx-serve) [reported: https://huggingface.co/MrMofer/MiniMax-H3-MLX-8bit] | no (TE 28.2) |
| **ddalcu/…-FL2VA-MLX-Serve-4bit** | 2,127 / 6,513 | 2026-08-07 | DiT 18.70, TE 15.80 | affine 4-bit g64 | mlx-serve | smeltcore: 4-bit "a little softer" [reported]; MODIFICATIONS.md understates the transforms (qkv relayout etc.) [reported: uetuluk2] | **yes** (claimed) |
| **ddalcu/…-REF2VA-MLX-Serve-8bit** | 455 / 1,163 | 2026-08-06 | DiT 35.25, TE 28.22 | 8-bit g64; distinct Ref2VA hash `76a2003f…` | mlx-serve | user reports §3.2 | no |
| **antocorr/…-2bit-text-encoder** | 454 / 1,309 | 2026-08-07 | TE **9.60** (2-bit), DiT 18.70 (same hash as ddalcu 4-bit) | 2-bit g64 TE | mlx-serve; datehoer fork | "lossier … prompt adherence is where you may notice it", unmeasured [verified card] | **yes** (M1 Max 32 GB run) |
| **gabrielrocco/…-Ref2VA-MLX-Serve-4bit** | 283 / 1,082 | 2026-08-04 | DiT 18.70, TE 16.46 (vision BF16) | Q4 g64; `tasks:[ref2va]`; hash distinct from FL2VA 4-bit | mlx-serve (branch, now upstream) | none; below Sawfwair's Ref2VA quality bar [inference] | yes (Ref2VA video refs may not) |
| gabrielrocco/…-Ref2VA-MLX-Serve-8bit | 139 / 751 | 2026-08-04 | DiT 35.25, TE 28.65 | Q8 | mlx-serve | none | no |
| finbase0530/…-FL2VA-MLX-Serve-8bit | 86 / 377 | 2026-08-06 | identical hashes to ddalcu 8-bit (DiT `eb619c25`, TE `79514b06`) | mirror | — | — | no |
| **pipenetwork/MiniMax-H3-MLX-{bf16,f32,8,6,4}bit** | 845 / 2,796; 152 / 875; 1,765 / 7,547; 348 / 1,532; 1,225 / 4,061 | 2026-08-03..10 | DiT only: 66.3 / 132.5 / 35.3 / 30.3 / 25.3; resident 40.3 / 80.5 / 21.5 / 16.5 / 11.5 | AdaLN held at 8-bit, dropped after an exact table | PipeNetwork port | teacher-forced velocity rel-L2: 8-bit 0.033, 6-bit 0.061, 4-bit 0.165, 3-bit 0.284; PSNR vs bf16 at 256²: 8-bit 27.6 dB "near-identical", 4-bit 22.0 "artifacts visible", 3-bit 16.3 "subject destroyed"; at 1344×768 4-bit "photorealistic" [verified: card] | DiT yes at 4/6-bit; runtime no (§3.8); **FL2VA weights only** |
| **water1234/…-Argus-Calibrated-INT8** | 737 / 1,267 | 2026-08-11 | DiT 37.8 (incl. AdaLN); resident "22.928 GB" | activation-calibrated INT8 g32, diagonal Hessian, 4 layers kept BF16; objective −48.24% vs RTN; "complete … held-out comparison was not finished" | Argus | calibration only [verified card] | DiT resident 22.9 → only with streaming (Argus) |
| water1234/…-Turbo-v4-step600-EMA-MLX | 0 / 0 (HF does not count) | 2026-08-11 | 0.78 (+ 0.78 monolithic copy) | BF16, values identical to larryvrh v4-step600 EMA | Argus | conversion checks [verified] | yes |
| **Sawfwair/…-FL2VA-MLX-4bit** | 327 / 1,475 | 2026-08-04 | DiT 11.33 (AdaLN omitted) + cache 0.87, TE 28.22 (Q8) | official BF16 → Q4 g64; exact 31-point AdaLN | mere.run | **Q4 rejected by its author** (identity changed) | no (TE resident 28.2) |
| Sawfwair/…-FL2VA-MLX-8bit / BF16 | 224 / 578; 198 / 504 | 2026-08-29 | DiT 21.35 / 40.14 + exact tables 5-31 points | Q8 g64 / BF16 | mere.run | Q8 SSIM 0.90-0.92 vs BF16 [verified: benchmark] | no |
| **Sawfwair/…-Ref2VA-MLX-8bit** | 139 / 436 | 2026-08-10 | DiT 36.02, TE 28.22 | **requantized from Comfy-Org `ref2va_int8_convrot`** (ConvRot reversed, then MLX INT8 g64; packed rel-L2 ≈0.0073) | mere.run | "Eight-bit is the lowest published Ref2VA precision because lower precision did not meet the visual quality bar"; 512×320×124 validation on M4 Max, 1,724 s | no |
| Sawfwair/…-FastH3-VSA-DataFree-MLX-Q8 / BF16 | 301 / 529; 195 / 386 | 2026-08-29 | Q8 student 21.35 / BF16 40.14 + TE 28.22 + adapter | FastH3 4-step, 90% video-key sparsity | mere.run | BF16: 42.15 GiB MLX peak at 384×256×22; "text-only … designed for … 128 GB" [verified] | no |
| **Vayden/MiniMax-H3-MLX-q8-extended-paged** (FL2VA) | 34 / 164 | 2026-08-08 | 33.38 in 50 block pages | **82 modules Q8** (MLP blocks 21-37, all core blocks 38-49); rest at source precision; 4-block window | WeeTodd | 14.951 GB process peak at 640×384 (4 evaluations) | **yes** |
| **Vayden/MiniMax-H3-Ref2VA-MLX-q8-extended-paged** | 8 / 8 | 2026-09-09 | 58.26 payload | from official Ref2VA shards (hash-verified) | WeeTodd | "no generation or full model parity test … for publication" | yes (paged; 21.7 GB at 640×384 with 1 image) |
| Vayden/Qwen3-VL-32B-H3-MLX-q8-paged / -vision-paged | 18 / 121; 22 / 22 | 08-08 / 09-09 | 27.46 / 28.22 (adds vision page) | Q8 from ddalcu TE, paged one layer at a time | WeeTodd | **bit-exact** vs resident Q8; 27.78 → 2.60 GB peak | yes |
| Vayden/MiniMax-H3-Video-VAE-MLX-Q8 | — | 2026-08-08 | 2.94 | Q8 of 144 decoder projections | WeeTodd | **60.32 dB PSNR, cos 0.999943 vs BF16** | yes |
| appautomaton/minimax-h3-base-8bit-mlx (= yvankob mirror) | 0 / 0 (HF does not count) | 2026-08-14 | DiT fl2va 34.8 GiB + ref2va 34.8 GiB, TE 27.7 GiB | affine 8-bit g32 | mlx-h3 | — | no as a bundle |
| MrMofer/MiniMax-H3-MLX-8bit | 0 / 0 | 2026-08-20 | DiT 35.3 + TE 28.2 | pipenetwork 8-bit + rebuilt TE | patched PipeNetwork | M4 Max: 768×448 16 steps 33.9 min, peak RSS 24.7 GB; 1344×768 4-bit 8 steps ~2 h, **~57 GB**; "smaller canvases are off-distribution and degrade quickly"; VAE round trip 21.4 dB at 384×256 vs 27.9 dB at 768×448 [reported] | DiT 21.5 resident: no without streaming |
| uetuluk2/minimax-h3-mlx-rebuild | — | 2026-08-10 | scripts only | rebuilds the ddalcu 4-bit pack byte for byte from BF16 | mlx-serve | GPU `mx.quantize` differs in 1.3% of packed words, so quantize on the CPU stream [reported] | n/a |
| nanguoyu/MiniMax-H3-minirun | — | 2026-09-12 | 64 GB repack (pipenetwork 8-bit DiT + ddalcu TE) | byte-preserving, paged | Minirun (no H3 runtime yet) | — | n/a |
| SceneWorks/minimax-h3-mlx | 0 / 3 | 2026-08-14 | bf16 132.6, q8 104.3, q4 56.3 | — | SceneWorks | calibration §3.10 | — |
| FastVideo/…-Dense-DataFree-MLX-INT8/6/4 | 0 / 0 | 2026-09-01 | **no weights uploaded** | — | FastVideo | — | — |

All weights carry the MiniMax H3 Community License, under which Taiwan is inside the territory
(`../H3_OPEN_WEIGHTS.md` §3).

---

## 5. Quantization quality: what the evidence says

| Source | Measure | 8-bit | 6-bit | 4-bit | Lower |
|---|---|---|---|---|---|
| pipenetwork (teacher-forced, 20 paired observations) | video velocity rel-L2 | 0.033 | 0.061 | 0.165 | 3-bit 0.284 |
| pipenetwork (rendered at 256², off-distribution) | PSNR vs bf16 | 27.6 dB | — | 22.0 dB | 3-bit 16.3, "subject destroyed" |
| Sawfwair/mere.run (416×256×22, 3 lanes) | SSIM / PSNR vs BF16 | 0.90-0.92 / 29-30 dB | — | 0.67-0.89 / 18.7-26.0; **identity lost**, rejected | — |
| VincentGourbin Swift (M3 Max) | same-seed PSNR vs bf16 | qint8 **33 dB** | — | int4 / mxfp8 ~20 dB | mxfp4 worst |
| Vayden VAE Q8 | decode PSNR vs BF16 | 60.3 dB | — | — | — |
| Argus calibrated INT8 | weighted reconstruction objective | −48% vs RTN | — | — | no held-out render |

Sources: [verified: pipenetwork/MiniMax-H3-MLX-4bit card;
mere-run/docs/benchmarks/minimax-h3-compact-bf16-q8-m4-max.md;
https://github.com/VincentGourbin/minimax-h3-swift-mlx README; Vayden VAE card; water1234 card].

**Reading [inference]:**
- **8-bit is near-transparent**, and every source agrees.
- **4-bit is where identity breaks.** That is our hardest constraint, with two characters and four ages.
  pipenetwork's "4-bit is photorealistic at 1344×768" is about one fox, not identity. Sawfwair's Q4
  identity loss is the more relevant test.
- **Ref2VA is more sensitive than FL2VA.** Sawfwair publishes no Ref2VA below 8-bit.
- So on 32 GB, **quality means BF16 or Q8 weights reached through paging or streaming** (Argus, WeeTodd,
  yshenaw stream2, h3.c), not resident 4-bit.
- **Text encoder quantization**: no measured data. 2-bit is flagged as lossier by its own author; WeeTodd's
  paged Q8 is bit-exact against resident Q8.
- **The AdaLN cache must be exact for the schedule actually used** (mere.run measured a 0.125 max error for
  interpolated tables). The Comfy "pruned" rank-8 curve is an approximation (yshenaw, Phosphene compact).

---

## 6. Fit for driving H3 from Blender (our pipeline)

What we want: frame-locked structure from Blender, ≤9 identity images, an exact frame count, audio thrown
away. What MLX can do today:

| Mechanism | MLX runtimes | Structure lock | Identity lock | 32 GB status |
|---|---|---|---|---|
| **Fun ControlNet-Union** (depth/pose from Blender) | WeeTodd only (v1, T2VA, experimental) | frame-aligned (architecturally) | **prompt / LoRA only**, no reference images | encoder at 768² peaked 27.6 GB MLX on 22 frames; unproven at 768p×124+ |
| **Ref2VA `<Video 1>` = EEVEE beauty render, + ≤9 images** | WeeTodd (paged), mlx-serve (4-bit), appautomaton (4-bit + 2-bit TE fork), mere.run (no) | in-context, not pixel-bound (`../H3_OPEN_WEIGHTS.md` §2.1) | strong (images) | reference-video conditioning is the memory spike (§1); 480p or reduced reference density |
| **Frame-indexed guides** (repainted keyframes at frames 0, N, M…) | WeeTodd Timeline Visual Guide / Timed Keyframe; mere.run `--h3-frame` (no 32 GB fit) | anchors only | from the keyframe pixels | WeeTodd: likely |
| **First/last-frame FL2VA** | mlx-serve, appautomaton, WeeTodd, Phosphene (≥36 GB), Argus (not in low-memory mode) | endpoints | from the keyframes | yes at 4-bit (mlx-serve) or paged (WeeTodd) |
| Denoise<1 / init latent from the render | none | — | — | — |
| Viggle-Animate | none | — | — | — |
| Ref2VA Character-Swap LoRA (akatz) / Realism-People LoRA | mlx-serve `lora_paths`, WeeTodd LoRA stack, Phosphene (ComfyUI/kohya layouts; diffusers/PEFT refused) | — | — | format compatibility per file untested [inference] |

- **Exact frame count.** Every runtime snaps up to 17k+5 and we trim:
  - mlx-serve logs the snap; use `num_frames`, not `frames`;
  - Argus and yshenaw take seconds;
  - mere.run and appautomaton take frames.

  No runtime cuts the reference video to the shot for us: mlx-serve snaps it *down* and truncates it to the
  target length, and WeeTodd guides must be 17k+5 frames. [verified per §3]
- **Seed.** Exposed everywhere. MLX RNG differs from torch, so seeds do not reproduce ComfyUI runs
  [verified: PipeNetwork README].
- **62-shot overnight queue.**
  - mlx-serve: HTTP API with SSE.
  - WeeTodd: `render_headless.py --recipe` per shot.
  - appautomaton, Argus, yshenaw, mere.run: CLIs.
  - Phosphene: HTTP queue, but not on 32 GB.

  All are scriptable [verified].

**Suggested MLX test on this Mac (after the benchmark already planned in
`../LOCAL_ROUTE_REPORT_2026-10-05.md` §5) [inference]:**
1. **WeeTodd, Ref2VA paged.** Shot N05 at 640×384 and then 864×480, 124 frames:
   - `<Video 1>` = the EEVEE beauty render, as a Reference Video at reduced density;
   - 2-4 identity images;
   - a Timeline Visual Guide with the photoreal frame 0.

   Record peak footprint, then whether the camera, cut timing and faces hold.
2. **WeeTodd Fun ControlNet** (T2VA, depth) on N23 (structure-only shot, no identity need), 480p first.
   Check that the control is honoured (a wrong control video must change the output) and that the 768p
   control-encode peak stays under 25 GB.
3. **mlx-serve 4-bit REF2VA** (gabrielrocco 4-bit pack, `"fast": false`, 30 steps) on the same N05 inputs
   as the proven-runtime control, measuring the identity loss of 4-bit against WeeTodd's Q8-extended.
4. **Argus BF16 streaming** T2V on one shot as the "what full precision looks like on this Mac" reference
   and the M6 speed calibration.

**Speed on the M6 (rough, [inference]).**
- Argus BF16 on a 20-core M4 Pro is about 601 s per forward at 1344×768×124. mlx-serve 4-bit on a 16-core
  M4 Pro Mac mini is about 4.3 min per step at 960×544. If the M6 with Neural Accelerators lands at
  1.0-1.6× an M4 Pro: about **6-10 min per forward at 768p×124** and **2-4 min at 864×480×124**.
- With 8 Turbo forwards plus text encoding and VAE decode (about 5-7 min): **about 1-1.5 h per 124-frame
  shot at 768p** and **about 25-40 min at 480p**. A 209-frame shot costs roughly 2.5×.
- The film: **about 4-8 nights at 768p**, **about 1.5-3 nights at 480p**.
- 20-step base or Ref2VA video conditioning (which doubles the rows) multiplies this by 2-4×. Multi-night
  is acceptable, but Ref2VA with a reference video at 768p is a multi-week job [inference].

---

## 7. Corrections to the earlier notes

1. `../MAC_RUNTIMES.md` §2.1 lists yshenaw as "I2V". **It is text-to-video only** [verified: source §3.5].
2. `../MAC_RUNTIMES.md` lists WeeTodd "experimental H3 Fun ControlNet-Union (canny/depth/HED/MLSD/pose)".
   Add that it is **v1 (5-block) only and on the T2VA branch only**, so there are no Ref2VA identity
   references with control, and that the 768² control encoder peaks at 27.6 GB MLX
   [verified: studio/README.md, STATUS.md].
3. The PipeNetwork README's "FL2VA and Ref2VA are byte-identical" is **false**. pipenetwork packs and their
   derivatives (nanguoyu, MrMofer) are FL2VA-only [verified: HF LFS hashes].
4. `../H3_OPEN_WEIGHTS.md` §4.2 cites "32 GB Mac: mlx-serve 2-bit TE + 4-bit DiT, no timing". There is now a
   timed 32 GB run: **M1 Max 32 GB, 640×352×243, 6 steps, 33.4 min, DiT 14.5 GiB peak, zero swap**, through
   the appautomaton fork rather than mlx-serve itself [verified: datehoer/h3mlx].
5. The Phosphene "36 GB+" floor is confirmed. Its peaks scale with frame count (32.6 GB Q8 at 243 frames);
   a 36 GB Mac got SIGKILLed while building Q8 [verified].
6. Argus (24 GB, BF16) is a stronger memory result than the yshenaw Core4 number used in the route report:
   15.8 GB peak at **native 1344×768**. But it is T2V-only in low-memory mode [reported/verified].

---

## 8. Hype and risk flags

- **RobZombAI/H3MLX: hype, confirmed.**
  - It is a C/Metal fork of h3.c, not MLX.
  - No licence file (a "MIT" badge only).
  - "SOTA", "Master Optics 4K", "100% anatomical fidelity" claims.
  - Showcases built on **real celebrities' likenesses** ("Trump & Meloni", "Monica Bellucci & Brad Pitt"),
    which conflicts with the H3 licence's Exhibit A #13 on impersonation.
  - M5 Max 128 GB only; stale since 2026-09-06.
  - [verified: README, tree, commits]
- **vanch007 FastH3 V2 MLX INT8/INT6**: "virtually 100%" and "100% visual parity" with no numbers,
  0 downloads [verified card].
- **FastVideo official MLX INT8/6/4 repos**: empty of weights [verified].
- **Argus**: one burst of commits (2026-08-10..12), written by an agent, issues unanswered, a fork copy at
  `joshua23/minimax-h3-mac`. Its measurements look careful (logged, with SHA256 of outputs), but nobody has
  reproduced them [verified/reported].
- **mlx-serve default `"fast": true`** silently trades quality; turn it off for finals [verified: source].
- **ddalcu MODIFICATIONS.md** says no weights were "altered beyond the numeric quantization", which
  uetuluk2 shows is inaccurate (qkv relayout, encoder truncation, weight-norm fusion). It is a
  documentation issue, not an output bug [reported].
- **WeeTodd**: huge scope with one maintainer; nearly every H3 feature is "Experimental/unqualified"; very
  few downloads. Treat it as promising, unproven [verified].
- **Sizes vs downloads**: HF "0 downloads" on appautomaton, MrMofer and water1234 Turbo means HF does not
  track those layouts, not that nobody downloaded them [inference].

---

## 9. Gaps

- No measured run of **any** MLX runtime on an M5/M6 *base* chip, or on any 32 GB Mac with Ref2VA plus a
  reference video.
- WeeTodd at 768p×124-209 frames with references on a 32 GB-class machine: unmeasured, by the author's own
  admission.
- No visual or control-quality assessment of WeeTodd's MLX Fun ControlNet. No MLX support for Fun ControlNet
  **v2** (8 conditions).
- Whether akatz Character-Swap or fal Realism-People LoRA files load in mlx-serve or WeeTodd (key layout)
  is untested. LoRA headers were not read, to avoid touching weights.
- X/Reddit: Reddit not reachable (see earlier notes); X was seen only through search snippets (MiniMax
  official acknowledgement of Mac runs, cocktailpeanut on Phosphene).

## 10. Source index (all read 2026-10-05)

Runtimes:
- https://github.com/wee-todd/WeeTodd-Studio (README, studio/README.md, STATUS.md)
- https://github.com/ddalcu/mlx-serve (README, docs/api.md, src/gen.zig, src/minimax_h3.zig; PR #122;
  issues 126, 131, 138, 170, 316, 424, 453)
- https://github.com/appautomaton/mlx-h3 ; https://pypi.org/project/mlx-h3/ ; https://github.com/datehoer/h3mlx
  (README, references/verified-profile.md)
- https://github.com/Argus-AiTeam/minimax-h3-mac (README, generate_cli.py, pipeline.py, issues 2/3)
- https://github.com/Argus-AiTeam/ComfyUI-MiniMax-H3-MLX
- https://github.com/yshenaw/ComfyUI-MiniMax-H3-MLX-SolAttn (README, comfyui_nodes.py, generate_staged.py, staged.py)
- https://github.com/sawfwair/mere-run (README, docs/runtime/video.md, docs/model-sources.md,
  docs/benchmarks/minimax-h3-compact-bf16-q8-m4-max.md)
- https://github.com/mrbizarro/Phosphene (README, docs/H3_ENGINE.md, issues) ; https://github.com/mrbizarro/minimax-h3-mlx (branches)
- https://github.com/PipeNetwork/minimax-h3-mlx (README, issues 3-5, PRs 1/2/6)
- https://github.com/hao-ai-lab/FastVideo (docs/getting_started/installation/mlx.md, docs/cookbook/minimax-h3.md,
  fastvideo/mlx_runtime/minimax_h3_pipeline.py)
- https://github.com/SceneWorks/SceneWorks (docs/calibration/sc-22738/*.json, apps/web/src/videoModelLimits.js)
- https://github.com/VincentGourbin/minimax-h3-swift-mlx ; https://github.com/loading-awesome/MiniMax-H3-Swift ;
  https://github.com/lpalbou/mlx-gen (docs/minimax-h3.md) ; https://github.com/drowzeys/keys-Mac-TensorFold-MiniMax-H3-MLX ;
  https://github.com/nanguoyu/minirun-app ; https://github.com/AlexeyKorzhebin/minimax-h3-mlx-48gb ;
  https://github.com/skymars13/minimax-h3-mlx-64gb ; https://github.com/SawadaShusaku/minimax-h3-mlx-studio ;
  https://github.com/RobZombAI/H3MLX ; https://github.com/james-see/ltx-video-mac

HF cards and API (`/api/models/<id>?blobs=true`, `/tree/main`):
- ddalcu FL2VA-8bit/4bit, REF2VA-8bit ; antocorr 2bit-TE ; gabrielrocco Ref2VA 4/8bit ; finbase0530 8bit
- pipenetwork bf16/f32/8/6/4bit ; water1234 Argus INT8, Turbo v4 MLX
- Sawfwair FL2VA 4bit/8bit/BF16, Ref2VA-8bit, FastH3 VSA Q8/BF16
- Vayden (5 repos, gated; card text read from the public HTML page)
- appautomaton + yvankob ; MrMofer 8bit + FastH3 INT4 ; uetuluk2 ; nanguoyu ; SceneWorks/minimax-h3-mlx
- FastVideo MLX INT8/6/4 ; vanch007 INT8/6
- MiniMaxAI/MiniMax-H3 commits and FL2VA/Ref2VA trees (`main`, `5d9b308a59`)

Web:
- https://note.com/sane_weasel8589/n/n50fafc452948 (Mac mini M4 Pro 64 GB timings)
- https://smeltcore.com/recipes/minimax-h3-on-apple-m2-max-native-mlx-video-with-synchronised-audio/
- https://note.com/nao12821/n/n6ec6b23d8a8c
- https://x.com/MiniMax_AI/status/2084433790081061168 ; https://x.com/cocktailpeanut/status/2086505224659751167 (search snippets)
