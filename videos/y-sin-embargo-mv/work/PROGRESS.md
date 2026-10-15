# PROGRESS: shot checklist (revision 2, 2026-10-04)

States: todo → built (script + stills) → checked (preview reviewed) → final (renders/shots/<ID> complete).
Update this file after every shot. Next step is at the bottom.

| ID | time | location | owner | state | note |
|---|---|---|---|---|---|
| S01 | 0.00-5.57 | street | street builder | final | rev 1 render still valid |
| S02 | 5.57-11.05 | apartment | apartment builder | final | rev 1 render still valid |
| S03 | 11.05-13.49 | apartment | apartment builder | final | rev 1 render still valid |
| S04 | 13.49-15.93 | apartment | apartment builder | final | rev 1 render still valid |
| S05 | 15.93-18.83 | cram | street builder | final | rev 1 render still valid |
| S06 | 18.83-22.50 | street | street builder | final | rev 1 render still valid |
| S07 | 22.50-27.75 | apartment | apartment builder | final | rev 1 render still valid |
| S08 | 27.75-30.26 | apartment | apartment builder | final | rev 1 render still valid |
| S09 | 30.26-35.27 | apartment | apartment builder | final | rev 1 render still valid |
| S10 | 35.27-42.63 | underpass | underpass builder | final | rev 1 render still valid |
| S11 | 42.63-45.12 | underpass | underpass builder | final | rev 1 render still valid |
| S12 | 45.12-48.04 | underpass | underpass builder | final | rev 1 render still valid |
| S13 | 48.04-50.50 | underpass | underpass builder | final | rev 1 render still valid |
| S14 | 50.50-54.34 | underpass | underpass builder | final | rev 1 render still valid |
| S15 | 54.34-58.40 | apartment | apartment builder | final | rev 1 render still valid |
| S16 | 58.40-62.95 | apartment | apartment builder | final | rev 1 render still valid |
| S17 | 62.95-67.43 | apartment | apartment builder | final | rev 1 render still valid |
| S18 | 67.43-71.42 | apartment | apartment builder | final | rev 1 render still valid |
| S19 | 71.42-74.37 | street | street builder | final | rev2 final rendered |
| S20 | 74.37-78.32 | livehouse | livehouse builder | final | rev1 render valid (she is not in frame) |
| S21 | 78.32-82.22 | livehouse | livehouse builder | final | rev2 final rendered |
| S22 | 82.22-87.00 | livehouse | livehouse builder | final | rev2 final rendered |
| S23 | 87.00-90.09 | livehouse | livehouse builder | final | rev2 final rendered |
| S24 | 90.09-94.78 | livehouse | livehouse builder | final | rev1 render valid (she is not in frame) |
| S25 | 94.78-99.43 | livehouse | livehouse builder | final | rev2 final rendered |
| S26 | 99.43-104.05 | livehouse | livehouse builder | final | rev2 final rendered |
| S27 | 104.05-109.04 | livehouse | livehouse builder | final | rev2 final rendered |
| S28 | 109.04-114.08 | livehouse | livehouse builder | final | rev2 final rendered |
| S29 | 114.08-118.00 | livehouse | livehouse builder | final | rev2 final rendered |
| N01 | 118.00-119.75 | livehouse | livehouse builder | final | rev2 final rendered |
| N02 | 119.75-122.83 | livehouse | livehouse builder | final | rev2 final rendered |
| N03 | 122.83-129.64 | street | street builder | final | rev2 final rendered |
| N04 | 129.64-132.00 | street | street builder | final | rev2 final rendered |
| N05 | 132.00-135.81 | street | underpass builder | final | rev2 final rendered |
| N06 | 135.81-138.18 | street | underpass builder | final | rev2 final rendered |
| N07 | 138.18-140.11 | street | underpass builder | final | rev2 final rendered |
| N08 | 140.11-142.06 | street | underpass builder | final | rev2 final rendered |
| N09 | 142.06-143.55 | street | street builder | final | rev2 final rendered |
| N10 | 143.55-146.08 | street | underpass builder | final | rev2 final rendered |
| N11 | 146.08-148.10 | street | street builder | final | rev2 final rendered |
| N12 | 148.10-150.12 | street | street builder | final | rev2 final rendered |
| N13 | 150.12-152.14 | street | street builder | final | rev2 final rendered |
| N14 | 152.14-156.00 | grand | lead | final | rev2 final rendered (matches N13 rhyme A) |
| N15 | 156.00-157.59 | grand | lead | final | rev2 final rendered |
| N16 | 157.59-159.96 | grand | lead | final | rev2 final rendered |
| N17 | 159.96-161.50 | grand | lead | final | rev2 final rendered |
| N18 | 161.50-163.51 | grand | lead | final | rev2 final rendered |
| N19 | 163.51-166.56 | grand | lead | final | rev2 final rendered |
| N20 | 166.56-168.09 | grand | lead | final | rev2 final rendered |
| N21 | 168.09-169.62 | grand | lead | final | rev2 final rendered |
| N22 | 169.62-171.13 | grand | lead | final | rev2 final rendered |
| N23 | 171.13-172.59 | grand | lead | final | rev2 final rendered |
| N24 | 172.59-174.13 | grand | lead | final | rev2 final rendered |
| N25 | 174.13-178.00 | grand | lead | final | rev2 final rendered |
| S43 | 178.00-182.18 | apartment | apartment builder | final | rev 1 render still valid |
| S44 | 182.18-187.01 | apartment | apartment builder | final | rev 1 render still valid |
| S45 | 187.01-191.33 | grand | lead | final | rev 1 render still valid |
| S46 | 191.33-195.00 | apartment | apartment builder | final | rev 1 render still valid |
| S47 | 195.00-198.83 | apartment | apartment builder | final | rev 1 render still valid |
| S48 | 198.83-202.60 | street | street builder | final | rev2 final rendered |
| S49 | 202.60-206.10 | grand | lead | final | rev 1 render still valid |
| S50 | 206.10-214.76 | street | street builder | final | rev 1 render still valid |

## Shared-lib changes this revision
- assemble.py: flash / zoom / whip_blur transitions from `transition_in`.
- grand.py: dome is now the upper half only (it blocked balcony views).
- chars.py: hy17club, hy20, hy23; dresses matte crepe; ballet flats; knit material; `inflate` option.

## Status (2026-10-04 21:00)
All 62 shots final. renders/final.mp4 verified (all PASS, no warnings). Delivered to Drive
(MV_Y_sin_embargo_blender_1080p.mp4, id 1DPTEKoXXMmHI9EKYL1PaMGtrovjN32Nv) with the rev-2 AI package; rev-1 shot
folders moved to _retired_rev1. Drive upload confirmed 22:15 through the Drive API: all 124 shot clips plus the
master, song, SHOTS.csv, STORY.md, README and tool match the local sizes exactly.
Next: client feedback, or the photoreal restyle below.

## Photoreal restyle on fal (2026-10-04, render-to-real skill)
- [x] Research: models/prices/API (restyle/research/MODELS_2026-10-04.md), prompting/segmentation/lip sync/QA
      (PROMPTING_SEGMENTATION_2026-10-04.md). Schemas in restyle/schemas + research/schemas.
- [x] Harness: ~/.claude/skills/render-to-real (segment, guides, lookdev, prompts, quote, fal_jobs, conform, qa,
      qa_face, repair, status); offline tests pass; bible.json + beats.json written for all 62 shots.
- [x] Fixed stale N10 text (SHOTLIST notes, ai_shots/N10/prompt.txt, SHOTS.csv; synced to Drive); export_clips keeps
      the slip's words out of "Avoid: text".
- [x] Self-audit (skill AUDIT_2026-10-04.md): 21 offline tests incl. an end-to-end mock run; 185 dry-run requests
      validated against real schemas; independent code review (12 defects + 5 follow-ups fixed); pressure tests.
- [x] fal key saved by the user in ~/Projects/Generate_Video/.env (repo root, chmod 600, git-ignored); validated
      2026-10-05 (authenticated, free). Live prices calibrated and accepted for h3-max-3d2v, seedance-2.5-edit,
      ltx-render-to-real, nano-banana-pro-edit, sync-lipsync-v3 (all match the profiles).
- [~] SUPERSEDED 2026-10-05 (no budget for fal; local route). Was: approval + cap. User's fal credit: $16.40 (their figure; API key can't read balance).
      Full pilot $14.15 (too tight). Recommended LEAN pilot $8.09: hy26 refs $1.20; N16 anchors (look plate +
      LTX first frame) $1.20; H3 480P N14-N16 $1.76; Seedance 480p draft N14-N16 $2.19 + S02 $1.58; LTX 720p N16
      $0.16. Leaves $8.31 (one retake or H3 1080P winner check $4.08). Whole film needs a top-up later
      (H3 ~$45 at 480P, ~$101 at 1080P). Nothing spent so far.
- [~] SUPERSEDED (fal pilot): lookdev refs for pilot looks -> anchors -> H3 480P / Seedance 480p draft / LTX 720p on
      2-3 segments -> QA -> read the first invoice, fix the H3 price variant, recalibrate QA thresholds.
- [~] SUPERSEDED (fal film): Route per scene, quote the film, approve, run, promote, rebuild with assemble.py --src restyled, verify.

## Local restyle route (2026-10-05; fal film is over budget)
- [x] Research (4 agents) + Fable review: restyle/research/local/ (LOCAL_ROUTE_REPORT_2026-10-05.md v2 is the
      summary; REVIEW_FABLE_2026-10-05.md; WATCHLIST_2026-10-05.md has YouTube output examples). Nothing downloaded.
- Verdict: LTX-2.3 IC-LoRA (Union-Control / 3DREAL) on ltx-2-mlx is the floor buildable on this M6 32 GB; H3-Base
  Ref2VA + Fun ControlNet 2.0 (ComfyUI MPS) is the quality ceiling, unproven on Mac. Route per shot by face size
  (LTX VAE is 32x: medium-shot faces at risk). ~2-4 nights per full pass, free. No LoRA training on 32 GB.
- [x] User watched them and chose MiniMax H3 (2026-10-05). Was: watch the candidate videos, then approve the benchmark (Step 0 VAE round trips ~7 GB, then
      one night on N16, N05, S50, N23 (+S27, N12)).
- 2026-10-05: user watched the videos and chose **MiniMax H3** (clear winner). Next: pick the H3 runtime for
  32 GB (quality + memory first, time irrelevant): research in restyle/research/local/h3/, then Fable review.
- 2026-10-05: H3 runtime report v2 (after Fable review): restyle/research/local/h3/H3_RUNTIME_REPORT_2026-10-05.md.
  Track A = ComfyUI on MPS, Ref2VA GGUF Q4/Q5 + Fun ControlNet 2.0 (Blender depth/pose) + refs, 864x480, 20 steps,
  ~3.5-6 nights/pass (likely film route, unproven on Mac). Track B = vpipe BF16 streamed, i8_gemm off, clay clip as
  <Video 1> (Mickmumpitz mode), 864x480 ~11-16 nights; 768p only for 14 close-ups. h3.c = cross-check only.
  [x] Approved and done 2026-10-05: Night 0 + Track A install (~60 GB downloads); external drive? vpipe CN request?
- 2026-10-05: Draw Things + speed-LoRA survey (h3/DRAW_THINGS.md): DT can't follow a render (no H3 ref video, ControlNet
  fatalError, CLI broken on M5/macOS 27), so ranking unchanged. Roles: keyframe/look-plate/sheet tool, and a Night-0
  N16 8-bit H3 speed/identity reference. Speed LoRAs cut steps not memory; 8-step for drafts only, finals 20+ steps.
- 2026-10-05 Night-0 prep (Track A, ComfyUI on MPS, restyle/h3/):
  - [x] Blender fixed (macOS deleted it as "damaged" after .pyc files broke its signature; brew reinstall).
  - [x] Depth control N04-N08 (blender/tools/render_passes.py -> restyle/h3/tools/depth_to_control.py; heads
        blurred; DOF off; frames on H3 17k+5 grid inside handles).
  - [x] Prompts for all 62 shots (restyle/h3/make_prompts.py + identity.json; PROMPTS.md). Time of day added.
  - [x] Staged ComfyUI pipeline (restyle/h3/comfy_staged.py + ~/ComfyUI-H3/custom_nodes/h3_stage_io.py):
        N08 smoke OK (56/56 frames, ~15 min at TaoMate 3 steps); depth control honoured (wrong depth changes
        the output); CN 1.0/end 1.0 + night wording needed.
  - [x] Master face: user chose candidate #6 (master/hsiaoyun_MASTER.png = hy_master_seed_66). Uncle Hai now
        early sixties (62), not 73 (user); bible + identity updated; Claude picks Hai's master.
  - [x] Reference pictures (make_refs.py, Qwen-Image-2.1 8-bit, one edit per picture, scored by tools/faceid.py)
  - [x] Night 0: N04-N08 TaoMate + N05 20-step reference, QA contact sheets + identity scores
- 2026-10-05/06 Night 0 (restyle/h3/reports/, Desktop links): N04-N08 TaoMate done (exact frames; ~17 s/frame;
  close-up identity 0.63/0.54 pass). N05 two-character swap fixed by staging.json + back-view ref (night 0b).
  20-step OOM at end of sampling -> split sampling (night 0c running). TaoMate drifts framing in close-ups.
- 2026-10-06 Audit upload: every H3 run exported by restyle/h3/export_audit.py to Drive
  Y_sin_embargo_MV_動畫音樂影片/H3_local_restyle_tests (folder id 1uXevPNUfDuLyNC27BDo5HPw4rRhw_O6F):
  clips/ (named by shot, run tag, preset, steps, CN, seed, size, frames), audit/ (Blender|depth|H3), segments/,
  refs/, AUDIT_INDEX.csv, README.md. Sizes verified via the Drive API. Re-run the script after new renders.
- 2026-10-06 Night 1 (Uncle Hai's smeared faces, Acc 8-step, higher resolution; reports/acc8_1024, acc8_1344):
  N07 1344x768 clean (id 0.42/0.39, 101 min, peak 31 GB); N05 1024 clean (id 0.49/0.41, 126 min);
  N07 1024 still soft (0.21); N04 1024 (wide, 44 px face) still deformed. Rule: face >= ~60 px in output.
  [x] N04 at 1344x768 (runs_night1b.sh): 73/73 frames, 192 min, peak 32 GB / swap 16.5 GB (fits). Hai face
      60 px, match 0.19-0.41 (vs 0.11-0.23 at 1024): a real face now, still soft. Layout drifted: she enters
      from his other side vs the Blender depth (control weaker at 1344 on this wide).
      Review: 00_REVIEW_THIS/5 (face grid, tools/face_compare.py) + 6 (before/after with song, tools/ab_video.py).
  [x] User (2026-10-06): NO per-shot routing; the film uses ONE fixed resolution (which one: decide from N04 1344 result, Fable review)
- 2026-10-07 STYLE CHANGE (user: "the realistic shot is very bad"): Japanese anime, very high detail, fixed 1024x576.
  MC drawn from the user's photos (Drive AI_Stuff/AI_Video/Source/Mars/Mars_COMBO.png -> restyle/h3/source_mars/).
  Code: make_prompts.py --style anime (prompts_anime/, refsets_anime/), make_refs.py --style anime (--master-from,
  --style-ref; master_anime/, refs_anime/), comfy_staged.py --style anime, export labels ANIME_.
  [x] Her anime master: master_anime/hsiaoyun_ANIME_MASTER.png = seed 3 from mars_3 (candidates_sheet_round1.jpg)
  [x] Hai anime master = hai_anime_seed_22 (anime-only edit of hai_MASTER; plain edit stayed a photo, style-
      picture edit was semi-realistic; candidates_sheet_hai.jpg)
  [x] Anime pictures hy17club (front 0.94, 3/4 0.72, body 0.89, back)  [x] hai (front 0.97, 3/4 0.75, body 0.88)
  [x] N04-N08 anime at 1024x576, Acc8 (done 19:31): N08 48, N06 66, N07 46, N04 80 min here; N05 137 min on m6b
      (fleet hand-off). Identity vs anime pictures: her 0.66/0.77, Hai 0.62. Upscaled on the M4 to 1920x1080
      (realesr-animevideov3, 365 frames in ~3 min). Review: 00_REVIEW_THIS/7 (1080p scene + song), 8 (characters).
      Known: N08 framing loosens, N05 Hai's head cut at the start, rain mostly invisible, 17f jumps 1.5 on N04/N05.
  [ ] WAITING FOR USER: verdict on the anime look before more shots
- 2026-10-07 Mac fleet (mac-fleet skill, FLEET_* in ~/Projects/Generate_Video/.env): m6b = macmini-m6-33 (M6 32 GB)
  provisioned as a second H3 renderer (ComfyUI-H3 copied, weights fetched from HF at ~17-21 MB/s). m4 =
  louiss-mac-mini (16 GB): blocked by the tailnet SSH policy until the user tags it tag:macmini; planned role:
  anime upscale to 1080p (realesr-animevideov3 x2), Blender depth/rain passes, encodes, QA.
- 2026-10-07 CLOCK OUT. Open: [ ] user's verdict on the anime look (00_REVIEW_THIS/7 + 8); [ ] merge PR #1
  (Novalien0424/Generate_Video, branch skills-harness-2026-10-07; this Mac stays on it until merged). Before
  a film pass: staging for the other two-character shots, anime pictures for hy17/hy20/hy23/hy26 + parents,
  Fable review. All Macs clean (this Mac: ComfyUI server stopped; m6b: renderer only; m4: upscaler only).
  Batch scripts now live in restyle/h3/batches/ (README lists what each one ran).
- 2026-10-08 cleanup (user: "only the final video is needed"): removed renders/shots PNGs (16.9 GB), raw/preview
  renders, stills, review sheets, fal guide media, local ai_shots/_retired_rev1/MV copies (on Drive, sizes
  checked), stems, *.blend1, retired S30-S42 .blend, blender/tests media: 23.1 GB. Kept: renders/final.mp4,
  records, prompts, scripts, .blend of current shots, restyle/h3. Audits use restyle/h3/tools/blender_ref.py.
