# Review of H3_RUNTIME_REPORT_2026-10-05 (draft v1)

Reviewer: Fable. Date: 2026-10-05. Scope: the draft and its three notes (NATIVE_RUNTIMES, MLX_RUNTIMES,
COMFY_MPS_AND_DRIVE_MODES) read in full; the decision-bearing claims re-checked today against the primary sources
with `gh`, raw GitHub files, the Hugging Face API and `yt-dlp --skip-download`. Nothing was downloaded, installed,
run or paid for. The shot list was recounted from `story/SHOTLIST.json`.
Tags: [verified: URL] read in the primary source today; [reported: URL] a third party's claim or measurement;
[inference] my reasoning. The earlier review (`../REVIEW_FABLE_2026-10-05.md`) is assumed read; I do not repeat it.

---

## 1. Overall judgement

The research is again careful and honest about what nobody has measured, and the central finding is right: on this
Mac there is no runtime that gives frame-locked ControlNet, identity references and full precision at once, so a
two-track test is the correct next step and the ranking of the native engines (vpipe over patched h3.c) holds, and
is in fact stronger than the draft says. But the draft gets three decision-bearing numbers wrong, and all three push
the same way, against Track B as specified:

1. Track B's night budget ignores the reference-video rows the draft itself says double the sequence. At 1344x768 and
   20 steps in Mickmumpitz mode the honest figure is 20-40 nights per pass, not 7-14.
2. "Most of our shots need 124+ on the grid" is only true under an unstated ≥124-frame floor; on the 17k+5 grid
   six shots exceed 124, and the floor costs +39 % of generated frames.
3. vpipe's 8-bit preparation cannot be done on this disk at all (peak ≈184 GB vs 182 free), and Track A's stack is
   ~50 GB, not 40-43, so "both tracks at once" is impossible internally and even sequential runs need deletions.

With those fixed the plan stands, with one structural change: run Track B at the same 864x480 canvas as Track A with
the clay clip on its own canvas (a third of the cost of the draft's 768p configuration, and the only fair A/B), and
keep 768p for a small set of short close-ups where the extra latent cells pay. The h3.c path should drop to a
one-shot curiosity: its reference-video cap, its macOS 27 Ref2VA corruption report and the watchdog-panic combination
in #47 (clip plus two or more images, exactly the draft's "look plate plus character sheets") make it unfit for the
film even patched.

---

## 2. MUST-FIX

### M1. Track B time: the reference video roughly triples the step, so "7-14 nights" is 20-40
- The draft's §4 table ("Native BF16 768p, 20 steps: about 1-2 h per clip, 7-14 nights") is scaled from
  text-to-video anchors at 37-38k rows. Mickmumpitz mode packs the reference clip into the same sequence; vpipe
  measured the clip at **58 % of the packed rows** (18,160 of 31,335 at 960x544x56) and warns "Ref2VA costs more than
  its output suggests" [verified: https://github.com/tgo-app-dev/vpipe/blob/main/docs/MINIMAX-H3.md "What it costs"].
  Attention pays rows squared; with ~2x rows a step costs ≈2.5-3x [inference].
- Anchors the draft does not use: the vpipe author's **M5 base** (10-core) did 1376x768x124 in 36.5 min at 6 Turbo
  steps, ≈365 s/step, without a clip [reported: https://github.com/tgo-app-dev/vpipe/issues/3 comment 2026-08-16];
  an 18 GB M3 Pro took **6 h 47 min** for Ref2VA 1280x736x107 at 16 steps (≈25 min/step), vs 71 min for FL2VA at
  56 frames [reported: https://github.com/tgo-app-dev/vpipe/issues/17]; a 24 GB M4 Pro ran 1376x768x124 at ≈8 min/step
  under swap [reported: https://github.com/tgo-app-dev/vpipe/issues/9, AideYu 2026-08-22].
- Recount [inference]: M6 base at 768p x 124 without a clip ≈ 250-400 s/step (M5-base anchor, 12 vs 10 cores, i8_gemm
  on; bf16 with `i8_gemm` off is slower still). With the clip at the same canvas: ≈700-1,200 s/step. 20 steps ≈
  4-7 h per 124-frame shot; the film at the draft's ≥124 floor (64 clip-equivalents) ≈ 250-450 h ≈ **25-45 ten-hour
  nights**, plus retakes. Say so. "Run time is not a constraint" has a limit the user should see in nights.
- Fix: present Track B at **864x480 with the clip on its own canvas** (≈15k + 15k + 2k rows) as the primary B
  configuration: ≈300-450 s/step on the M6 → 1.7-2.5 h per shot → 11-16 nights per pass, and 768p only for short
  hero shots (section 5).

### M2. "Most of our shots need 124+ on the grid" is wrong unless a ≥124 floor is imposed, and the floor is a choice
- Recount from `story/SHOTLIST.json` (62 shots, 5,157 cut frames): on the 17k+5 grid the sum is **5,716** frames;
  only **6** shots exceed 124, **16** exceed 107, **28** exceed 90, **28** are ≤73. Padding every shot to ≥124 gives
  **7,943** frames (+39 %) [verified: my recount; matches the earlier review's 7,943].
- The floor rests on one tooltip ("trained range is ~124-362", ComfyUI) while every runtime in the notes runs short
  clips: Bambushu validated 73-frame I2V, h3.c's reference preset is 22 frames, vpipe measured 39/56/90-frame clips,
  Mickmumpitz rounds *down* with 90 as his minimum [verified/reported in the notes]. Quality at 39-73 vs 124 is
  unmeasured. It decides 39 % of every night budget in this report and whether h3.c's #47 cap excludes 16, 28 or all
  62 shots. Make it an explicit night-one test (N23 at 39 vs 124; N16 at 73 vs 124), and state the convention in
  every time estimate.

### M3. h3.c (1c) is less fixable than the draft says: three open corruption classes, one with a fix, plus a panic
- The draft's fix list for h3.c is "blocked SDPA and a float64 check on the M6". That addresses one class. Two more
  are open and not addressed by blocked SDPA:
  - **Ref2VA noise on macOS 27**: M3 Ultra 96 GB, **macOS 27.0**, Ref2VA with one `--ref-image` at 864x480 x 56 →
    full-frame noise at 4 and 20 steps; clean at 512x288; **not fixed by PR #64** with or without forced splitting
    [reported: https://github.com/antirez/h3.c/issues/16, jasonfei007 2026-09-28]. This is the user's OS and the
    draft's canvas.
  - **Prompt-dependent structured noise** on an M2 Max 32 GB at 480x864 for ≥56 frames (≈6.9k rows, below the 9.1k
    band where blocked SDPA matters), deterministic, survives seed/canvas/RoPE knobs
    [reported: https://github.com/antirez/h3.c/issues/72, 2026-10-04].
- The draft's h3.c Mick-mode recipe ("look plate plus character sheets" with a clay clip) is the combination #47
  hard-blocks: "**reference video + reference images** ... the denoise stage triggers watchdog panics with ≥2 images +
  1 video (4 verified panics, including after a fresh reboot)" on M5 Max and M3 Ultra [verified:
  https://github.com/antirez/h3.c/issues/47]. The 90-frame cap comes from the Qwen causal-GQA kernel holding a whole
  score row in 32 KB threadgroup memory; PR #64 says "Causal GQA unchanged" and neokree's work is DiT-only, so the cap
  survives every fork [verified: PR #64 body; neokree docs]. The video is truncated to the output length, so the cap
  is on output frames (90 pass, 120 fail with the same clip) [verified: #47 table].
- Verified as stated: the "M5" name gate (h3_gpu.m L364, L531-534, L617) and `--ssd-streaming` turning off every
  int8 path (h3_dit.c L1633-1639) [verified: https://github.com/antirez/h3.c]; neokree's float64 oracle and the
  N≈9,100 error jump [verified: https://github.com/neokree/h3.c/blob/main/docs/720p-blocked-attention.md].
- Fix: demote 1c to "one-shot comparison on N16 with the clip plus **one** image only, after a 864x480 one-image
  Ref2VA sanity run"; do not plan the film on it, and do not call blocked SDPA "the fix".

### M4. vpipe evidence is stale in the table, and its shipped quality default is lossy
- "Refused or stalled on a 24 GB M4 Pro (#3, #9)": both issues are **closed**; the maintainer fixed the planner twice
  and the reporter confirmed the 1376x768x124 run "completed end-to-end" with the GPU at 99 % (≈8 min/step under
  swap, 4-bit) [verified: https://github.com/tgo-app-dev/vpipe/issues/9 thread]. On 32 GB with ~10 GB spare the
  resident set is larger and swap smaller [inference from the Memory section].
- "8-bit ... near-identical (27.6 dB)": that number is pipenetwork's **MLX** 8-bit at 256², teacher-forced, not
  vpipe's quantizer; vpipe publishes no fidelity number for its 8-bit and says only "Quality, at the price of disk"
  [verified: MINIMAX-H3.md "Why 8-bit and not 4"]. Tag it, and add Sawfwair's Q8 SSIM 0.90-0.92 as the second
  8-bit data point (MLX_RUNTIMES §5).
- Every shipped vpipe pipeline sets **`i8_gemm: true`**, "an opt-in **lossy** accelerated mode ... It changes the
  picture slightly, so turn it off when you are judging output" [verified: MINIMAX-H3.md settings table]. The 18 GB
  reporter ran finals with `i8_gemm=false`. The draft never mentions it; the A/B and finals must set it false, and
  the time estimates above assume it is **on**.
- M6 handling, which the draft left "unchecked", is answerable: the matrix-core paths are gated on
  `supportsFamily(GPUFamilyApple10)`, "true on M5 and any newer Apple GPU" [verified:
  apple-silicon/metal-compute/metal-compute.cc comment, https://github.com/tgo-app-dev/vpipe]. So the M6 takes the
  M5 fast paths by capability, not by name. Untested on an M6 still, but not name-gated like h3.c.
- Two traps for night two, both verified in the doc: `max_prompt_tokens` on `video-ref-encoder` defaults to
  **16,384** and the encoder "refuses outright rather than truncates" when the clip's vision tokens exceed it (the
  chain example raises it to 65,536-131,072); and a malformed reference set exits **0 with no MP4** ("reference rows
  are not [n, 96] / [n, 32]; skipping") [verified: MINIMAX-H3.md; issue #17]. The queue script must check that the
  output exists.

### M5. Disk: neither "both tracks" nor vpipe 8-bit fits the internal drive; the draft's numbers are off
- Track A (ComfyUI): Ref2VA-Pruned Q5_K_M 14.07 + TE Q4_K_M 14.58 + video VAE fp16 5.21 + audio VAE 0.61 + CN 2.0
  bf16 8.38 + int8 4.53 = **47.4 GB**, plus ~2 GB LoRAs, FaceRefine detectors and an ~8-10 GB torch venv
  [verified sizes: HF API Abiray/MiniMax-H3-Pruned-GGUF, realrebelai/MiniMax-H3_GGUFs, Comfy-Org/MiniMax-H3]. Say
  ~50 GB plus the environment, not 40-43.
- vpipe BF16 Ref2VA repack: transformer 66.28 + TE bf16 51.51 + VAE 5.21 + audio 0.61 = **123.6 GB** [verified: HF
  API Comfy-Org/MiniMax-H3]. 8-bit preparation keeps source and output on one filesystem (hard links) and peaks
  "~180 GB" by the doc; with Ref2VA it is ≈184 GB by the sizes [verified: MINIMAX-H3.md "Disk space"; inference].
  **It does not fit 182 GB free**, so "8-bit if disk allows" must become "8-bit only on an external drive or after
  Track A is deleted; otherwise run the bf16 repack un-quantized (the doc says it is a complete, runnable model)".
- h3.c official Ref2VA tree: 66.28 + 66.73 + 10.42 + 0.61 = **144 GB** [verified: HF API MiniMaxAI/MiniMax-H3]. OK.
- Answer to the draft's open question 3: sequential works, but only as Track A first (≈60 GB with env), then delete
  its DiT+TE (28.6 GB, re-downloadable) before fetching the 124 GB repack; 124 + 60 = 184 > 182 otherwise. An
  external drive the user already owns is simpler; "nothing paid" rules out buying one.

### M6. Track A memory plan still assumes the int8 ControlNet patch stays int8 on MPS
- ComfyUI disables native INT8 on MPS unconditionally (#16458 open) and the 32 GB Air report ran int8 through
  "comfy's int8 path" [verified in the earlier review S5]. The draft's primary row (Q5_K_M 14.07 + CN int8 4.53 =
  18.6 GB weights, 23-24 GB peak) holds only if the patch is served weight-only without a bf16 expansion. If it
  dequantizes on load, weights are 22.5 GB and the 124-frame peak lands at 26-27 GB, over the 26.8 GB ceiling
  [inference]. Make "CN patch resident size" the **first** measurement of night one, and make Q4_K (11.56) + CN bf16
  (8.38) = 19.9 GB the planned configuration until Q5 + int8 is shown to fit.

---

## 3. SHOULD-CHANGE

### S1. Present the ranking on two axes, not one list
1a/1b/1c reads as a quality order; it is "mode fit" (1a) versus "precision" (1b, 1c). Put the table on two axes
(structure lock × precision) and say in one sentence that the user's choice of H3 was made on Mickmumpitz-style
results, which are Track B's *mode* run at 768p on CUDA, and that Track A is the only Mac route to a frame lock. The
vpipe-over-h3.c order is correct and now better supported (M3, M4); say "vpipe is the native engine; h3.c is a
cross-check", not "1b/1c".

### S2. The external-SSD cost is overstated for h3.c and understated for vpipe bf16
h3.c streams two BF16 block slots with a background reader, uncached reads, and prefetch; a 1344x768 10 s run read
194.5 GiB in 58 s (3.3 GiB/s) with **"unhidden wait 0.004 s"** [reported: https://github.com/antirez/h3.c/issues/16,
LewnWorx 2026-08-28; mechanism verified: README "SSD streaming"]. That is ≈32 GiB per evaluation; at 1.2 GB/s it is
~27 s of reading hidden behind a 300 s+ step [inference]. vpipe bf16 re-reads up to the whole 66 GB transformer per
forward minus whatever stays resident, and the doc does not claim overlap ("the same clip, more time in the storage
path") [verified: MINIMAX-H3.md]; worst case ≈55 s/step unhidden at 1.2 GB/s. Replace "+20-30 s/step" with
"h3.c: hidden by prefetch at our sizes; vpipe bf16: up to ~1 min/step; measure `H3_PROFILE` / vpipe log".

### S3. Reference-video scaling: say what the default does and that scaling is a fidelity trade
Both ComfyUI and vpipe put a reference clip on a **768-short-edge canvas capped at 768x1344**, so a 1080p EEVEE clip
costs ≈37k rows at 864x480 output; a clip pre-scaled to 864x480 costs ≈15k [verified: ComfyUI `adapt_canvas` and the
`vw*vh < cw*ch` branch in nodes_minimax_h3.py L35-46, L321-325; vpipe "reference clip canvas 1344 × 768 (default)"].
vpipe's maintainer measured `short_edge: 0` at the same seed and got a *different generation* (jacket lost, setting
collapsed toward the clip) and keeps 768 as the default because "a reference the model was trained to see upscaled is
what it gives" [verified: MINIMAX-H3.md "What it costs"]. So "scaled to the canvas" is the right memory move but must
be A/B'd once, not assumed free.

### S4. Mickmumpitz: the video is verified, the workflow numbers are not re-verifiable by me
Video 2026-08-12, 55,237 views, description: "No ControlNets, no LoRA training, no depth or edge extraction. You
load your playblast, add reference images ... Why you should only ever load one reference video" [verified:
yt-dlp metadata, https://youtu.be/Q2oVBVQNQ_U]. The Patreon post returns 403 to a fetch, so 1344x768, Turbo 4-step,
20-step `res_multistep` quality mode and SigmaShift 12/5 stay [reported: COMFY note's parse of the JSON]. Tag them.

### S5. Bambushu #2: state what it is
One report, one reporter, zero maintainer replies; M5 Max 128 GB; **PyTorch 2.12.0** (not 2.13), mtlflashattn 0.2.0,
a custom launcher; the reporter writes "OS causality is unproven" and asked for a recipe, not a diagnosis; the
5D-pad probe that did not reproduce was the reporter's [verified: https://github.com/Bambushu/minimax-h3-mac/issues/2].
The jump ratio is a good gate (cheap, numeric) but it should run on **both** tracks: CPU decode of the same latents
was also bad, so the fault is in sampling, and h3.c shares MPSGraph with PyTorch-MPS while vpipe and MLX do not
[inference; supported by the independent macOS 27 h3.c report in M3].

### S6. ComfyUI claims that checked out, and two updates
References with Fun Union: commit 02aa7078 / PR #16020, 2026-09-01 [verified]. The control latent is fitted to the
target frame count and the VAE output must equal the target shape or it raises [verified: nodes_minimax_h3.py
L427-437]. #16673 still open, 0 comments [verified]. New: PR #16712 (open) only changes packing data movement, no
sampling change [verified: PR body]; Comfy-Org now also ships `ref2va_pruned_w6a8` (15.98 GB) and
`ref2va_pruned_fp8_scaled` (20.96 GB) [verified: HF API]; whether either runs on MPS is unknown, so they are A/B
candidates only if GGUF Q5 disappoints.

### S7. 480p → 1080p has no plan in the draft
Track A delivers 864x480; the film is 1080p. Options to name: Lanczos + mild sharpen (baseline, no shimmer); the
community **H3 latent upscaler v1** (3D conv, temporal, 0.69 GB bf16, 242k downloads, ComfyUI; low-res sample →
latent upscale → refine at target) [verified: https://huggingface.co/LBH-123-AI/Minimax_h3_latent_Upscaler], which on
this Mac is bounded by the same 768p-x-124 memory ceiling as a direct 768p pass, so it only helps ≤124-frame shots;
vpipe's VOSR 2.0 is a **photo** restorer run per frame [verified: docs/VOSR-2.md] and will shimmer like SeedVR2.
Test flicker on the benchmark before promising anything.

### S8. Audio/lip sync per track
The draft names NativeAudioLock for ComfyUI only. State the equivalent for Track B: the vocal stem goes in as the
clip's soundtrack or `<Audio 1>` (vpipe `condition_audio_timestep 1.0`; h3.c `--ref-video-audio`), the prompt
names the singing once, and H3's generated audio is discarded at conform. The song is wordless, so the metric is
jaw-open vs vocal RMS, not phonemes.

### S9. Time estimate for Track A: fine, but name the driver
Bambushu's 12:52 for 480x864x124 at 8 steps is a Q5_K_M GGUF on an M5 Pro 48 GB; the per-step cost on MPS is
dominated by city96's per-layer dequant (≈5.7x CUDA at Q8) [verified in the COMFY note]. 40-60 min per 124-frame
clip and 4-6 nights per pass at the ≥124 floor is consistent; 3.5-4.5 nights without the floor.

### S10. Tone: estimates presented as facts
- §1 "stream full-precision weights at 768p in 10-20 GB": 12.7 GB is one M1 Max run at 124 frames [reported];
  15-20 GB at 209 frames is [inference].
- §2 1b "near-identical" (see M4).
- §4 "Streaming reads the DiT every step, so an external drive adds roughly 20-30 s per step" (see S2).
- §4 "7-14 nights" (see M1).
- §3 "Structure and timing are frame-locked" for Track A: architecturally true [verified code], never shown on a
  Mac; keep "frame-aligned by construction, unproven on MPS".
- §2 1a "two 32 GB MacBook Air runs": both at ≤0.2 MP and ≤73 frames, no ControlNet (earlier review S10).

---

## 4. Missing options and risks

### Options
1. **Hybrid A + B by shot class.** Track A for the film; Track B (vpipe, 768p, 20 steps) only for the 14 close-ups
   and ECUs (face ≥ 1/3 frame: S23, S28, S29, N06, N08, N10, N11, N16, N21, N24, N25, S43, S45, S49), all ≤73-124
   frames, where 768p doubles the face's latent cells and the clip adds little structure risk. Cost ≈ 14 x 3-5 h ≈
   2 extra nights, not 25-45 [inference from M1].
2. **Ask vpipe for Fun ControlNet before porting it.** The maintainer fixed four H3 bugs in 1-3 days and already
   carries a side-branch injection (VDN) [verified: issues #2/#5/#10/#23; docs]. Opening the request on night one is
   free; the 1-2 week port is the fallback, not the plan.
3. **Track B at the output canvas** (864x480, clip at `short_edge 0`) as the fair A/B partner (M1).
4. **Clay vs EEVEE beauty as `<Video 1>`** on one shot (N05): clay carries no rain, lamp pools or neon; the beauty
   pass carries them and the CG face. One extra run decides which leaks less.
5. **The ≥124 floor test** (M2).
6. **Keep the ComfyUI stack regardless of the winner**: FaceRefine and NativeAudioLock are ComfyUI nodes and can
   post-process vpipe output; the draft's disk plan should keep that in mind.

### Risks not named
- **macOS 27.0 is the user's OS and has two independent H3 corruption reports** on it (PyTorch-MPS Bambushu #2;
  h3.c Ref2VA #16). vpipe's own kernels are the hedge; MLX runtimes are the other.
- **N10 "NEVER GIVE UP"**: the control pass (A) and the clay clip (B) must carry a blank card; Mick's template line
  "No on-screen text" belongs in every prompt; composite afterwards [project CLAUDE.md].
- **Rain**: depth and clay carry none; the 2.0 **Gray** control is untested anywhere for CG→real; rain will come
  from the prompt in both tracks. Measure flicker on a static region and the rain density shot to shot.
- **Two-character cross-contamination** (N05, N04, N09, N10, S10, S14): keep N05 in the test; score his crop
  against her sheet.
- **Age looks**: four sheets, one face; score ArcFace across shots within a look and between hy17 and hy26.
- **FaceRefine** has no Mac report and two closed bugs worth knowing ("pure noise at the end of clip",
  "H3PerFrameDenoise swallows the denoise") [verified: issue list, https://github.com/Carasibana/ComfyUI-H3-FaceRefine];
  gate it like any other stage.
- **vpipe sizes**: height must be a multiple of 32 (864x480 and 1344x768 are fine) [verified: issue #3].
- **Thermal/watchdog**: one job at a time, display asleep (vpipe: "Metal buffers are wired ... a second large model
  ... exhausts it" [verified]; h3.c #72 watchdog kill with two instances [reported]).
- **Nothing new on Mac in the last 7 days**: GitHub shows no M6 report in any H3 repo; FreeVideo (740 stars, VDN,
  "8 GB VRAM") and the xmarre Sol/Flow-Aligned nodes are CUDA; the only new h3.c activity is a web UI and an AMD port
  [verified: GitHub search 2026-10-05].

---

## 5. Arithmetic check

| Item | Draft | Recount | Verdict |
|---|---|---|---|
| Cut frames | 5,154 | 5,157 (fps rounding) | OK |
| 17k+5 grid, no floor / ≥124 floor | implicit ≥124 | 5,716 / 7,943 | state the convention (M2) |
| Shots > 90 / > 107 / > 124 on the grid | "most need 124+" | 28 / 16 / 6 | wrong without the floor (M2) |
| Tokens 864x480 x 124 (+ clip at canvas) | 15.5k (+15k) | 15.0k + ~0.5k (+15k) | OK |
| Tokens 1344x768 x 124 (+ clip) | 38k (+37k) | 37.3k + ~0.7k (+37.3k) | OK |
| Track A peak, Q5 + CN int8 | 23-24 GB | 23-24 if int8 stays int8; 26-27 if expanded | M6 |
| Track B s/step at 768p x 124, no clip | 185-365 | 250-400 (M5-base anchor, i8_gemm on) | low end optimistic |
| Track B s/step with clip | not given | ≈700-1,200 | M1 |
| Track B nights at 768p, 20 steps, ≥124 floor | 7-14 | 25-45 | M1 |
| Track B nights at 864x480, clip at canvas | not given | 11-16 | add |
| Track A nights at 480p, 20 steps | 4-6 | 4-6 with floor, 3.5-4.5 without | OK |
| Track A disk | 40-43 GB | 47.4 GB + env | M5 |
| vpipe bf16 repack | ~120 GB | 123.6 GB | OK |
| vpipe 8-bit prep peak | ~180 GB | ≈184 GB > 182 free | M5 |
| h3.c Ref2VA tree | ~144 GB | 144 GB | OK |
| External SSD per step | +20-30 s | h3.c ≈0 (hidden); vpipe bf16 ≤~55 s | S2 |

---

## 6. Revised test plan

**Night 0 (≈7 GB, one hour, before any DiT).** H3 video VAE fp16 round trip on MPS of one frame of N05, N16, S50,
N23 at 864x480 and 1344x768 (the earlier review's step 0, dropped by the draft). It bounds face identity per
resolution, exercises the MPS 5D-pad path, and calibrates the 17-frame boundary metric on known-good frames.

**Evening 1, Track A (ComfyUI on MPS), in this order.**
1. Install; download Q4_K **and** Q5_K_M, CN 2.0 bf16 and int8, TE Q4_K_M, VAEs.
2. Measure the resident size of the CN int8 patch on MPS with a 39-frame dummy (decides Q5 vs Q4, M6).
3. Control honoured: N23 at 39 frames with the right depth, then a wrong depth; the clips must differ.
4. Frame floor: N23 at 39 vs 124; N16 at 73 vs 124. Judge by eye and by boundary ratio (M2).
5. N05 at its grid length (107) and N16 at 73, 864x480, 20 steps, depth (+pose on N05), 3-6 refs, Q4+bf16 CN or
   Q5+int8 per step 2. Record peak footprint, s/step, frame count, NaN/black, boundary ratio.
6. S50 at 209 frames (memory). If it fails at Q5, retry Q4; if it fails at Q4, S50 is a split-or-EEVEE shot.
7. Overnight: N05 again with Gray 0.4 added; N05 with the fal Realism-People LoRA 0.7.

**Evening 2, Track B (vpipe), after deleting Track A's DiT+TE or on an external drive.**
1. Fetch the bf16 Ref2VA repack (123.6 GB); run it un-quantized, streamed. `i8_gemm: false`, no Turbo, 20 steps,
   shifts 12/3, `max_prompt_tokens` 65,536, queue script checks the MP4 exists.
2. Open the Fun ControlNet feature request on the vpipe repo (free).
3. N05 and N16 at **864x480** with the Workbench clay clip pre-scaled to 864x480 (`short_edge 0`), look plate +
   sheets. Same seeds as Track A are not comparable across engines; compare on the metrics, not the pixels.
4. N05 with the EEVEE beauty clip instead of clay (leakage A/B).
5. N16 at 1344x768 with the clip at 768 (the hero-close-up configuration; ≈3-5 h).
6. Optional, only if a night is spare: patched h3.c on N16 at 73 frames with the clip plus **one** image, after a
   one-image Ref2VA 864x480 sanity run; abandon at the first noise frame.

**Metrics (both tracks, every clip).** Edge-overlay IoU vs the Blender outline (mean and worst frame); ArcFace cosine
vs the age sheet (mean, 5th percentile) and his-crop-vs-her-sheet on N05; CG-look leakage by eye on a contact sheet;
17-frame boundary ratio ≤1.3; static-region flicker (mean per-frame LPIPS); rain visible and stable; exact frame
count; peak footprint ≤25 GB, zero swap growth; s/step and unhidden read wait; output file exists.

**Decision gate.**
- Track A passes control-honoured, boundary and identity on N05 → **A is the film route** (4-6 nights/pass), with
  FaceRefine on medium shots and Track B at 768p for the 14 close-ups if N16-at-768p beat N16-at-480p visibly.
- Track A fails control-honoured or boundary on macOS 27 → B is the only route; quote it at 864x480 (11-16 nights)
  and decide whether guidance-level structure is acceptable per shot, with the vpipe CN request as the hope.
- Both fail on N05 → keep the two-character shots as EEVEE or re-plan them; do not spend a week on an h3.c port.

---

## 7. Recommended decision path

1. Fix M1-M6 in the report; the ranking survives, the night budgets and the disk plan do not.
2. Night 0, then Track A first: it is the cheap track (≈60 GB with env), it answers the pivotal unknown (does Fun
   ControlNet run on MPS on macOS 27), and nothing in Track B depends on it.
3. Track B at 864x480 with the clay at its own canvas, bf16 streamed, `i8_gemm` off; 768p only on N16.
4. Decide by shot class: A for the film if it passes, B at 768p for close-ups, EEVEE for what fails.
5. Quote the film in nights only after the benchmark: the realistic range is 4-6 nights (A) or 11-16 (B at 480p)
   per pass; 768p Mick mode for the whole film is 25-45 nights and should not be presented as 7-14.
