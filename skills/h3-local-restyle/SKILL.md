---
name: h3-local-restyle
description: Restyle Blender/CG shots into photoreal OR Japanese-anime video LOCALLY on Apple Silicon Macs with MiniMax H3-Base (open weights) in ComfyUI on MPS - Ref2VA GGUF + Fun ControlNet-Union 2.0 driven by exact Blender depth passes, identity locked by reference pictures (photo or drawn anime masters, e.g. from the user's own photos), frame-exact on H3's 17k+5 grid, staged to fit 32 GB, with report/Drive-export/cleanup tools. Use when the user wants free/local 3D-to-real, render-to-anime or render-to-real with H3, H3 on a Mac, depth-controlled H3, character-consistent H3 shots, or mentions ComfyUI-H3, Fun ControlNet, Ref2VA, TaoMate, Acc8, GGUF H3. Shots can be farmed out to other Macs with the mac-fleet skill. Paid fal routes live in the render-to-real skill.
---

# H3 local restyle (Mac, ComfyUI on MPS)

Status: built 2026-10-05 for the "Y sin embargo" MV (videos/y-sin-embargo-mv). 2026-10-07: photoreal dropped by the
user; current route = Japanese anime at a fixed 1024x576, Acc 8-step, upscaled to 1080p on the M4 (mac-fleet);
update this file with measured numbers after each milestone (user rule: improve the skill as you go, research
current best practice before choosing tools).

ComfyUI-side files are bundled in this skill's `comfyui/` folder: `h3_stage_io.py` (custom node: copy into
`~/ComfyUI-H3/custom_nodes/`), `run_server.sh` (launcher with the MPS watermark env) and `requirements.mac.txt`
(ComfyUI requirements minus the template/doc packages). Backed up with the other project skills in the private
repo `Novalien0424/Generate_Video` under `skills/` (`skills/sync.sh pull|install`).

Canonical implementation (project-local, reuse by copying/adapting):
- `blender/tools/render_passes.py` - depth pass from a saved shot .blend (material override emitting camera Z,
  Raw view, 16-bit PNG; rain/haze/volume objects hidden; DOF OFF; background = far) + `heads.json` (per-frame
  screen-space head circles from each armature's `head` bone).
- `restyle/h3/tools/depth_to_control.py` - inverse depth, normalized once per clip (p1..p99.5), near = white,
  heads blurred (CG face shape must not compete with identity pictures), 8-bit PNG frames + contact strip.
- `restyle/h3/make_prompts.py` + `identity.json` - official H3 six-section full-reference prompts for every shot;
  identity block per look pasted verbatim; picture order fixed; <= 9 pictures; no negations (cfg 1, no negative
  branch); the face IS the pictures ("Her face is exactly the face in <Picture 1> ... and <Picture 2>").
- **`restyle/h3/comfy_staged.py` (use this)** - the same job as four small prompts per shot, with POST /free
  between them, because on MPS "offload to CPU" is the same RAM: enc (Qwen TE + VAEs + pictures ->
  `H3SaveStage`), ctl (VAE -> `H3EncodeControl`, the depth latent precomputed), samp (GGUF DiT [+LoRA] +
  `H3FunControlApplyLatent` + ControlNet patch -> `H3SaveStage <name>_out`), dec (VAE -> frames). Custom nodes:
  `~/ComfyUI-H3/custom_nodes/h3_stage_io.py`. Logs seconds, peak footprint and swap per stage.
- `restyle/h3/comfy_job.py` - single-prompt version (thrashes on 32 GB: TE stays resident while sampling);
  keeps the shared presets/models and `api()`. It builds the API graph and queues it: UnetLoaderGGUF -> [LoRA] -> MiniMaxH3SigmaShift
  -> MiniMaxH3FunControlNetApply(depth, strength 0.8, end 0.6) ; CLIPLoaderGGUF(type minimax) ->
  MiniMaxH3ReferenceToVideo(864x480, grid length, ref_images.ref_image_N) -> SamplerCustomAdvanced -> VAEDecode ->
  SaveImage. `--wait <prompt_id>` resumes; `--refs-dir refs_smoke` = CG stand-ins for mechanics tests only.
- `restyle/h3/tools/memlog.sh` - process footprint + swap every 3 s.
- Research behind every choice: `restyle/research/local/h3/*.md` (runtimes, drive modes, consistency, Draw Things,
  Fable reviews).

## Setup recipe (this Mac: M6 32 GB, macOS 27)
1. `git clone --depth 1 https://github.com/Comfy-Org/ComfyUI.git ~/ComfyUI-H3`; own venv (`uv venv --python 3.12`),
   torch 2.14.x. Never touch `~/Projects/Generate_Video/.venv-mv` (torch 2.8 pin).
2. **PyPI crawls here (~20 KB/s); use `--index-url https://mirrors.aliyun.com/pypi/simple` (~1.2 MB/s).**
   Install `requirements.txt` minus `comfyui-workflow-templates` and `comfyui-embedded-docs` (hundreds of MB of
   example media; headless server doesn't need them; the startup error about templates is harmless).
3. Nodes: city96/ComfyUI-GGUF @6ea2651 + `gguf==0.18.0`; kijai/ComfyUI-KJNodes (PatchTritonVAE import error is
   harmless: triton is CUDA-only); pawel-mazurkiewicz/ComfyUI-AppleSilicon-FP8 v1.3.4 (+ mtlflashattn, ninja):
   reroutes SDPA to Metal flash attention; detects M6 as matrix-unit capable.
4. Weights via `hf download` (HF ~11 MB/s): Abiray `MiniMax-H3-Ref2VA-Pruned-Q4_K_M.gguf` (11.6 GB, Q5_K_M 14.1);
   realrebelai `qwen3vl-32B-MiniMax-H3-Q4_K_M.gguf` (14.6); Comfy-Org video VAE fp16 (5.2), audio VAE fp32 (0.6),
   `minimax_h3_fun_controlnet_union_2.0_pruned_bf16` (8.4; int8 4.5 runs through a dequant fallback on MPS);
   LoRAs: Kijai `minimax_h3_taomate_3step_lora_avg_rank_19_bf16` (182 MB). Symlink into models/{unet,
   text_encoders,vae,model_patches,loras}.
5. Launch `~/ComfyUI-H3/run_server.sh` (`--use-pytorch-cross-attention --cache-none --disable-smart-memory
   --reserve-vram 4`, `PYTORCH_ENABLE_MPS_FALLBACK=1`). Never `--force-fp16`, `--fp16-*`, `--fast`.

## Measured on the M6 32 GB (2026-10-05, N08, 56 frames, 864x480, Q4 GGUF + CN 2.0 bf16 + Qwen Q4, TaoMate 3)
- Staged: enc 67-72 s, ctl 209-215 s, samp 572-634 s (incl. load), dec 51 s -> ~15-16 min per 56-frame shot.
  Peak footprint 24-25 GB in enc and samp; swap grows ~6 GB (tight but runs). Exact frame count, no black frames.
- Control honoured: feeding another shot's depth changed framing to match it (the #16673 fear does not apply to
  the precomputed-latent ControlNet path).
- TaoMate drafts need CN strength 1.0, end 1.0 (0.8/0.6 = control on ~2 of 3 steps; a pillar was dropped).
- Always put time of day + palette in the prompt (without "night" H3 made dusk).
- Identity carries even at 3 steps: buffalo_l median 0.54 / p10 0.49 vs the (stand-in) reference, margin 0.43.

## MANDATORY: clean up after every generation (user rule, 2026-10-06)
Leave only: the videos (exported to Drive), prompts (prompts/, identity.json, staging.json, refsets/), essential
records (runs/*.json + *_usage.csv, reports/*.md|json|jpg|mp4, refs/REFS.json), the chosen reference pictures and
master faces (+ their prompts and candidates_sheet.jpg), and the final outputs. Everything else is scratch:
- automatic, per step: `comfy_staged.py` deletes its own `output/h3_stages/<run>*.pt` after a successful run;
  `depth_to_control.py` deletes `depth_raw*` after writing the control (`--keep-raw` to keep); `make_refs.py`
  deletes unchosen seeds; `night_report.py` deletes segment pieces;
- end of every batch: `export_audit.py` (videos + index to Drive) THEN `python3 restyle/h3/cleanup.py --apply`
  (frames of exported runs, stage files of finished runs, raw depth, retired controls, refs_work/, refs_smoke/,
  unchosen masters, ComfyUI input copies, logs). It protects runs still in progress and frames a pending report
  needs. Run it dry first if unsure; report what was freed.
- never delete: anything not yet exported, control frames a queued job uses, model weights, the Drive audit
  folder.
- when the film (or a delivery) is finished: the project-level `tidy.py` of opus-video-pipeline (see its Tidy
  step; the project's `tidy.json` protects restyle/h3/, which this cleanup owns). Blender PNG renders are
  intermediates once their shot clips are on Drive: Y sin embargo's audits read the Drive `<ID>_handles.mp4`
  through `restyle/h3/tools/blender_ref.py` (frame ranges in renders/meta/blender_frames.json).

## Night 0 lessons (2026-10-05/06, N04-N08 rain segment, real photoreal refs from one master face)
- Speed at TaoMate 3 steps, 864x480: ~17 s of compute per output frame (14-34 min per shot; sampling ~65%,
  depth VAE-encode 3.5-6 min per shot). Whole film (5,699 grid frames) ~2.7 ten-hour nights per pass.
- Faces hold: close-ups scored 0.63 / 0.54 vs the look's pictures (buffalo_l). Wides: faces < 48 px, unscorable.
- Two people in frame, one seen from behind -> H3 gave both the visible person's identity (two Hais). Fix that
  worked: `staging.json` per shot (who is where, what is visible, "two different people: a young woman and an
  older man") + a back-view picture of the hidden-face character. Score such shots as n/a, judge by eye.
- 20 steps OOMs on MPS at the very end of sampling (24.7/24.96 GiB) even with euler + chunked FF: use
  `comfy_staged.py --split-steps 10` (two prompts, /free between).
- TaoMate keeps identity but drifts framing in close-ups and drops flat planes (pillars) even at CN 1.3 without
  head blur; compare 20-step runs before choosing the film preset.
- `make_refs.py`: master -> each look picture in ONE edit (Qwen-Image-2.1 8-bit mflux bundle, ~3.7 min/image,
  21 GB peak); scores vs master: front 0.94-0.96, 3/4 0.76-0.80, body 0.75-0.90, singing 0.67.

## Night 1 lessons (2026-10-06, Acc 8-step, resolution vs face size)
- Face size decides resolution, not shot length. Hai's face, same seed, buffalo_l vs his pictures:
  N07 (medium) 864 -> 0.11-0.14 (~40 px, smeared), 1024 -> 0.16-0.32, 1344x768 -> 0.40-0.47 (60-80 px, clean);
  N05 (medium-close) 864 -> 0.27-0.51 (80 px), 1024 -> 0.42-0.53 (90 px, clean);
  N04 (wide) 864 -> 20-35 px, 1024 -> 44 px, still deformed; 1344 -> 60 px, match 0.19-0.41, a real face but
  soft, and the layout drifted (she entered from the wrong side): watch control adherence on wides at 1344.
  1344 x 73 frames: 192 min, peak 32 GB footprint / 16.5 GB swap, fits.
  Rule of thumb: a face needs >= ~60 px tall in the OUTPUT to hold identity. Pick the film's resolution from the
  smallest face that must read. The user wants ONE fixed resolution for the whole film, not a per-shot mix.
- Cost per output frame at Acc8 split 4+4: 864 ~32-35 s, 1024 ~48-66 s, 1344 ~108 s (N07, 56 frames, 101 min).
  Peaks: 30-31 GB footprint and 16-18 GB swap at 1024 x 107 frames and at 1344 x 56 frames; watchdog never fired.
- `night_report.py` reuses a shot's earlier entry from report.json once its frames were cleaned up, and builds
  the song preview from the exported Drive clip, so a tag's report can be re-run after cleanup.
- Review tools (read the Drive clips, so they work after cleanup): `tools/ab_video.py` (before/after side by
  side, cut to the edit, each shot with its own song stretch) and `tools/face_compare.py` (one person's face
  cropped per run with px size + match score). `drawtext` needs `/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg`.
- ffmpeg mux of a single short clip with `-shortest` dropped the last 2 frames; trim the audio with `-t` instead.

## Anime style (2026-10-07; the user found the photoreal pass "very bad")
- Ref2VA follows the STYLE of its reference pictures, so the pictures must be drawn anime; the prompt alone won't
  turn photo refs into anime. Community anime LoRAs (akhaliq 2danime r16, Inner-Reflections looping sketch) are
  FL2VA-trained; the Sharpness LoRA (Alissonerdx lms r64, ref2va) adds photoreal detail: none fit this route.
- Masters: `make_refs.py --style anime --master-from person=photo.png` (Qwen-Image-2.1 edit). A woman from casual
  selfies converted cleanly with the first wording. A clean photoreal studio portrait of an old man stayed a photo;
  "in exactly the art style of picture 2" (her drawn master as 2nd image, `--style-ref`) gave semi-realistic
  illustration and one seed copied HER. What worked: `--edit2`, an anime-only wording (simplified features with
  clean dark outlines, anime eyes with highlights, nose as two short lines, flat two-tone cel shading).
- The OsaurusAI Qwen-Image-2.1 mflux bundle is edit-only: text-to-image (`mflux-generate-qwen-2.1`) fails with
  "vae checkpoint mismatch ... time_conv". Draw masters by editing a photo.
- Prompts: `make_prompts.py --style anime` swaps the film-stock line for an anime-film look line, "live-action
  film" for "Japanese anime film", the skin-pores sentence for a "keep the character design" sentence; identity
  overrides live in identity.json `styles.anime` (people / looks). Outputs: prompts_anime/, refsets_anime/
  (1024x576), pictures in refs_anime/. Run with `comfy_staged.py --style anime`; exports are labelled ANIME_.
- buffalo_l still detects drawn faces: anime pictures vs their anime master score 0.72-0.94; anime vs the source
  photos only 0.07-0.19 (cross-domain), so judge likeness by eye.
- Drive for desktop: a never-opened folder can fail with "Resource deadlock avoided" for minutes; the Drive API
  download (`download_file_content`) saves a large result to a file (base64 JSON) - decode it; files above ~5 MB
  break the connector.

## Settings (evidence in the research notes)
- Finals: 20 steps (25 if the face drifts), no speed LoRA, `res_multistep`/`simple`, shift 12/3.
- Drafts: TaoMate 3-step (euler, simple, cfg 1, strength 1.0) is FL2VA/T2AV-trained: framing/motion only,
  never judge identity from it; a Ref2VA 8-step LoRA (lightx2v ref2v 8-step, alibaba-pai Ref2VA-Acc-8Step) for
  identity drafts.
- Fun ControlNet depth 0.8, end 0.6 (motion/layout locked early, texture free later); depth+pose summed <= 1.
- Frame counts: generate the shot's own 17k+5 length centred inside the 12-frame handles, trim by index.
- Faces below ~1 MP distort; 864x480 = 0.41 MP. Spend effort (768p, refine, face swap) on close/medium shots.
- Identity: one photoreal master face -> each look in ONE edit (never chained) -> score every picture
  (insightface buffalo_l from HF `immich-app/buffalo_l`, or AuraFace/SFace). Pictures per look: front close-up,
  3/4 close-up, (open mouth for singing looks), knees-up wardrobe, plain grey background. Blender CG renders are
  never identity references. QA gate: median cosine >= 0.50, p10 >= 0.35, margin vs other character >= 0.10.
- Post-pass fallback: FaceFusion 3.9 headless on CoreML (hyperswap_1b_256, pixel boost 512).

## Gotchas that cost hours
- Blender hung at `_dyld_start` and macOS then deleted it ("damaged"): `.pyc` files written into
  Blender.app broke its signature. Fix: `brew reinstall --cask blender`; scripts set `sys.dont_write_bytecode`.
- Depth pass with camera DOF on blurs the black background into edges -> fake 3 mm depths -> black control.
  DOF off + background = far.
- `pkill -f <script>` also kills any background shell whose command line contains that string (it killed the
  job's waiting client; the ComfyUI job survives - resume with `comfy_job.py --wait <id>`).
- MPS memory cap: AppleSilicon-FP8 caps the allocator at high=1.0 (24.96 GiB on this Mac); 20-step OOMs were
  0.6-1.1 GiB short of that cap. To raise it set BOTH `PYTORCH_MPS_HIGH_WATERMARK_RATIO=1.2` and
  `PYTORCH_MPS_LOW_WATERMARK_RATIO=1.0` (low must be <= high; PyTorch's default low is 1.4 -> "invalid low
  watermark ratio") plus `APPLESILICON_FP8_MPS_WATERMARK=off`; `comfy_staged.py` has a swap watchdog (30 GB).
  Never 0.0.
- `pkill -f <name>` also kills watcher shells whose command line contains <name> (it killed the cleanup
  watcher); put follow-up steps inside the batch script instead of separate watchers.
- Memory on 32 GB: TE (15.4 GB) + VAE (5 GB) resident together pushed swap from 4 to 14 GB during encoding.
  Watch `memlog.sh`; if the TE stays resident into sampling, split encode / sample / decode into separate
  prompts with `/free` in between.
