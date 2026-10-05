# Keeping Hsiao-yun and Uncle Hai the same people across 62 shots (H3 Ref2VA, M6 32 GB)

Research date: 2026-10-05. Nothing was downloaded, installed, signed into or paid for. Sources were read through `gh`,
the HF API, raw files, WebFetch and YouTube auto-captions. Reddit was behind a login wall from every route, and X was
not used, so community evidence comes from GitHub, HF discussions and model cards, Civitai pages, blogs and YouTube.

Tags: **[verified: URL]** = read at the source. **[reported: URL]** = someone's claim, not reproduced.
**[inference]** = my reasoning. All H3 numbers below come from CUDA runs unless they say otherwise. **No H3 identity
measurement exists from any Mac.**

Context: Track A in `H3_RUNTIME_REPORT_2026-10-05.md` (ComfyUI on MPS, Ref2VA GGUF Q4/Q5, Fun ControlNet-Union 2.0
driven by Blender depth and pose, 864x480). Character looks are in `restyle/bible.json`. Hsiao-yun is in 48 shots:
hy17 ×15, hy17club ×18, the N12/N13 transitions ×2, and hy26 ×13. Seventeen of those are close, medium-close or
extreme close. Uncle Hai is in 9 shots.

---

## 0. Answers first

1. **Can a picture drive her face? Yes, at three stages, all using the same approved pictures.**
   - **(a) During generation.** Give H3 Ref2VA a photoreal face close-up as a `<Picture N>` and name it in the
     prompt. In the best published measurement this was the single biggest identity lever: +0.12 ArcFace, from 0.60
     to 0.72 mean against the reference.
     [reported: https://github.com/mark9009/ComfyUI-H3-LongTake, README "Face fidelity", 2026-09]
   - **(b) Before generation.** Every age and wardrobe picture is derived from one master face, each with a single
     edit.
   - **(c) After generation.** A face-swap pass from the same pictures lifts identity further: 0.88 mean / 0.85
     worst second, at the cost of a "restored" skin. [reported: same README]
   - The Blender faces should no longer supply identity, only geometry, and even that should be softened around the
     head (§1.7).
2. **The recipe, condensed (detail in §6):**
   - One photoreal master face at about 21. Then one edit per look (17, 17-club, 20, 23, 26), each scored against
     the master.
   - Per look: separate pictures for front face, 3/4 face, wardrobe body crop, and an open-mouth expression for
     singing looks. Plain grey background. Faces 768-1024 px.
   - In every prompt, a `subject_definitions` line that ties those pictures to one subject, with the hair, wardrobe
     and mole restated.
   - Finals at 20 steps (25 if the face drifts), with no speed LoRA.
   - Depth ControlNet about 0.8, ending at 0.6. Head region of the depth pass blurred. No dense face landmarks in the
     pose pass.
   - Per-shot ArcFace QA gate. Retake on fail. FaceFusion swap pass on the shots the gate flags.
3. **Post-pass that runs on the Mac: FaceFusion 3.9.1, headless, CoreML.**
   - Settings: `hyperswap_1b_256`, pixel boost 512, reference-face selection, xseg occlusion mask, tracker on,
     expression restorer on the lower face, enhancer blend 30 or less (off on wet faces). Flags in §3.
   - Second fallback, H3-native: ComfyUI-H3-FaceRefine. It may not work on MPS, because multi-frame latent injects
     are reported silently ignored there (ComfyUI #16673).
4. **An identity LoRA is not possible on this Mac.**
   - Reported H3 training needs 32 GB+ of VRAM **and** 64 GB+ of system RAM; 50 GB hosts were killed for running
     out of memory.
   - It is a rented-GPU option only (§4).
5. **Biggest risks the plan doesn't yet cover:**
   - **H3 distorts faces below about 1 MP, and our canvas is 0.41 MP** (§1.4).
   - **TaoMate 3-step is a FL2VA/T2AV LoRA.** A Ref2VA version is "TBD", so TaoMate drafts say nothing about
     identity (§1.6).
   - **The Blender depth pass carries the inconsistent CG face's geometry** (§1.7).
   - **The multi-frame MPS inject bug** (#16673) may block both FaceRefine and any H3 refine pass.
6. **Night-0 identity tests** (in order, §7):
   - Calibrate the scorer.
   - Bake off the master face and one age edit.
   - Run the MPS multi-frame inject check.
   - Run N16 four ways: refs only / + first-frame plate / + blurred-head depth / with the audio lock.
   - Compare 8-step Ref2VA Acc against 20 steps.
   - Run FaceFusion on the best N16, on rain close-up N08 and on two-person N05.

---

## 1. H3 identity from reference images: what the evidence says

### 1.1 How references reach the model (read in code)
- **Limits and sizing.** `MiniMaxH3ReferenceToVideo` takes up to **9 pictures**, 3 videos and 3 audio clips.
  - `ref_image_size=match` scales each picture **down only** to the generation's pixel area.
  - `max` keeps up to a 2048 px short edge and never upscales.
  - The tooltip: "'max' uses the reference pipeline's 2048px short edge for best identity fidelity. Reference
    tokens ride through every sampling step, so 'max' can be several times slower."
  - [verified: https://github.com/Comfy-Org/ComfyUI/blob/master/comfy_extras/nodes_minimax_h3.py, master 5c460d8,
    2026-10-05]
- **What that means at 864x480 (414,720 px)** [inference from the code; one token = 32x32 px]:
  - One latent frame is 405 tokens, so a 124-frame shot is about 15k video tokens.
  - **Face crops:** a 1024² crop at `match` becomes 640² (about 400 tokens), and its face is still about 550 px
    tall. That is several times larger than any face in a 480p frame, so `max` buys little here. LongTake found
    "512×512 is enough" for the face picture [reported: LongTake README].
  - **Body pictures:** a 1080x1350 full-body picture at `match` drops to about 576x720, leaving a face of about
    70 px. For full-body and wardrobe pictures, `max` or a tighter crop (knees up) matters.
  - **Cost control:** `max` never upscales, so the file size sets the cost. Pre-sized pictures (face 768-1024²,
    body crop 640x1024) make `max` cost about the same as `match`.
  - **Short shots:** in 39-73 frame shots the reference tokens dominate. There, nine 1024² pictures at `max` cost
    about 2.7x the attention of `match`.
- **Order and labels.** Pictures enter in wiring order and are addressed as `<Picture 1..N>`. Ordinals are per type.
  [verified: same file, class docstring]
- **ControlNet leaves reference rows alone.** ComfyUI PR #16020 (merged 2026-09-01) gives reference and keyframe
  rows "a zero control row (the checkpoint's trained 'nothing to condition on' fallback) … Verified working with
  ref2va + reference image + control video". So depth control can't overwrite a reference picture. It can still
  push the generated face toward the depth pass's geometry (§1.7).
  [verified: https://github.com/Comfy-Org/ComfyUI/pull/16020]
- **`end_percent` mapping.** `MiniMaxH3FunControlNetApply` maps `start_percent`/`end_percent` through the model's
  own sigma schedule. With the `simple` scheduler, `end_percent` ≈ the fraction of steps under control, so 0.6 = the
  first 12 of 20 steps. [verified: code; mapping is inference]
- **No face filter in the open release.**
  - The README's "Safety Guardrails" (automated moderation of submitted images and videos) describe the hosted
    H3-Context-IR service.
  - The repo tree and ComfyUI's H3 nodes contain no moderation or face-check module.
  - So local H3-Base accepts real photos.
  - [verified: https://github.com/MiniMax-AI/MiniMax-H3 README and tree; ComfyUI node source; inference that
    nothing else filters locally]

### 1.2 Measured community results (all CUDA)

| Source (date) | Setup | Identity result |
|---|---|---|
| mark9009/ComfyUI-H3-LongTake (26★, 2026-09) | Character swap from a 13.7 s video, 0.5 MP, Turbo LoRAs; ArcFace vs a face close-up, 1 sample/s | `<Picture 1>` full body only: **0.60 mean / 0.51 worst**. + face close-up as `<Picture 2>`, named in the prompt: **0.72 / 0.52**. Close-up repeated as `<Picture 3>`: 0.73 / 0.53 ("does not pay"). 8-step Turbo v1.0 instead of 4-step v0.1: **0.74 / 0.63** (flicker −18%). Refine pass at 1.0 MP, denoise 0.25, with face refs: 0.79 / 0.68; with 8-step: **0.81 / 0.70**. fal Realism-People LoRA in the refine: −0.02. Then ReActor inswapper_128 + GPEN-BFR-512: **0.88 / 0.85**, "restored" skin. FaceRefine: +0.05 only, needs a guard against painting the wall where the face turns away. [reported: https://github.com/mark9009/ComfyUI-H3-LongTake] |
| same, 30 s / 6-clip I2V chain | References in every clip | none 0.27 → whole image 0.40 → image + face **0.55** → face only **0.60** (face-only pulls framing toward a close-up). Sheet alone 0.47 (a visibly different person on the wide reopen). Photo + face + sheet **0.627**, raising the minimum from 0.16 to 0.26. [reported: same] |
| MiniMaxAI/MiniMax-H3 discussion #91 (2026-08-19) | 1344x768, 124 f, one face picture, buffalo_l | I2V/FL2VA (picture as first frame): **0.886 mean**. Ref2VA **with an audio reference**: **0.07-0.09**, a different person. `max`, more steps and dropping the LoRA did not fix it. One later reply says Ref2VA "preserves identity with or without audio". [reported: https://huggingface.co/MiniMaxAI/MiniMax-H3/discussions/91] |
| ai-muninn (2026-09-06) | 2 characters, plain-background full-body sheets, `match`, 1344x768, 243 f, 14 steps, RTX 5090 | "No contamination" across samples. A bare `<Subject 1>` label "invents a person", so restate the full appearance in every shot. [reported: https://ai-muninn.com/en/blog/minimax-h3-ref2va-two-characters] |
| MacroSony chained character swap (30★, 2026-08-15) | 576x1024, 20 steps, 4 identity pictures (front, side, back, face close-up) | With only a sheet or full body, "a close-up of the face almost always fails … it is a missing reference problem". Seed lottery: some seeds return the source unchanged. [reported: https://github.com/MacroSony/minimax-h3-chained-character-swap/blob/main/references/GOTCHAS.md] |
| akatz Character-Swap LoRA discussion | Generic swap LoRA | "1 in 4 generations" lands the reference [reported: https://huggingface.co/akatz-ai/MiniMax-H3-Character-Swap-LoRA/discussions/2] |
| Papers, for scale (2025-26) | Reference-to-video SOTA, insightface | Lynx 0.699, Phantom 0.659, VACE 0.548; Stand-In 0.43-0.72 (CurricularFace) [verified: https://arxiv.org/html/2509.15496, https://arxiv.org/html/2508.07901] |

**Reading [inference]:**
- With a face close-up, single-character H3 Ref2VA lands at about 0.6-0.75 against the reference, which matches
  published research systems.
- Pixel-level anchoring adds another 0.1-0.15: first-frame anchors, a refine pass, or a face swap.

### 1.3 Which pictures, how many
- **A face close-up is mandatory for every look that has close or medium-close shots.** Strong evidence: MacroSony
  calls it a missing-reference problem, and LongTake measured +0.12. For singing, add an **open-mouth picture**:
  "if you don't want any dental surprises, it's good to have a reference image with the mouth open".
  [reported: Fuzz Puppy, "AI Face Motion Control - MiniMax H3 vs LTX-2.5", 2026-08-27,
  https://youtu.be/6yUOv7WrEbM]
- **A full-body or wardrobe picture** carries the clothes and build; the close-up carries the face. LongTake's
  phrasing that works: "the character from `<Picture 1>`, whose face is the face shown in `<Picture 2>`".
  [reported: LongTake]
- **A sheet only goes on top of separate pictures, never instead of them.** Put it last. LongTake's node tags it
  "the same person seen from several angles in", so the views read as one person. A dense 12-panel sheet did
  slightly better than a 3-view one. [reported: LongTake]
  - Mickmumpitz merges all references into one FLUX.2 Klein composite to save tokens
    [reported: https://youtu.be/Q2oVBVQNQ_U, 2026-08-12]. That trades identity for speed [inference].
- **Background: flat and neutral.** "Keep the background flat and avoid panels shot in a location other than the
  video's: reference composition is known to bleed into the output." [reported: LongTake]
  - If a picture has a recognisable background, forbid it in words.
  - Framing pulls too: "a different framing tends to win over the video after 1–2 s" (on the reference-video path).
    With depth ControlNet the framing is locked, so this matters less [inference].
- **Duplicates don't help** (+0.01) [reported: LongTake].
- **Two characters:** give each their own picture group and subject. A ComfyUI pack once declared every picture
  as `<Subject 1>` and "produced the average" of two people; fixed with a `reference_subjects` grouping.
  "Fewer characters per run still holds a face more firmly." [reported:
  https://github.com/jlucasmcrell/ComfyUI-H3-Multishot README, 2.6.x]
  - With two characters "it would sometimes confuse the characters" [reported: Fuzz Puppy video].
- **Blender CG images must not be identity references.** The `source_refs` in `bible.json` are MPFB renders: CG
  faces, tiny figures on a large grey canvas. Pictures with prominent figures transfer identity [reported:
  LongTake], so they would pull the CG face in [inference]. Use only the approved photoreal pack.

### 1.4 Resolution and small faces: the main risk at 864x480
- **H3 renders small faces badly.**
  - "MiniMax heavily distorts faces on wide shots … Close/medium shots look fine" [reported:
    https://huggingface.co/Comfy-Org/MiniMax-H3/discussions/30, 2026-08-05, 25 comments].
  - In the same thread: "1.0 MP is the sweet spot. Lower you get noise and distortions all over the place."
  - The Multishot pack's defaults moved to 736x1280 because "the model distorts faces below ~1 MP" [reported:
    Multishot README].
  - LongTake: 0.5 MP looked "plastic"; a 1.0 MP refine took the face from 0.31 to 0.49 [reported].
  - FaceRefine's premise: "H3 renders faces poorly when the head occupies a small fraction of the frame … persists
    at 720p and above" [verified: https://github.com/Carasibana/ComfyUI-H3-FaceRefine README].
  - SOTAI on Viggle-Animate (an H3 fine-tune): warped faces and eye artifacts in full-body shots, sharp in tighter
    shots [reported: https://youtu.be/Ff-_9m32Qq0, 2026-09-12].
- **Our canvas is 864x480 = 0.41 MP.** By that evidence, every non-close shot sits in the danger zone. Close-ups
  are where the 768p Track-B option or a post-pass matter most [inference].
- **Prompt adherence pulls the other way.** Several users find Ref2VA adherence **better** at 352-576p than at 768p
  [reported: https://huggingface.co/MiniMaxAI/MiniMax-H3/discussions/65]. So 480p is a reasonable structure pass,
  and the face is best fixed afterwards [inference].
- **Scale of the problem [inference]:** at 480p a medium-wide face is about 40 px and a wide face 20-30 px. ArcFace
  can't score those (§5), and no identity tool rescues them. For wides, identity is carried by hair, wardrobe,
  silhouette and the scarf. Spend the effort on the 17 close/medium-close shots plus 11 mediums.

### 1.5 Prompt wording
- **Official structure.** Six sections: `subject_definitions`, `summary`, `retention_analysis`,
  `detailed_description`, `overall_soundscape`, `non_diegetic_music`.
  - One subject may be defined by several pictures: "`<Subject 2>` is the fluffy white Samoyed in `<Picture 2>`,
    `<Picture 3>`, and `<Picture 4>`".
  - A picture used only to define a character gets no line of its own; cite it inside the subject.
  - At a subject's first appearance in a shot, "describe its referenced characteristics, position … and current
    action".
  - `retention_analysis` uses the fixed markers `fully_preserved` and the others.
  - [verified: https://github.com/MiniMax-AI/MiniMax-H3/blob/HEAD/.claude/skills/h3-prompt-writing/references/ref-en.txt]
- **Restate appearance, but never compete with the pictures.**
  - ai-muninn: restating the full appearance in each shot is required [reported].
  - Multishot measured, on the same seed: an auto-written identity sentence ("a woman in her thirties with dark
    hair tied back") rendered **that** person instead of the photographed one. "Looks exactly as in the reference
    photographs" rendered the right person. [reported: Multishot README "The writer no longer overrides your
    reference photographs"]
  - Reconciled [inference]: restate the things the pictures also show (hair, dress colour and cut, the mole, the
    scarf, age). Say the face *is* the face in `<Picture 1>` and `<Picture 2>`. Don't add generic face adjectives
    that the pictures don't match.
- **Write positively.** H3 runs at cfg 1.0, so there is no negative branch. A clause like "never blended with
  `<Subject 1>`" "only put blending into the conditioning" [reported: Multishot README].
  - Keep `bible.json`'s `avoid` list out of the positive prompt as negations. Phrase it as what to show: "live-action
    35 mm photograph" [inference].
- **Template for N16** (hy26, medium close, singing). Adapt per shot:

```text
subject_definitions:
<Subject 1> is Hsiao-yun, a 26-year-old Taiwanese woman. Her face is exactly the face in <Picture 1> (front close-up)
and <Picture 2> (three-quarter close-up): round-oval face, large dark eyes tilting slightly down at the outer
corners, straight dark brows, a small dark mole just below her left eye, pale warm skin. <Picture 3> shows her
singing with her mouth open. Her black hair swept up loosely with strands at the temples and her plain deep-red
fitted sleeveless dress come from <Picture 4>.
summary:
[reference generation] A frontal medium close-up of <Subject 1> singing at full voice on the stage of a grand
Buenos Aires opera house at night.
retention_analysis:
<Subject 1> (appears in [Shot 1]): fully_preserved - her face, mole, hair and red dress are retained exactly.
detailed_description:
Live-action feature film, 35 mm Kodak Vision3 500T, natural skin with visible pores, fine grain.
[Shot 1] From slightly low, <Subject 1>, the 26-year-old Taiwanese woman with the face of <Picture 1>, the small
mole below her left eye, her black hair swept up with loose strands at the temples and the deep-red sleeveless
dress, sings at full power with her eyes open, looking straight out. Gold key light, cyan backlight, catchlights
in her eyes. Static shot.
overall_soundscape: ...
non_diegetic_music: N/A
```

### 1.6 Steps and speed LoRAs
- **Finals: 20 steps, no speed LoRA.** The ComfyUI docs: "at 4 steps a reference can end up barely applied, and a
  subject's pose or face angle can drift away from the reference … leave the Enable Lightning LoRA switch off and
  run the base 20-step schedule; if the reference still drifts, raise the step count to 25"
  [verified: https://docs.comfy.org/tutorials/video/minimax/minimax-h3].
- **8 steps beats 4 for identity.** Turbo 8-step v1.0 gave a worst second of 0.63 against 0.52 for 4-step v0.1
  [reported: LongTake].
  - Ref2VA 8-step LoRAs that exist: lightx2v `minimax_h3_ref2v_turbo_8step_v1.0_768p(_comfyui)_bf16`
    [verified: https://huggingface.co/lightx2v/Minimax-h3-Turbo file list] and alibaba-pai
    `MiniMax-H3-Ref2VA-Acc-8Step` (rank 64) [verified: https://huggingface.co/alibaba-pai/MiniMax-H3-Acc-LoRAs].
- **⚠ TaoMate 3-step is not a Ref2VA LoRA.**
  - The official card lists "TaoMate-H3 T2AV" as released and "TaoMate-H3 Ref2AV — TBD". The validated setup is 8×H20.
    [verified: https://huggingface.co/TaoLiveAIGC/TaoMate-H3]
  - The ComfyUI repacks say "Base Model: MiniMax H3 (FL2VA)" and "Works best with the FL2VA version"
    [verified: https://huggingface.co/CZMartin22/TaoMate-H3-3step-ComfyUI, https://huggingface.co/Asirus/TaoMate_H3_3_Step_LoRA].
  - Used on the Ref2VA checkpoint it is off-label, at 3 steps, below the 4-step point where references are "barely
    applied" [inference].
  - **Use TaoMate drafts for framing and motion only. Never judge or select identity from them.** Use a Ref2VA
    8-step LoRA for identity drafts.
- **Draft settings don't carry over.** A seed that wins at 8 steps with a LoRA doesn't predict the 20-step final,
  because the trajectories differ [inference]. Retakes must be judged at final settings.

### 1.7 ControlNet and identity
- **Settings.** Single control 0.6-1.0; depth + pose combined at about 1.0 or less. "Ending the control window
  around 0.6 often works well because it locks the motion and layout early, then gives later denoising steps room
  to restore texture, lighting, and natural detail."
  [reported: https://www.runcomfy.com/comfyui-workflows/minimax-h3-fun-control-in-comfyui-depth-and-pose-video]
- **⚠ The depth pass carries the CG face.**
  - Our depth comes from MPFB heads that the user says are not consistent across shots.
  - At strength around 1 over the first 60-80% of steps, depth fixes nose length, jaw line and eye sockets: the
    same coarse geometry the identity pictures are trying to set [inference].
  - In image models, "the pose adopted from the template image results in a decrease in visual similarity to the
    reference image in terms of face shape" [reported: FaceChain-FACT, https://arxiv.org/pdf/2410.12312, search
    summary].
  - **Mitigation to test:** in the depth pass, replace the head's interior depth with a smoothed version (Gaussian,
    about 1/6 of head height, inside the head silhouette; keep the outline). The ControlNet then holds head position,
    size and turn, but not the CG face shape. Alternatively, end control earlier (0.5) on close-ups.
- **Pose pass:** draw body and hands from the rig. For the face, keep at most eyes, nose and ears for head
  direction. Dense 68/70-point landmarks would carry MPFB face proportions [inference]. Singing lips come from the
  audio lock, not the pose.
- **Character LoRAs with ControlNet:** untested. masafy warns to re-point both BasicGuider and BasicScheduler to the
  patched model, or it "fails quietly" [reported: https://huggingface.co/masafy/minimax-h3-masafy-lora].

### 1.8 Quantization and runtime precision
- **No published GGUF identity comparison for H3** (Q4_K vs Q5_K vs Q8). The awesome-minimax-H3 performance guide
  lists sizes only [verified: https://github.com/wildminder/awesome-minimax-H3/blob/main/guides/minimax-h3-performance.md].
- **MLX evidence:** Sawfwair's uniform 4-bit "changed the character into a helmeted figure" (SSIM 0.665); Q8 kept
  SSIM 0.90-0.92 (see `MLX_RUNTIMES.md`).
  - GGUF K-quants use per-block scales and keep sensitive tensors at higher precision, so they should lose less
    than uniform MLX 4-bit. This is unmeasured for H3 [inference].
  - **Measure it:** run the same N16 seed and pictures in Draw Things 8-bit as an identity reference (already a
    night-0 add-on in the runtime report) and compare ArcFace.
- **Reference-fidelity regression (#84 / ComfyUI #16589).**
  - Local ComfyUI started "reinterpreting" references after updates; the divergence is visible during sampling.
  - The one reported fix is removing `--fast fp16_accumulation` and any node that enables fp16 accumulation.
  - Still open.
  - [reported: https://github.com/MiniMax-AI/MiniMax-H3/issues/84, https://github.com/Comfy-Org/ComfyUI/issues/16589]
  - That flag is CUDA-specific. On MPS, keep to the runtime report's rule: no `--force-fp16` / `--fp16-*` / `--fast`
    [inference].
  - Pin the ComfyUI commit once identity is good, and re-score a reference shot after any update.
- **Full (unpruned) checkpoints flash every 17 frames** in ComfyUI because of a downcast in the time embedding;
  pruned checkpoints are fine. [reported: https://github.com/MiniMax-AI/MiniMax-H3/issues/85, 2026-10-05]
  - Our plan uses pruned GGUF.

### 1.9 Other identity failure modes on record
- **Seed lottery:** some seeds don't apply the reference [reported: MacroSony]. So plan for retakes, gated by score.
- **An audio reference recasting identity** (#91 above). For singing shots we lock the vocal into the audio latent
  (NativeAudioLock) instead of passing an `<Audio N>` reference. That is a different path, but it is untested for
  identity, so A/B it [inference].
- **Painted blush:** "strong red/blush patches" on cheeks that grow over the clip, on the plain Ref2VA checkpoint.
  The Realism-People LoRA suppresses them. [reported: https://huggingface.co/Comfy-Org/MiniMax-H3/discussions/55,
  2026-08-31]
  - fal's LoRA (trigger `r34l1sm`, 0.6-1.0, "works on … reference to video") is the test
    [verified: https://huggingface.co/fal/MiniMax-H3-Realism-People-LoRA].
  - It cost −0.02 identity in LongTake's refine.
- **"Face collapse" complaints** to MiniMax ("脸崩"): the answer was "currently being addressed systematically"
  [verified: https://huggingface.co/MiniMaxAI/MiniMax-H3/discussions/87, 2026-08-20]. No fix released.
- **Multi-frame injects silently ignored on MPS.**
  - `MiniMaxH3AddGuide` and "video img2img inject" (used by FaceRefine) ignore a multi-frame guide on MPS. A single
    still works.
  - Reported on macOS 26.5.2 and an M5 Max, still open.
  - [verified: https://github.com/Comfy-Org/ComfyUI/issues/16673, 2026-09-30]
  - Fun ControlNet also VAE-encodes a multi-frame control video, so the runtime report's "control honoured" test
    covers part of this. Inject-based refines need their own check.

---

## 2. Making the identity anchor consistent across ages and looks

### 2.1 Principle: one master, one edit per variant, every variant scored
- **Identity decays with chained edits.** In a September 2026 benchmark, ArcFace dropped 0.71→0.53 over four
  successive edits (gpt-image-2) and 0.65→0.50 (Nano Banana 2).
  [verified by sub-research: https://arxiv.org/html/2609.04151]
  - Open models are unlikely to do better [inference].
- **So:** master → each look in one edit. Never 26→23→20→17.
- **Make the master at about 21**, the middle of the 17-26 range, so no edit spans more than about 5 years. Score
  every look against the master. Within one person, expect cross-age scores lower than within-look scores [inference].
- **Age cues to prompt** (better than "9 years younger") [inference]:
  - 17: slightly fuller cheeks, natural brows, no makeup, school-age hair.
  - 26: leaner cheeks, groomed brows, light makeup.
  - Hair and wardrobe carry much of the age signal.
- **Specialist aging tools are SD1.5-era and built for big jumps** (for example 35→60). FADING: age MAE 6.3 years,
  similarity 0.63. PhotoMaker: 19.5 years, 0.30. [verified by sub-research: https://arxiv.org/html/2508.11284]
  - Strong agers "fail to preserve identity" [verified by sub-research: https://arxiv.org/pdf/2506.21008].
  - Not worth it for 17↔26. Possibly useful for the parents' +9-year coda [inference].

### 2.2 Tools that run on this Mac (ranked)
Use MLX-native tools (mflux, Draw Things) for stills, not ComfyUI on MPS:
- ComfyUI fp8 checkpoints crash on MPS [verified by sub-research: https://github.com/Comfy-Org/ComfyUI/issues/16107].
- Qwen-Image-2.1's VAE encode corrupts edit inputs on MPS (`--cpu-vae` workaround) [verified by sub-research:
  https://github.com/Comfy-Org/ComfyUI/issues/16433].
- **Installed mflux is 0.9.6** (`~/.venvs/mflux`), with FLUX.1 Kontext only. Current is 0.21.0 (2026-10-03). The
  user upgrades it in its own venv. [verified by sub-research: local check; https://github.com/mflux-community/mflux]

| Rank | Job | Tool on Mac | Notes |
|---|---|---|---|
| 1 | Age and wardrobe edits | **Qwen-Image-2.1 edit** (`mflux-generate-qwen-2.1-edit`, `-q 8`, about 18 GB peak) | Up to 10 references, "preserve identity for people and products" (vendor claim, no ArcFace). Defaults 40 steps, guidance 1.0. `--verify --verify-retries N`. Last reference sets the aspect. **Licence: Qwen Research, "Non-Commercial … research or evaluation purposes only"**: fine for this POC, never monetise [verified: https://huggingface.co/Qwen/Qwen-Image-2.1 LICENSE; mflux docs via sub-research]. One reviewer: "very good job preserving the original woman's face" vs Klein [reported: https://myaiforce.com/qwen-image-2-1/] |
| 2 | Fast variants, look plates | **FLUX.2 Klein 9B-KV** (mflux `-q 8`, or Draw Things) + dx8152 Klein-9B Consistency LoRA v2 | 4 steps; 9B about 53 s on an M4 Pro. One tester dropped Klein from portraits: "did not handle East Asian faces well" [reported: https://www.criticatv.com/z-image-vs-flux-klein-vs-qwen-image-krea-2-comfyui/]. 9B licence non-commercial and requires "filters or manual review" [verified by sub-research: https://huggingface.co/black-forest-labs/FLUX.2-klein-9B] |
| 3 | Fallback editor (Apache-2.0) | **Qwen-Image-Edit-2511** (Draw Things, or mflux mixed-q4), official 40 steps / true CFG 4 | A 4-step community merge turned a head turn into "a completely different person"; the official 40-step / CFG-4 recipe fixed it [verified by sub-research: https://github.com/DavidJBarnes/wanly-console/issues/574] |
| Master (text-to-image) | | **Z-Image Turbo** (Apache-2.0, mflux `-q 8`, 9 steps) > Krea 2 Turbo > Qwen-2.1 T2I | "Natural, consistent features" for East Asian faces [reported: criticatv, above] |
| Second tier | Identity adapters | PuLID (FLUX.1; Draw Things has native PuLID), InfiniteYou, InstantID, PhotoMaker, USO, UNO | FLUX.1/SDXL-era, CUDA-centric. USO gives noise on MPS; UNO has an MPS autocast error; InfiniteYou "haven't tested on macOS". The WithAnyone benchmark (ICLR 2026, single person): InstantID .464, PuLID .452, Kontext .324, Qwen-Edit (2025) .324. That predates 2511 and 2.1 [verified by sub-research: https://arxiv.org/html/2510.14975] |

### 2.3 Turnaround and expression pictures
- Generate a sheet for consistency across views, then **crop each view and feed the crops as separate pictures**.
  This follows §1.3: the sheet goes last, if at all [inference].
- **Mole side:** turnaround edits can mirror the face. Check the mole is below her **left** eye (image right when she
  faces the lens) in every picture [inference].
- **Per look, the pack to approve:**
  - front face, 1024², neutral, grey background;
  - 3/4 face left and right;
  - profile, if any shot in that look turns to profile;
  - knees-up wardrobe crop, 640x1024 or 768x1152;
  - for hy17club and hy26 (singing): one open-mouth singing face.
- **Uncle Hai:** a master at 73 made directly. Keep the scar visible under the scarf edge in the 3/4 picture, and
  include the red scarf and windbreaker crop. The bandoneon is a separate object picture where it matters.

### 2.4 A real photo as the face source
- **Technically, yes, everywhere.** The editors and FaceFusion accept real photos, and local H3 has no face filter
  (§1.1). A consenting adult's photo gives the strongest photoreal anchor [inference].
- **Licence terms that apply** [verified: https://huggingface.co/MiniMaxAI/MiniMax-H3/raw/main/LICENSE, AUP revised
  2026-08-02]:
  - AUP 13: no "impersonat[ing] another person without that person's consent".
  - AUP 12: public posts must "clearly and prominently" disclose machine generation.
  - The licence excludes the EU, UK, Republic of Korea and USA. Taiwan is inside the Applicable Territory.
  - FaceFusion's swapper and ArcFace models, insightface's packs, Klein 9B and Qwen-Image-2.1 are all non-commercial
    or research-only [verified by sub-research: https://docs.facefusion.io/introduction/licenses,
    https://pypi.org/project/insightface/]. Fine for this POC. A blocker if the film is ever monetised.
- **Ethics and consent note:**
  - Only an adult who gives written consent covering AI alteration, de-aging to 17, the non-commercial scope,
    distribution and deletion on request.
  - **Never a real minor's photo for the 17-year-old looks.** De-age the consenting adult, or use a synthetic master.
  - No public figures or look-alikes. With a synthetic master, check it doesn't resemble a known person.
  - Label the film as AI-generated. Keep the 17-year-old depictions non-sexual (they are, in the story).
  - Keep a short manual-review log (Klein 9B's licence asks for review).

---

## 3. Post-pass identity enforcement on the Mac

| Candidate | Runs on M6 32 GB? | Resolution | Temporal | Lips / expression | Verdict |
|---|---|---|---|---|---|
| **FaceFusion 3.9.1** (2026-09-30; 30.1k★, pushed 2026-10-04) | Yes: onnxruntime 1.30 CoreML (fp16 swappers run as MLProgram on CPU+GPU); content analyser forced to CPU | inswapper native 128 (soft on close-ups); **hyperswap 1a/1b/1c, ghost, simswap, uniface, alphaface 256**; simswap_unofficial 512; pixel boost up to 1024 via interleaved sub-crops | **No landmark smoothing.** The tracker (since 3.7.0, off by default) only refills missed detections inside ±N frames. Several source images are averaged into one identity | **Expression restorer** (LivePortrait) puts the original expression back, can be limited to the lower face | **Primary post-pass** [verified by sub-research: https://github.com/facefusion/facefusion at tag 3.9.1, docs.facefusion.io] |
| ComfyUI-H3-FaceRefine 1.1.2 (452★, 2026-09-13, MIT) | Mac never mentioned; insightface on CPU; **at risk from MPS #16673** (it uses video latent inject) | Crop canvas 512-768, regenerated by H3 | Crop centre and size smoothed (Gaussian 21/51 frames); cut-aware; all frames in one H3 pass | NativeAudioLock lip-sync | **Second fallback**, H3-native skin and light; +0.05 only on a 1.0 MP video [reported: LongTake]; issue #4 "small face not modified" [verified: https://github.com/Carasibana/ComfyUI-H3-FaceRefine] |
| ComfyUI-ReActor 0.7.1β3 | CoreML picked automatically; one M1 user reported "No faces found" | inswapper 128 / reswapper / hyperswap 256, **no pixel boost** | Every frame independent, no tracking | None | Not recommended (FaceFusion is a superset) |
| H3 Character-Swap LoRA (akatz) | Like our H3 | Whole-frame Ref2VA | — | "close-up facial expressions may not match" | Not a face fixer [verified by sub-research: HF card] |
| Viggle-Animate (H3 fine-tune; GGUF Q4 11.6 GB) | Untested on Mac | Full character from one repainted frame | 3-pass sampler | With audio pinned | Only for full re-dos; needs an aligned first frame [reported: https://youtu.be/Ff-_9m32Qq0] |
| Stand-In, Lynx, Phantom, MAGREF, ConsisID, HunyuanCustom, SkyReels-A2, VACE | CUDA; Wan-based; 24-80 GB | 480/720p | native | regenerated | Wrong base model, too heavy. Skip |
| LivePortrait standalone | MPS path "maybe 20x slower than RTX 4090" | 256 in / 512 out | Kalman smoothing | its strength | Use only inside FaceFusion's expression restorer |
| Restorers (GFPGAN, CodeFormer, GPEN; KEEP, PGTFormer, DicFace; RestorerID, ReF-LDM, RGFVR) | Classic ones inside FaceFusion on CoreML; temporal ones CUDA-tested | 512 | per-frame ones flicker | — | Not identity tools (no reference in the runnable ones). Enhancer only at a low blend |

**FaceFusion starting command** (flags checked against the 3.9.1 source by sub-research; values are starting points
[inference]):

```bash
python facefusion.py headless-run --execution-providers coreml --download-providers huggingface \
  --source-paths pack/hy26_front.png pack/hy26_34L.png pack/hy26_34R.png \
  --target-path shot.mp4 --output-path shot_ff.mp4 \
  --processors face_swapper expression_restorer face_enhancer \
  --face-selector-mode reference --reference-frame-number <sharp frontal frame> --reference-face-distance 0.35 \
  --face-selector-gender female \
  --face-detector-model yolo_face --face-detector-score 0.4 --face-landmarker-model 2dfan4 \
  --face-tracker-score 0.3 --target-frame-amount 3 \
  --face-mask-types box occlusion --face-occluder-model xseg_2 --face-mask-blur 0.35 \
  --face-swapper-model hyperswap_1b_256 --face-swapper-pixel-boost 512x512 --face-swapper-weight 0.5 \
  --expression-restorer-factor 70 --expression-restorer-areas lower-face \
  --face-enhancer-model gfpgan_1.4 --face-enhancer-blend 30 \
  --output-video-quality 95 --video-memory-strategy moderate
```

- **`--face-swapper-weight`.** I read the source: `numpy.interp(weight, [0, 1], [0.35, -0.35])`, which then blends
  in the target (H3) embedding by that amount. So 0.5 = pure master identity. Below 0.5 keeps up to 35% of the H3
  face, which is gentler on drift-free shots. [verified:
  https://github.com/facefusion/facefusion/blob/3.9.1/facefusion/processors/modules/face_swapper/core.py]
- **Wet or night faces:** start with the enhancer **off**. The swap regenerates the face pixels, so droplets and
  specular sheen can disappear and the face looks dry and pasted. Re-add rain sheen with a low-denoise H3 pass only
  if inject works on MPS [inference].
- **Hai:** a separate run with his pack and `--face-selector-gender male`. Two-person shots need two passes.
- **Order:** compare swap-after-upscale (more pixels to paste into, no re-hallucination by the upscaler) against
  swap-before-upscale on night 0 [inference].
- **Known risks:**
  - "face jittering" and "face bouncing" (FaceFusion's own terms);
  - pale tone at the mask edge under hard light, with no colour-match option;
  - profiles;
  - rain streaks treated as occluders;
  - teeth and mouth interior on singing shots;
  - the NSFW checker halts if more than 10% of the 1-per-second checked frames are flagged, so bare-shoulder dance
    shots could false-trigger.
  [verified/reported by sub-research: docs.facefusion.io; ReActor #184]
- **Hype flags:** "478 landmarks, zero flicker" comes from third-party facefusion.co / face-fusion.com sites, not the
  project. The code uses 5- and 68-point landmarks. The hyperswap "1a fastest, 1c premium" ranking is unsupported:
  all three ONNX files are 402,742,682 bytes. [verified by sub-research: HF facefusion/models-3.3.0]

---

## 4. Identity LoRA for H3: rented GPU only

- **ostris/ai-toolkit.**
  - Trains rank-16 LoRAs on `qkv_proj`, `out_proj` and the MLPs (208 modules, `adaln_proj` excluded). Arches
    `minimax_h3` and `minimax_h3_ref2va`. Needs Ostris's de-distillation "training adapter" (Ref2VA v1-v3).
  - Runs on the pre-quantized Comfy int8 convrot DiT (20.97 GB pruned) plus the nvfp4 text encoder (15.69 GB).
  - README lists "MacOS (Apple Silicon, experimental)". There is no H3 run on a Mac anywhere. Mac issues on other
    models: LoRAs stuck at zero with qfloat8 on MPS (#925), non-convergence (#871).
  - [verified by sub-research: https://github.com/ostris/ai-toolkit and issues]
- **Memory reality.** The staged training set is about 41 GB in host RAM. 50 GB-RAM hosts were OOM-killed with a
  48 GB card; it completed on 188 GB RAM. [verified by sub-research: https://github.com/masafykun/minimax-h3-masafy-lora]
  - musubi-tuner calls 64 GB of host RAM a "comfortable floor"; its text-encoder block swap "requires CUDA"
    [verified by sub-research: https://github.com/kohya-ss/musubi-tuner/blob/main/docs/minimax_h3.md].
  - Every MLX H3 port is inference-only. Phosphene trains LTX LoRAs only and says "Training needs 64 GB".
  - **A 32 GB Mac can't do it** [inference from all of the above].
- **akatz Character-Swap recipe:**
  - RTX PRO 4500 Blackwell 32 GB, about $11 overnight, 1,000 steps, rank 16, AdamW8bit 5e-5.
  - convrot8 DiT + nvfp4 text encoder, layer offload.
  - 94 synthetic triplets + 40 regularization clips. A generic swap, not a per-person identity LoRA.
  - [verified by sub-research: https://huggingface.co/akatz-ai/MiniMax-H3-Character-Swap-LoRA]
- **Does a character LoRA even add identity on top of Ref2VA?** masafy: with Ref2VA "the reference image already
  pins the character's structure"; the LoRA mainly added style. Best at step 500, strength 0.8. Nobody has
  published face-similarity numbers for an H3 identity LoRA.
  [verified by sub-research: https://huggingface.co/masafy/minimax-h3-masafy-lora]
- **Compatibility:** a LoRA trained on pruned int8 applied cleanly to GGUF Q3_K_M (208/208 modules), so it should
  load on our GGUF [verified by sub-research: same].
- **If it is ever done:** rent a CUDA GPU with 32 GB+ VRAM **and 64 GB+ system RAM** (rent by RAM). The
  best-documented run: RTX 6000 Ada 48 GB / 188 GB RAM, 800 steps about 2 h, about $2.
  - Requires the user's explicit approval; "nothing paid" currently rules it out.
  - Rank it last: Ref2VA pictures plus a post-pass are free and better evidenced.

---

## 5. Measuring identity locally

- **Model.** insightface **buffalo_l = ResNet50 @ WebFace600K (`w600k_r50`) + SCRFD det_10g**. It is not R100 as
  some earlier notes say; antelopev2 is the R100.
  - insightface 2.1 (2026-10-03) is a pure-Python wheel and picks CoreML automatically.
  - Models are non-commercial research only.
  - Its MR-ALL subgroup score is **74.96 for East Asian** vs 94.70 for Caucasian, so calibrate on our own faces.
  - [verified by sub-research: https://pypi.org/project/insightface/2.1/,
    https://github.com/deepinsight/insightface/blob/master/python-package/docs/model_zoo.md]
- **Zero-install fallback, available now.** OpenCV YuNet + SFace in `~/.venvs/restyle-qa` (OpenCV 5.0.0; SFace
  same-person cosine 0.363). AuraFace-v1 (Apache-2.0) is weaker on profile and age (CFP-FP 95.19, AgeDB 96.10).
  [verified by sub-research: local check; https://huggingface.co/opencv/face_recognition_sface;
  https://huggingface.co/fal/AuraFace-v1]
- **Install, user-run, own venv** (never `.venv-mv`):
  - `uv venv ~/.venvs/faceid --python 3.12 && uv pip install --python ~/.venvs/faceid/bin/python insightface==2.1 onnxruntime==1.30.0`
  - Fetch buffalo_l from an HF mirror (GitHub is slow here), e.g. `immich-app/buffalo_l`, and check sha256.
  - Score on the CPU provider for reproducibility. Switch to CoreML only after a parity check (cosine >0.999)
    [inference].
- **Thresholds for scale:**
  - insightface demo: ≥0.28 same person.
  - insightface GUI: 0.40.
  - deepface buffalo_l: similarity ≥0.45.
  - SFace: 0.363.
  - Reference-to-video papers: 0.5-0.7.
  - H3 with a face picture: 0.72 / worst 0.52. After a swap: 0.88.
  - [verified/reported: §1.2 sources;
    https://github.com/serengil/deepface/blob/master/deepface/config/threshold.py]
- **Per-shot gate (buffalo_l)** [inference; calibrate first]:

| Verdict | Rule |
|---|---|
| **PASS** | median ≥ 0.50 **and** p10 ≥ 0.35 **and** margin ≥ 0.10 over the other character's template |
| **REVIEW** | median 0.40-0.50, or p10 < 0.35, or std > 0.10, or fewer than 8 valid frames |
| **FAIL** | median < 0.40, or >20% of valid frames < 0.28, or margin < 0.05 (swap or blend) |

  - **Valid frame:** face box ≥ 48 px (at native 480p), |yaw| ≤ 45° (insightface's 3d68 gives the pose),
    detector score ≥ 0.6. Detect at `det_size=(864,480)`.
  - **Wides with fewer than 8 valid frames are "N/A", not "fail".** Judge them by eye on hair, wardrobe and
    silhouette.
  - **Template:** the L2-normalised mean of the look's 3-6 approved pictures.
  - **Calibrate before trusting the numbers:**
    - genuine pairs: pack pictures against each other, also downscaled to 480p face sizes;
    - impostor pairs: her vs Hai, her vs the mother, plus about 20 unrelated faces;
    - set FAIL ≥ the impostor p99 and PASS ≤ the genuine p25.
  - **Cross-look check (17 vs 26):** a sanity floor of about 0.30. First measure master-vs-look on the pack; that is
    the ceiling.
  - **Cross-shot check:** per-shot centroid vs the look centroid. Flag shots below median − 2.5·MAD.
  - **By eye:** the mole side on every close-up.
- **Retake automation:**
  - Sample every 3rd frame.
  - Detect all faces, assign each to a character by best cosine, and link faces across frames by IoU.
  - Report median, p10, std, the worst 0.5 s window, valid-frame ratio and margin.
  - **Close and medium shots: up to 3 takes at final settings, stopping at the first PASS. Wides: 1 take.** Rank
    takes by median, then p10.
  - Reusable code: ConsisID and OpenS2V FaceSim scripts (largest face only, CUDA hard-coded: patch the device).
    [verified by sub-research: https://github.com/PKU-YuanGroup/ConsisID/blob/main/eval/get_facesim_fid.py]

---

## 6. The consistency recipe for this film (ranked by evidence)

**Strong evidence** (several independent sources, or measured):
1. **A photoreal face close-up in every shot with a readable face, named in the prompt.** Measured +0.12;
   "missing reference problem" otherwise.
2. **Finals at 20 steps without speed LoRAs** (25 if the face drifts). Identity drafts with an 8-step **Ref2VA**
   LoRA, never 4-step and never TaoMate.
3. **One master and single-step derivatives.** Chained edits lose 0.15-0.2 cosine.
4. **Small faces will be weak at 0.41 MP.** Put the identity effort into the 17 close/medium-close shots and the
   11 mediums. A post-pass is expected, not exceptional.
5. **Seed lottery:** gate every shot and retake on fail.
6. **A face-swap post-pass lifts identity the most** (0.88 / 0.85), at a skin-texture cost.

**Medium evidence** (single tests, or claims without numbers):
7. **Pictures:** separate crops on a flat background, a sheet only as an extra last picture, no duplicates.
8. **Prompt:** restate the visible attributes (hair, dress, mole, age), point the face at the picture, no competing
   face adjectives, no negations.
9. **Singing looks:** an open-mouth picture. No `<Audio N>` voice reference in Ref2VA. A/B NativeAudioLock for
   identity.
10. **`ref_image_size`:** `match` with tight face crops. Test `max` once with pre-sized pictures.

**Inference** (test before relying on it):
11. **Blur the head interior in the depth pass.** No dense face landmarks in the pose. Depth about 0.8, `end_percent`
    0.6 (0.5 on close-ups).
12. **A per-shot first-frame plate as a keyframe.**
    - Make frame 0 photoreal with Qwen-2.1 or Klein from the EEVEE frame plus the look pack.
    - Score it: cheap, image-level retakes.
    - Anchor it with `MiniMaxH3AddGuide` at `frame_idx 0` (a single image works on MPS) or as "`<Picture N>` is
      the first frame of [Shot 1]".
    - I2V-style anchoring scored 0.886 in #91. LongTake: keyframe alone 0.6, plus a face picture 0.75-0.8.
    - It moves most of the identity lottery from 40-minute video runs to 1-minute stills.
13. **Q5 over Q4** if it fits. Use Draw Things 8-bit as the identity yardstick.

**Per-shot picture budget (≤ 9):**

| Shot type | Pictures |
|---|---|
| Hsiao-yun alone, close / medium-close | P1 face front · P2 face 3/4 (side of the shot) · P3 open-mouth (singing looks) · P4 wardrobe crop · [P5 profile if the shot turns] · [last: sheet, optional] · [first-frame plate as keyframe] |
| Hsiao-yun alone, medium / wide | P1 face front · P2 wardrobe crop · [P3 3/4] · [face-free environment plate] |
| Hsiao-yun + Hai (S10, S14, N04, N05, N09, N10) | Her: face front, 3/4, wardrobe. Him: face front, 3/4, scarf/windbreaker crop. Two subjects, each citing their own pictures. Score the margin |
| Parents (S02-S04, S08, S09, S16, S17, S43, S44, S46, S47, S50) | 2 per parent per shot. The coda uses the +9 masters; the younger-era shots use the base masters |

**QA gate and fallback chain** per shot:
1. Generate at final settings.
2. Score (§5).
3. PASS → done.
4. REVIEW or FAIL → retake (up to 3 for close/medium).
5. Still failing → FaceFusion pass → re-score and check by eye (wet look, mouth, flicker).
6. Still bad → FaceRefine, if inject works on MPS. Otherwise Track B 768p for that shot, or keep the best take and
   accept it.

**Changes this implies for `H3_RUNTIME_REPORT_2026-10-05.md` §2:**
- Replace "FLUX.2 Klein look plate, age-specific sheet, face close-up, Hai's sheet" with the per-look crop pack
  above. The sheet moves to optional-last.
- Drafts use a Ref2VA 8-step LoRA, not TaoMate.
- Add the depth head-blur and the identity gate to the graph and the metrics.

---

## 7. Night-0 identity tests (priority order; on the M6, at final settings unless stated)

Image stage (needs only the mflux upgrade and the scoring venv; can run before H3 is installed):
1. **Calibrate the scorer.** buffalo_l (or SFace now): genuine/impostor distributions on test faces at 480p crop
   sizes. Fixes the PASS/FAIL numbers (~30 min).
2. **Master bake-off.** Z-Image Turbo vs Qwen-2.1, 8 seeds each, at about 21. Pick by eye, then create the hy26 look
   with Qwen-2.1 edit vs Klein 9B-KV vs 2511 in **one edit**. Record the cosine to the master, time and mole side.
   Then hy17 directly from the master vs via a 20→17 chain, to confirm the decay locally.

H3 stage (after the runtime report's VAE and control-honoured checks):

3. **MPS multi-frame inject check.** 39 frames, AddGuide with a 22-frame clip vs a still. If the clip is ignored,
   FaceRefine and any H3 refine pass are off the Mac route (#16673). About 15 min.
4. **N16 (hy26, MCU, 73 frames, singing)**, four runs on one seed. Score each.
   - A: pictures only (front, 3/4, open mouth, wardrobe), depth 0.8 / end 0.6.
   - B: A + first-frame plate keyframe.
   - C: A with the head blurred in the depth pass.
   - D: A + NativeAudioLock vocal (checks the identity-recast risk).
5. **N16 at 8-step Ref2VA Acc vs the 20-step winner.** Decides whether medium and wide finals can use 8 steps.
6. **`match` vs `max`** with pre-sized pictures, on the winning N16 setup (one run).
7. **Quantization:** the winning N16 setup in Draw Things 8-bit (no ControlNet there, so compare face crops only)
   vs our Q4/Q5.
8. **Morning, FaceFusion** (minutes per shot): on the best N16, on N08 (rain close-up), and on N05 (her + Hai,
   medium, rain). Check wet look, mouth and teeth, flicker (std of per-frame cosine; static-region flicker), and
   that the right person is swapped. Swap before vs after the upscale.
9. **Two-character N05** generation: margin ≥ 0.10 for both faces, no blending.

Decision rules:
- If B ≫ A, every close and medium shot gets a scored first-frame plate.
- If C ≥ A on identity with the same structure IoU, head-blurred depth becomes standard.
- If D drops identity, singing shots lock the audio in a second, low-denoise pass, or lip-sync is fixed in post.
- If FaceFusion looks pasted on wet faces, it is limited to dry and indoor shots, and rain close-ups rely on
  retakes, plates and Track B 768p.

---

## 8. Hype and weak-evidence flags
- "100% Face Consistency with Qwen Image Edit 2511" (YouTube): uploaded 2025-11-15, before 2511 existed; uses a face
  LoRA and a detailer at a fixed angle [verified by sub-research: https://www.youtube.com/watch?v=ydzMmHhm_9c].
- PuLID-Flux2 "Strong": self-rated, no benchmark. Qwen 2511 and 2.1 identity claims: vendor plus single reviewers,
  no ArcFace numbers.
- FaceFusion third-party sites' "zero flicker, 478 landmarks"; the hyperswap 1a/1b/1c ranking (above).
- RunComfy's "`max` can improve identity": no numbers. #91's case was not rescued by `max`.
- LabMike3D's "H3 faces are garbage" thread mixes measured wide-shot failures with venting. The wide-shot point is
  corroborated; the rest is opinion.
- LongTake's numbers are one author's private tests (26★), but they are the only systematic H3 identity
  measurements found. Treat them as direction, not as calibration.
- TaoMate as an "H3 3-step" accelerator is real for T2AV/FL2VA. For Ref2VA it is unvalidated.

---

## 9. Sources read directly for this note (2026-10-05)
- https://github.com/Comfy-Org/ComfyUI/blob/master/comfy_extras/nodes_minimax_h3.py (master 5c460d8)
- https://github.com/Comfy-Org/ComfyUI/pull/16020 ; issues #16589, #16673
- https://github.com/MiniMax-AI/MiniMax-H3 (README, tree, issues #84, #85, #17; `.claude/skills/h3-prompt-writing` SKILL.md, ref-en.txt)
- https://huggingface.co/MiniMaxAI/MiniMax-H3/raw/main/LICENSE ; discussions #65, #87, #91
- https://huggingface.co/Comfy-Org/MiniMax-H3 discussions #30, #48, #55, #56
- https://github.com/mark9009/ComfyUI-H3-LongTake (README)
- https://github.com/jlucasmcrell/ComfyUI-H3-Multishot (README)
- https://github.com/MacroSony/minimax-h3-chained-character-swap (references/RECIPE.md, LIMITATIONS.md, GOTCHAS.md)
- https://ai-muninn.com/en/blog/minimax-h3-ref2va-two-characters
- https://docs.comfy.org/tutorials/video/minimax/minimax-h3 ; https://docs.comfy.org/tutorials/video/minimax/minimax-h3-native
- https://www.runcomfy.com/comfyui-workflows/minimax-h3-fun-control-in-comfyui-depth-and-pose-video
- https://huggingface.co/alibaba-pai/MiniMax-H3-Fun-Controlnet-Union-2.0 ; https://huggingface.co/alibaba-pai/MiniMax-H3-Acc-LoRAs
- https://huggingface.co/lightx2v/Minimax-h3-Turbo (file list)
- https://huggingface.co/TaoLiveAIGC/TaoMate-H3 ; https://huggingface.co/CZMartin22/TaoMate-H3-3step-ComfyUI ;
  https://huggingface.co/Robert1212star/TaoMate-H3-3Step-ComfyUI ; https://huggingface.co/Asirus/TaoMate_H3_3_Step_LoRA
- https://huggingface.co/fal/MiniMax-H3-Realism-People-LoRA ; https://huggingface.co/prithivMLmods/MiniMax-H3-Facial-Realism-CloseUp
- https://github.com/Carasibana/ComfyUI-H3-FaceRefine (README, issue list)
- https://github.com/wildminder/awesome-minimax-H3/blob/main/guides/minimax-h3-performance.md
- https://github.com/facefusion/facefusion/blob/3.9.1/facefusion/processors/modules/face_swapper/core.py
- https://huggingface.co/Qwen/Qwen-Image-2.1 (LICENSE) ; https://huggingface.co/api/models/Qwen/Qwen-Image-Edit-2511
- YouTube auto-captions: https://youtu.be/Q2oVBVQNQ_U (Mickmumpitz, 2026-08-12), https://youtu.be/Ff-_9m32Qq0 (SOTAI,
  2026-09-12), https://youtu.be/3LdtyMeELWk (Benji, 2026-08-10), https://youtu.be/6yUOv7WrEbM (Fuzz Puppy, 2026-08-27)
- Search summary only: https://arxiv.org/pdf/2410.12312 (FaceChain-FACT)

**Read by sub-research (three parallel agents, same day).** Full URL lists are in their reports. Key ones:
- facefusion repo and docs (3.9.1); Gourieff/ComfyUI-ReActor; LivePortrait; KEEP, PGTFormer, DiffBIR, SVFR, DicFace;
  Stand-In, Lynx, Phantom, MAGREF, ConsisID, HunyuanCustom, VACE; Viggle-Animate cards.
- ostris/ai-toolkit (source and issues #775, #871, #925, #991, #1009, #1017, #1050); masafykun/minimax-h3-masafy-lora;
  kohya-ss/musubi-tuner H3 docs; SimpleTuner and diffusion-pipe H3 docs; akatz LoRA card and discussions;
  mrbizarro/phosphene.
- insightface 2.1 docs and model zoo; OpenCV SFace/YuNet; AuraFace; deepface thresholds; ConsisID and OpenS2V eval
  scripts; Lynx, Stand-In, ConsisID, PuLID and OpenS2V papers.
- mflux (README, flux2/qwen/qwen21 docs, PRs #420 #749, issues #386 #817); draw-things-community releases;
  Qwen-Image-2.1 and Edit-2511 cards; FLUX.2 Klein 9B card; dx8152 Klein consistency LoRA; WithAnyone
  (arXiv 2510.14975); arXiv 2609.04151 (edit-chain decay); age-editing papers 2506.21008 and 2508.11284;
  myaiforce and criticatv comparisons; ComfyUI issues #16107, #16433, #16435.
