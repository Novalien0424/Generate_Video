# Which H3 preset for the film? (draft for Fable review, 2026-10-06 05:15)

Context:
- Track A runs locally on the M6 Mac mini (32 GB, 26.8 GB GPU ceiling, macOS 27) through ComfyUI on MPS.
- Model: H3 Ref2VA GGUF Q4_K_M, Fun ControlNet-Union 2.0 bf16 driven by Blender depth (heads blurred), Qwen3-VL GGUF Q4_K_M text encoder.
- Canvas: 864x480 on H3's 17k+5 frame grid.
- Identity from one photoreal master face per person: Hsiao-yun = candidate #6, chosen by the user; Hai = s27, picked by Claude. Each look comes from one edit of the master.
- Staged execution: encode, control, sample (optionally split), decode, with /free between stages.

All numbers below are measured on this Mac (runs/*.json, runs/*_usage.csv). Contact sheets are in reports/*/.

## 1. Measurements (test segment N04-N08, rain at night, both characters)

| shot | tag | preset | steps | frames | total min | sampling min | s per output frame | peak mem GB | peak swap GB | status |
|---|---|---|---|---|---|---|---|---|---|---|
| N04 | taomate_cn1 | TaoMate | 3 | 73 | 23.8 | 16.5 | 19.6 | 26 | 14.2 | ok |
| N05 | taomate_cn1 | TaoMate | 3 | 107 | 33.5 | 24.2 | 18.8 | 26 | 14.0 | ok (identity swap: she became a 2nd Hai) |
| N05 | taomate_stage | TaoMate + staging + back ref | 3 | 107 | 32.5 | 23.0 | 18.2 | 26 | 14.1 | ok, swap fixed |
| N06 | taomate_cn1 | TaoMate | 3 | 73 | 18.2 | 11.3 | 14.9 | 25 | 14.2 | ok, her id 0.63/0.57 |
| N07 | taomate_cn1 | TaoMate | 3 | 56 | 14.0 | 8.3 | 15.0 | 25 | 15.4 | ok |
| N08 | taomate_cn1 | TaoMate | 3 | 56 | 15.2 | 9.5 | 16.3 | 25 | 14.4 | ok, id 0.54/0.46, framing drifts |
| N08 | acc8_end1 | Ref2VA Acc 8-step LoRA, CN 1.0 to end | 8 | 56 | 29.4 | 23.8 | 31.6 | 25 | 12.4 | ok, id 0.66/0.49, framing closest to depth |
| N08 | base20e_split | 20 st euler, CN end 0.6 | 20 | 56 | 49.7 | 44.0 | 53.2 | 26 | 16.4 | ok, id 0.67/0.56, much tighter than the Blender framing |
| N08 | base20e_end1 | 20 st euler, CN end 1.0 | 20 | 56 | 54.2 | 48.5 | 58.0 | 25 | 15.1 | ok, id 0.59/0.42, still too tight |
| N05 | base20 / base20e (x4 variants) | 20 st | 20 | 107 | - | - | - | 26 | 24.6-27.7 | **4x MPS OOM** (24.7/24.96 GiB) incl. chunked FF and split 10+10 |

- Resources in every run: the GPU is the bottleneck (89-97% busy while sampling). CPU 5-15% of one core.
  Process footprint 24-26 GB in the encode and sample stages; swap 12-16 GB; system free memory 14-21% while
  sampling.
- The depth control is honoured: a wrong depth video changed the framing (N08 t2).

## 2. Film-pass estimates (5,699 grid frames, 62 shots; 10-hour nights)
- TaoMate 3 steps: ~17.5 s per frame, about 28 h, so **~2.8 nights**.
- Acc 8-step: 31.6 s per frame on a 56-frame shot. Longer shots cost more per frame (attention), so assume
  ~35 s per frame, about 55 h, so **~5.5 nights**. Acc8 on N04-N07 is running now and will replace this estimate.
- 20 steps: ~55-60 s per frame on short shots, about 95 h (**~10 nights**). It does not fit 107+ frame shots
  in 32 GB. 34 of the 62 shots are longer than 73 frames.

## 3. Draft recommendation
1. **Film preset: Ref2VA Acc 8-step** (alibaba-pai PDD, Kijai pruned conversion), CN 1.0 to the end, split
   sampling 4+4.
   - It is the only higher-quality preset whose framing follows the Blender depth.
   - Identity is close to 20 steps (0.66 vs 0.67).
   - It costs about half the 20-step time and fits memory so far (to be confirmed on N05, 107 frames).
2. **TaoMate 3-step for whole-film draft passes** (blocking, timing, two-character staging checks), about
   2.8 nights. Never for finals; it is FL2VA/T2AV-trained and drifts framing.
3. **No 20-step finals on this Mac.** Its framing tightens past the layout and it OOMs on long shots.
   Possible exception: short (<=73-frame) hero close-ups where a tighter frame is acceptable.
4. **Before scaling to the film:**
   - staging.json entries for the other two-character shots (S10, S14, N04, N09, N10);
   - a back-view picture wherever a face is hidden;
   - pictures for all looks (hy17, hy20, hy23, hy26, parents);
   - the 6 shots longer than 124 frames (S50 = 209) need a memory test at 8 steps.

## 4. Open risks
- **Memory edge on long shots.** Unknown whether Acc8 fits 175-209 frames; result pending for 107.
- **17-frame boundary jumps.** Ratios of 1.5-1.7 on N04 and N05 against a 1.3 gate (possibly the macOS 27 issue,
  or simply motion). Not yet checked by eye.
- **Flat planes ignored.** Pillars and walls in the depth pass vanish; H3 invents street there. Possibly
  acceptable (the look improves), but layout fidelity suffers.
- **Wide shots can't be identity-scored** (faces under 48 px). Identity there rests on hair, wardrobe and the
  scarf.
- **Resolution.** 864x480 is below H3's ~1 MP sweet spot. No upscale plan is chosen yet (Lanczos baseline;
  per-frame upscalers shimmer).
- **Depth-encode stage.** It takes 3.5-6 min per shot (VAE encode on MPS), about 15% of the time. It could be
  cached once per shot across presets.
