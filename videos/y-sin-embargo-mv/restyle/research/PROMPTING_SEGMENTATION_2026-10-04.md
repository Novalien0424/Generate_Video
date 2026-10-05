# Photoreal restyle of "Y sin embargo": prompting, segmentation, lip sync, text, QA

Research date 2026-10-04 (sources captured 14:17–14:33 UTC). Scope: how to write prompts and cut the 62 Blender
shots into requests for fal video models, mainly ByteDance Seedance 2.5 reference-to-video and MiniMax H3 Max
3d-to-video. A parallel agent covers the model list, prices and API schemas. This file repeats only the limits
that decide prompts and segmentation. Nothing was generated, no account was used. `[n]` points to a source in §13.
**Unverified** marks claims I could not confirm from a primary source or a dated test log.

---

## 0. The short version

1. **The face filter decides the route.** BytePlus documents that Seedance 2.5 and the 2.0 series refuse
   reference images or videos that contain a real human face [3]. Two independent dated logs show that through
   fal **every photoreal face is refused, even AI-generated ones**, including Seedance's own output and frames
   taken from it, while **stylized faces pass and hold identity** [17][18]. (The classifier works image by image,
   and one photoreal portrait did pass [18].) So with Seedance on fal:
   - the identity references must stay stylized: our MPFB face crops, not photoreal anchors;
   - photoreal anchors can go in only as face-free environment plates or headless wardrobe crops;
   - one restyled shot can't be fed in as a reference for the next.

   H3 Max has no documented face ban [9][11]. Use it, or LTX render-to-real, wherever a *photoreal* identity
   anchor must drive the shot.
2. **Seedance: use the *editing* task for timing-exact restyle.** On BytePlus, editing keeps the input's aspect
   and duration, and the output can be up to 0.4 s shorter [2]. fal exposes it as `task: "editing"` [6]. The
   *reference* task needs an integer output length of 4–30 s, and timestamps there "give an event its share of
   the running time rather than marking a frame-accurate cut" [5]. Editing needs a source of 4–30 s on BytePlus
   [2]. The fal schema allows 1.8–30.2 s for any video reference [6], but whether shorter edit sources work on
   fal is **unverified**. So short shots are grouped (see §6).
3. **H3 3d-to-video handles shots one by one.** It "plans the source shots … renders each shot, and assembles"
   them [7]. It accepts ≤15 s and ≤32 shots [7][8], and bills each shot at a 5 s minimum [8]. Putting several
   short shots in one guide saves requests but not money. With your own references it gives no extra
   consistency, because the same references are applied to every shot [8] (my inference). It has no seed
   parameter [7].
4. **Keep each prompt to its own job.**
   - Seedance: bind every reference to one narrow role and name what must not transfer [5][1]. Use `@Video1`
     directly in edit prompts, never "reference @Video1", or the request is classed as a reference task [1].
   - H3 3d-to-video: the prompt is short "scene intent" saying what the proxies are (≤2,000 characters). Camera,
     trajectories, timing and object count always come from the video [7][8].
   - Write what you want, not bans: "no camera move" does nothing, "one continuous take" works [13].
5. **Lip sync is a separate pass, gated by QA.** No source shows that video-to-video restyle keeps mouth shapes
   frame-exact. Measure mouth aperture on every singing shot. Where it fails, run a sync-3 pass driven by the
   isolated vocal stem (sync.so: "for song lip sync, isolate and upload just the vocals track" [22]). Budget for
   most readable close-ups needing it.
6. **N10 text: composite, don't generate.** Render a textless card plus a text layer in Blender, restyle the
   textless plate, and corner-pin the text back using Blender's own 2D track of the card.
7. **QA everything locally.** Check edge-PSNR and silhouette IoU against the guide, motion-energy
   cross-correlation for timing, AuraFace (Apache-2.0, ONNX) identity cosine against the approved anchor of
   each look, VBench-style flicker, mouth-aperture correlation and OCR. Thresholds are in §9; the proposed ones
   need calibrating on the pilot.

---

## 1. The 2026-09-30 notes, checked

| Note | Status today | Source |
|---|---|---|
| Grey/clay playblast → Seedance 2.x/2.5 reference video plus role-bound `@Image` refs; map each proxy to a character | **Confirmed, official.** The Seed launch post shows clay-render prompts ("Refer to @Clay Render 1 for camera movement, pacing, shot-size transitions, subject trajectory, and blocking. Refer to @Image 2 for character design, scene, materials, lighting…"). BytePlus/fal: "Map each geometric object in the prompt to the subject or prop it stands for". A *fine* blockout "is re-rendered with new materials, characters, scenes and style while structure, action, spatial layout and camera treatment hold". | [4][5a] |
| Forbid "white-model blocks, rigid sliding, robot running"; spell out contacts | Contacts confirmed: "break physical movement into contacts", cause before reaction [5]; a "PHYSICS LAWS" block plus per-hand prop ownership ended physics re-rolls [17]. The exact banned phrases are **unverified** (no primary source found). | [5][17] |
| Reference clips of 3–10 s drift less | **Unverified**, no primary source found. Kept as a soft cap of ~10 s per segment. | – |
| fal blog (Jul 13): 20–40 edit candidates per keyframe, edge-PSNR vs clay ~17+, 50 % overlay, 3–4 seeds, crop refs to delivery aspect, fix missing elements in Blender | **Confirmed, verbatim.** Extra details: five-part keyframe prompt (contract, input roles, numeric spatial survey, verbatim style block, self-check clause); edit models "match the MAJORITY aspect of its inputs"; the first frame must show every key element. | [10] |
| H3 3d-to-video: clay guide at exactly 24 fps, 1–3 look plates, never clay frames as look plates | **Confirmed** for the local ComfyUI workflow (Mickmumpitz). The hosted fal endpoint takes up to 8 reference images and "uses them directly for every shot". | [13][14][7] |
| Reference images showing a different room overrode the guide's room | **Unverified** (test not found). Consistent with fal's own wording that the references are used for every shot. Use look plates of the *same* set. | [7] |
| H3 prompt = scene intent | **Confirmed** ("what your proxies represent … camera, trajectories, timing and object count remain defined by the video"; optional, ≤2,000 chars, "matters most when you send no reference images"). | [7][8] |
| Up to 32 shots and 15 s per guide | **Confirmed.** Cuts are made "by binding cameras to timeline markers". | [7][8] |
| Frame grids: H3 local 17k+5 @24 fps; Wan 4n+1 @16 fps; LTX 8k+1 @24 fps | H3 local **confirmed** (lengths snap down to 90, 107, 124 … 362; 362 frames ≈ 15 s). LTX render-to-real **confirmed** (8k+1, 9–481 frames). Wan **unverified** here. The hosted H3 endpoint takes "duration … automatically from the video" and returns "the finished realistic video, matching the input duration". Its internal grid is undocumented, so measure output frames. | [13][10][15][7] |
| Exported clips have ~0.5 s handles | **Correction:** 55 of the 62 `_handles.mp4` files have **6 frames (0.25 s)** each side. Only N24, N25, S43, S47–S50 have 12. `export_clips.py` says "6 or 12 frames each side". | local ffprobe |

---

## 2. The limits that shape prompts and segments

| Model (fal id) | Guide input | Output timing | Refs | Seed | Notes |
|---|---|---|---|---|---|
| Seedance 2.5 R2V `bytedance/seedance-2.5/reference-to-video` (also `/us/`) | `video_urls` ≤10, each 1.8–30.2 s, total ≤30.2 s, 24–60 fps, 300–6000 px [6]. BytePlus: edit-task source 4–30 s [2] | `task`: `reference` (duration auto or 4–30 s), `editing` (aspect and duration forced to auto, = input, up to 0.4 s shorter [2]), `extension` [6] | images ≤30, audio ≤10 (1.8–30.2 s); total files ≤50; addressed as `@Image1`, `@Video1`, `@Audio1` by upload order [6] | yes ("may still vary slightly") [6] | Photoreal faces in refs are refused through fal [17][18]. fal has no `role` field, so first/last-frame lock exists only in image-to-video [17]. Draft mode at 480p (non-US endpoint) [6]. `generate_audio` doesn't change the price [6]. |
| H3 Max 3d-to-video `minimax/h3-max/3d-to-video` | ≤15 s, ≤32 shots, public URL [7] | "matching the input duration" [7] | ≤8 images, used directly for every shot [7] | **none** [7] | Scene intent ≤2,000 chars [8]. "Exact geometry, camera paths, and motion are not guaranteed" [7]. Per-shot 5 s billing minimum [8]. |
| H3 Max R2V `minimax/h3-max/reference-to-video` | `reference_video_urls` 2–15 s each, total ≤15 s; ≤12 files [9] | `duration` 0.92–15 s, output up to ~0.7 s longer; optional exact **first**, middle and **end** frame images [9] | images, videos, audio as "Image 1 / Video 1 / Audio 1" [9] | yes [9] | The route for "restyle frame 0, then propagate" with a photoreal face. Guide fidelity as a motion reference is **unverified**. |
| LTX 2.3 render-to-real `fal-ai/ltx-2.3-quality/render-to-real` | `video_url` render; `num_frames` 9–481 on 8k+1; 720p up to ~6 s, 480p up to ~15 s [15] | frames = `num_frames` at `frames_per_second` [15] | `image_url` = photoreal first frame [15] | yes [15] | Built for this job: in-context LoRA trained on render↔photo pairs; `strong-v2` is "far better" on talking characters [10][15]. Cheap benchmark route. |
| H3 Max Recast `minimax/h3-max/recast` | source 5–30 s, no single shot over 15 s [11] | preserves "motion, gestures, camera, shot timing, and soundtrack" (aim) [11] | 1 photo per person, ≤4 [11] | yes | Optional identity-normalisation pass after restyle. **Unverified** for lip and timing fidelity. |

---

## 3. Prompt rules

### 3.1 Rules for every model (render → photoreal)

1. **The guide owns geometry and time; the prompt owns look and meaning.** "Describe the look, not the layout.
   Layout comes from the video" [13]. Repeating layout in words only helps where it disambiguates: left and
   right, what a proxy is, who holds what.
2. **Write screen directions in frame terms and forbid mirroring.** A practitioner had the bike flipped
   left-right eight times until the prompt led with "MIRRORING IS FORBIDDEN" and placed the wheels in screen
   terms [16]. For her mole: "below her left eye (on the right side of the image when she faces the lens)".
3. **State the intent the proxy can't carry.** "The camera follows the subject" was not conveyed by the previs
   alone: "the 'position' of the camera is inherited, but the 'intent' is not" [16].
4. **Give each reference one job and say what must not transfer** [5]: "@Image1 controls only her face. Do not
   copy @Image1's grey background, flat light or computer-rendered skin." Put the most important assets first
   [1]. Use 4–5 assets, not the cap: too many make "it difficult for the model to judge feature priorities" [1].
5. **Faces: one headshot plus one full-body image per character; no turnaround sheets.** "Multi-view assets …
   the model may easily identify them as multiple different subjects, which instead worsens the ID drift", and
   they cause "twins" [1]. Our `*_SHEET.jpg` files should not go to Seedance. Use `*_face_front.png` and a
   cropped `*_front.png`.
6. **Define each subject once with 2–3 stable features and reuse the same label** [1]. Multi-character: "Zhang
   San (corresponding to image 1) … Li Si (corresponding to image 2)", plus the anti-twin line [1].
7. **Cause before reaction; contacts as steps; ownership of props per hand; end state per shot** [5][17].
8. **Constraints that work as negatives:** "Keep it subtitle-free", "no logo", "no watermark" [1], "No BGM" [17].
   Otherwise prescribe staging instead of banning outcomes [17].
9. **One camera move per shot**; don't ask for push, pull and pan together [1]. Our guides already obey this.
10. **One style block, verbatim in every prompt of the film** [10]. Cross-shot consistency "lives here, nowhere
    else". Keep it in one file and paste it, never paraphrase.

### 3.2 What not to put in prompts (for this film)

- The old stylisation words: "stylized animated-feature look", "expressive painterly 3D faces", "soft skin",
  "plain untextured fabrics", "cartoon outlines". They pull toward the CG look. BytePlus notes that style
  follows the reference unless stated [1], and our references are CG.
- "Avoid: text" in N10 (the card must read). Generic "all signage illegible" is fine elsewhere.
- Full character bios or the whole shot-list paragraph: "Do not directly use the complete script as the
  prompt" [1].
- Exact-second timing as a substitute for the guide. Timing comes from `@Video1`. Seconds in the prompt only
  order events coarsely [5].
- Real people, productions or venues by name; a too-familiar composition tripped `ip_detected` [16]. **Inferred,
  not proven:** output moderation once refused a "film-noir" night/rain/desk-lamp take that passed when
  restyled to daylight [17]. Our film is full of night, rain and desk lamps, so budget re-rolls.
- "no camera move" or other bans for H3. Write "one continuous take" or "static camera" [13].
- References to `<Video 1>`-style tags in the fal H3 3d-to-video scene intent: no reference syntax is documented
  for the API (the playground says "Type # to reference inputs" [8a]). Use plain words or "Image 1"
  (**unverified**).

### 3.3 Seedance 2.5 template (edit task, fal `reference-to-video`)

Call shape: `task: "editing"`, `video_urls: [segment_guide.mp4]`, `image_urls: [face, body, scene_plate,
(wardrobe_headless)]`, optional `audio_urls`, `resolution: "720p"` for the pilot (1080p for finals), fixed
`seed`, `generate_audio: false`.

```
EDIT
Edit @Video1 into live-action footage: re-render every frame of @Video1 as a real [35 mm film] recording of real
people in a real [place]. Change only surfaces: skin, hair, fabric, materials, light and lens rendering. Keep
everything else in @Video1 exactly: every cut, every camera position, framing and move, every pose, hand and head
position, every mouth opening and closing, and the timing of every movement. Left and right exactly as in @Video1;
never mirror the image.

SUBJECTS (one line each; same label every time)
Define the [description of figure in @Video1] as [NAME]. [NAME]'s face follows @ImageA (face only); [NAME]'s
clothes and hair follow @ImageB. [2–3 stable features: age, face, hair, garment, identity mark in screen terms.]
Do not copy from @ImageA or @ImageB: their grey background, flat studio light, or computer-rendered skin and hair.

SCENE
[Place] as in @ImageC: [materials, colour, light]. Use @ImageC only for materials, colour and light; positions and
layout come from @Video1. [Wardrobe crop @ImageD controls only fabric and fit.]

SHOTS (in @Video1 order; one line per shot)
Shot 1: [size, lens feel, static/move]; [primary action, contacts, prop ownership]; [light state]; ends with [end state].
Shot 2: …

REAL-WORLD DETAIL
[pores, fine hair, fabric weave and folds, specular highlights, haze, depth of field, grain] — one sentence.

CONTINUITY AND CONSTRAINTS
Exactly [N] people in frame; no duplicated person; [props stay in named hands]. Keep it subtitle-free; no text,
no logo, no watermark; no background music.
```

Rules specific to this template:
- An edit prompt must contain an edit keyword ("edit the video", "replace", "modify") [2]. Address `@Video1`
  directly [1].
- If you don't use editing, the reference-task variant replaces the first block with: "Refer to @Video1 for
  camera movement, pacing, shot-size transitions, subject trajectory, blocking and cut points. Render the 3D
  figures in @Video1 as real people…" (the Seed blog pattern [4]). Set `duration` to `ceil(segment)` (≥4) and
  trim afterwards. Expect timing drift (§6.6).
- **Bisect references before a take:** send one reference plus one plate at 4 s and 480p. Refused inputs are not
  billed [17].

### 3.4 H3 Max 3d-to-video template (scene intent)

Call shape: `video_url: segment_guide.mp4` (24 fps, ≤15 s, hard cuts only), `reference_image_urls: [≤8;
use 3–5]`, `resolution: "768P"` for the pilot, "1080P" for finals. No seed: re-roll by resubmitting.

```
Live-action [genre] footage of [place, era, time]. [For each figure:] The figure [screen position/role] is [NAME],
[age, 2–3 face features, identity mark in screen terms, hair, garment] (Image [k] face, Image [m] clothes). [What
each non-human proxy is: "the thin vertical object at frame right with a sphere on top is a chrome stage
microphone on a stand".] [Action intent the geometry can't carry: singing at full voice, eyes open; mouth opens
and closes exactly as the figure's mouth does.] Light: [key, fill, rim, practicals, colour]. Look: [film stock,
lens, depth of field, real skin texture, grain]. [Shot count:] One continuous static shot. / [N] shots, cut where
the video cuts.
```

Rules: keep it under ~1,200 characters and write positives only [13]. Look plates must be photoreal stills of the
**same** set and character: never a clay or EEVEE frame [13][14], never a different room. One plate each for
character, environment and mood is the ComfyUI author's pattern [13].

### 3.5 Image-edit anchor-frame template (photoreal key still per scene/look)

Model choice on fal [10]:
- **Nano Banana Pro edit** (`fal-ai/nano-banana-pro/edit`): the default, with the best instruction-following on
  "image 1 is the only source of truth".
- **Seedream 5.0 Pro edit** (`bytedance/seedream/v5/pro/edit`): the strongest photoreal push. Always set an
  explicit `image_size`, and describe perspective in sentences.
- **FLUX.2 klein 9B edit**: for volume.
- Newer and **untested** in that pipeline: FLUX 3 edit-image (2026-10-01), GPT Image 2.5 edit (09-08),
  Seedream 5 flash edit (09-23), Qwen Image 3 edit (07-21) [12]. Include them in the bake-off and let the
  edge-PSNR score decide.

Inputs: image 1 = the guide frame (first frame if the anchor will be a first-frame lock; else mid); images 2–4 =
references. Make every input **16:9**, because "the edit model matches the MAJORITY aspect of its inputs" [10].
Pad portrait refs to 16:9 rather than letting them vote.

```
IMAGE 1 is the ONLY source of truth for geometry and composition. Reproduce it EXACTLY: same camera, same framing
and crop, every person and object at the same position, size and silhouette. Repaint surfaces only. Do not reframe,
recenter or zoom out.
IMAGES 2–N are reference only: [IMAGE 2 = her facial features; IMAGE 3 = her dress; IMAGE 4 = materials and light of
the place]. Ignore their composition, background, lighting and their computer-rendered style.
Spatial survey of IMAGE 1: [every element with its extent in % of frame width/height, what the frame edges cut,
which way people face and look, what must NOT appear].
[STYLE BLOCK — verbatim, identical in every prompt of the film]
[Subject descriptors — identical to the video prompts]
Self-check: overlaid at 50 % on IMAGE 1 there are no double edges on [heads, shoulders, hands, key props, door edges].
```

Process [10]:
1. Generate 20–40 candidates per anchor in batches of 4.
2. Score each by edge-PSNR against image 1 (~17 dB or more is good).
3. Review candidates beside the guide frame, with a 50 % blend underneath.
4. Fix small defects with an edit, not a re-roll.
5. When a shot keeps failing, sharpen the survey or fix the shot in Blender: "not prompt harder".

The style block for this film (one paragraph, pasted unchanged everywhere):

```
Live-action feature film, shot on 35 mm Kodak Vision3 500T with anamorphic-free spherical lenses, natural skin with
visible pores and fine facial hair, real fabric weave and folds, practical light sources only, gentle halation on
highlights, soft haze where light beams pass, shallow depth of field, fine film grain, 16:9, no text.
```

---

## 4. Worked examples

### 4.1 N16 — singing medium close-up (157.59–159.96 s, 57 frames)

Guide facts (from `N16_mid.png`):
- She faces the lens from slightly below, with a bun at the top (head top at y ≈ 20 %, eyes ≈ 36 %, open mouth
  ≈ 46 %, chin ≈ 52 %, face centred at x ≈ 50 %).
- Her right arm (frame left) reaches out to the left edge, palm up (x 0–10 %, y 85–100 %).
- A chrome microphone head is at x ≈ 80 %, y ≈ 25 %, with the boom running down to a vertical stand at
  x ≈ 90 % that reaches the bottom edge.
- Seated orchestra silhouettes sit across y ≈ 42–90 % (x 15–28 %, 62–75 %, 88–100 %) in front of red curtain
  folds.
- She looks slightly *above* the lens: the shot list says "looking straight out", but the render shows
  upward eyes, and the render wins.

**(a) Seedance 2.5, edit task.** N16 alone (57 frames + 2×6 pad = 2.87 s) is too short for an edit source (≥4 s
on BytePlus [2]). Pilot it as segment **P1 = N16 + N17** using the padded handle clips: 69 + 49 = 118 frames,
4.92 s, with the guide cut between frames 68 and 69. Production uses segment G22 (N14–N17, §6.4).

References, in this order:
- `@Image1` = `hy26_face_front.png` (CG, stylized; bisect first);
- `@Image2` = `hy26_front.png` cropped to the figure and padded to 16:9;
- `@Image3` = a face-free photoreal plate of the empty stage and hall (made with §3.5 from a Blender frame with
  her hidden);
- optional `@Image4` = a headless crop (collarbone down) of the approved photoreal N16 anchor.

```
Edit @Video1 into live-action footage: re-render every frame of @Video1 as a real 35 mm film recording of a real
singer on the stage of a real grand opera house in Buenos Aires. Change only surfaces: skin, hair, fabric,
materials, light and lens rendering. Keep everything else in @Video1 exactly: the one cut, both camera positions
and framings, her pose, the open right arm, every head movement, every mouth opening and closing, and the timing
of every movement. Left and right exactly as in @Video1; never mirror the image.

Define the woman in @Video1 as Hsiao-yun. Her face follows @Image1 (face only); her dress and swept-up hair follow
@Image2. She is a 26-year-old Taiwanese woman: round-oval face, large dark eyes with a slight downward tilt at the
outer corners, straight dark brows, a small dark mole just below her left eye (on the right side of the image when
she faces the lens), full lower lip, black hair swept up into a loose bun with a few strands at the temples, a plain
matte deep-red sleeveless fitted dress. Do not copy from @Image1 or @Image2 their grey background, flat studio light
or computer-rendered skin and hair.

The stage, red velvet curtain, gilt tiers and haze look like @Image3. Use @Image3 only for materials, colour and
light; positions and layout come from @Video1. @Image4 controls only the fabric and fit of the red dress.

Shot 1: low frontal medium close-up, static. She sings at full voice with her eyes open, looking just above the lens;
her right arm (frame left) stays open with the palm up; a chrome microphone on a stand at frame right, not touched.
Behind her, out of focus, seated tango musicians in dark silhouette in front of the red curtain. Warm gold key light
from front-high, cyan backlight rimming her hair and shoulders through haze, red glow from the curtain, catchlights
in both eyes.
Shot 2: extreme low angle from the glossy black stage floor at her feet, looking up; she keeps singing; the
microphone stand is a vertical line at the frame edge; her reflection in the floor doubles the gold beams; gilt
tiers above.

Real-world detail: visible pores and fine peach fuzz, natural teeth and tongue when her mouth opens, flyaway hairs
catching the cyan rim, matte crepe fabric with soft folds and seams, the chrome microphone reflecting the lights,
haze particles in the beams, shallow depth of field, fine film grain.

Exactly one person on the stage in front of the musicians; no duplicated person. Keep it subtitle-free; no text,
no logo, no watermark; no background music.
```

Variant B for the lip test, **unverified**: add `@Audio1` = the vocal-stem slices matching the padded guide, plus
the line "Her mouth opens and closes with the singing in @Audio1". This may flip the request out of editing (the
task is inferred from the prompt [2]). Run it only as a separate A/B.

**(b) H3 Max 3d-to-video.**
- Guide: `N16_handles.mp4` (2.87 s; billed as 5 s [8]).
- Refs:
  - Image 1: approved photoreal N16 anchor (§4.1c), the same set and framing;
  - Image 2: photoreal HY26 headshot;
  - Image 3: photoreal HY26 full body in the red dress;
  - Image 4: empty-hall plate.

```
Live-action concert footage on the stage of a grand Buenos Aires opera house at night. The figure is Hsiao-yun, a
26-year-old Taiwanese singer (Image 2 face, Image 3 dress, Image 1 the exact look of this shot): round-oval face,
large dark eyes slightly down-tilted, straight dark brows, a small mole below her left eye on the right side of the
image, black hair swept up loosely with strands at the temples, plain matte deep-red sleeveless dress. She sings at
full voice with her eyes open; her mouth opens and closes exactly as the figure's mouth does. The thin vertical
object at frame right with a sphere on top is a chrome stage microphone on a stand. The dark seated shapes behind
her are tango orchestra musicians in silhouette; the vertical stripes behind them are a red velvet curtain
(Image 4). Light: warm gold key from front-high, cyan backlight rimming hair and shoulders through haze, red glow
from the curtain, catchlights in her eyes. Look: 35 mm film, shallow depth of field, real skin texture and pores,
natural teeth, fine grain. One continuous static shot.
```

**(c) Anchor still (Nano Banana Pro edit).** Image 1 = `N16_mid.png`; image 2 = `hy26_face_front.png`; image 3 =
`hy26_front.png` (padded 16:9); image 4 = optional opera-house photo.

```
IMAGE 1 is the ONLY source of truth for geometry and composition. Reproduce it EXACTLY: same camera, same framing and
crop, the woman, the microphone and every musician at the same position, size and silhouette. Repaint surfaces only.
Do not reframe, recenter or zoom out.
IMAGE 2 gives only her facial features; IMAGE 3 gives only her dress and hairstyle; IMAGE 4 gives only materials and
light of an opera-house stage. Ignore their composition, background, lighting and computer-rendered style.
Spatial survey of IMAGE 1: a woman seen from the chest up, filmed from slightly below; the top of her hair bun at
20 % of frame height, eyes at 36 %, open singing mouth at 46 %, chin at 52 %, face centred at 50 % of the width;
the dress neckline and both shoulders span 38–68 % of the width at 65–100 % height; her right arm (frame left)
reaches out of frame at the left edge with an open upturned palm at 0–10 % width, 85–100 % height; a chrome
microphone head at 80 % width, 25 % height on a boom that bends down to a vertical stand at 90 % width running to
the bottom edge; behind her, out of focus, three seated musicians in dark silhouette at 15–28 %, 62–75 % and
88–100 % of the width between 42 % and 90 % height, against a red velvet curtain with vertical folds that fills the
background. She looks slightly above the lens. Nothing else is in the frame.
[STYLE BLOCK]
A 26-year-old Taiwanese woman, round-oval face, large dark eyes with a slight downward tilt at the outer corners,
straight dark brows, a small dark mole just below her left eye (right side of the image), full lower lip, black hair
swept up into a loose bun with strands at the temples, plain matte deep-red sleeveless fitted dress. Warm gold key
light from front-high, cyan rim light from behind through haze, red curtain glow, catchlights in both eyes.
Self-check: overlaid at 50 % on IMAGE 1 there are no double edges on her head, shoulders, arm, the microphone or the
musicians.
```

### 4.2 S02 — two-character wide through a door (5.57–11.05 s, 131 frames)

Guide facts (from `S02_first/mid/last.png`):
- Frame-in-frame: a dark door jamb at x ≈ 23–32 % with wall to its left, and the dark hallway/door filling
  x ≈ 70–100 %.
- An iron-grille window shows rain at x 37–60 %, y 15–50 %.
- Hsiao-yun sits at the desk **with her back to the lens**, low ponytail, at x ≈ 46–56 %, y 40–65 %. Workbook
  stacks are at the left of the desk and a cold white LED lamp at the right.
- First frame: the mother's out-of-focus grey sleeve enters diagonally from the upper right, and a white plate of
  cut apple wedges sits at the bottom (x 43–93 %, y 78–100 %).
- Mid: the mother stands at the desk, back to the lens, at x 40–52 %, hand on the girl's shoulder.
- Last: the mother turns and walks back toward the lens as a dark silhouette.
- Faces are never readable. This is the low-risk face-filter case and a good identity-free pilot.

**(a) Seedance 2.5, edit task.**
- Guide: `S02_handles.mp4` (143 frames, 5.96 s ≥ 4 s).
- Refs:
  - `@Image1` = `hy17_front.png` (uniform, cropped);
  - `@Image2` = `mother_front.png` (cropped);
  - `@Image3` = a face-free photoreal plate of the apartment room (anchor of S02 with both people removed);
  - `@Image4` = optional headless crop of the mother's apron and cardigan.
- Headshots are not needed: neither face is readable.

```
Edit @Video1 into live-action footage: re-render every frame of @Video1 as a real 35 mm film recording of a real
small, old Taipei apartment at night. Change only surfaces: skin, hair, fabric, materials, light and lens rendering.
Keep everything else in @Video1 exactly: the static camera and framing through the half-open door, both people's
positions, poses and steps, the hand on the shoulder, and the timing of every movement. Left and right exactly as in
@Video1; never mirror the image.

Define the seated girl at the desk in @Video1 as Hsiao-yun (17): long straight black hair in a low ponytail, a white
school blouse with the sleeves pushed up, a navy box-pleat skirt; her clothes follow @Image1. Define the woman who
enters from the foreground as Mrs. Lin, the mother: small, in her fifties, short permed black hair, a plain pale-blue
apron over a grey cardigan; her clothes follow @Image2. Do not copy from @Image1 or @Image2 their grey background,
flat studio light or computer-rendered skin and hair.

The room looks like @Image3: painted plaster walls, a dark wooden door frame, an iron-grille window with rain on the
glass, a worn wooden desk with stacks of workbooks, a white LED desk lamp. Use @Image3 only for materials, colour and
light; positions and layout come from @Video1. @Image4 controls only the fabric of the apron and cardigan.

Shot 1, one static take seen from the dark hallway through the half-open door: Hsiao-yun sits at the desk with her
back to us; her foot taps under the desk. Mrs. Lin's grey sleeve and a white plate of cut apple wedges pass close to
the lens from the right; she walks to the desk, sets the plate on top of the workbooks with her right hand, rests
the same hand on Hsiao-yun's shoulder once, then turns and walks back toward the lens and out of frame. The foot
stops tapping when the hand lands. The plate stays on the workbooks after she leaves.

Light: the cold white desk lamp is the only key; blue rain light through the window grille; the hallway foreground
stays dark. Real-world detail: fabric weave and creases, paper edges of the workbooks, wet glass, wood grain, dust in
the lamp light, natural film grain.

Exactly two people; no duplicated person; Hsiao-yun's face is never shown. Keep it subtitle-free; no text, no logo,
no watermark; no background music.
```

**(b) H3 Max 3d-to-video.**
- Guide: `S02_handles.mp4` (5.96 s).
- Refs:
  - Image 1: approved photoreal S02 anchor (first frame);
  - Image 2: the room plate without people;
  - Image 3: photoreal mother full body;
  - Image 4: photoreal HY17 full body (uniform).

```
Live-action drama footage of a small, old Taipei apartment at night, seen from a dark hallway through a half-open
door (Image 1 is the exact look of this shot, Image 2 the room). The seated figure at the desk is Hsiao-yun, a
17-year-old schoolgirl seen from behind: long black hair in a low ponytail, white school blouse with sleeves pushed
up, navy pleated skirt (Image 4). The figure who enters from the foreground is her mother, a small Taiwanese woman in
her fifties with short permed black hair, a pale-blue apron over a grey cardigan (Image 3). The round white object
the mother carries is a plate of cut apple wedges; she sets it on the workbooks, rests her hand on the girl's
shoulder once, and walks back out past the camera. Light: a cold white LED desk lamp as the only key, blue rain light
through an iron window grille, the hallway in darkness. Look: 35 mm film, natural skin and fabric texture, wet glass,
fine grain. One continuous static shot.
```

**(c) Anchor still.** Image 1 = `S02_first.png` (first frame: every key element is visible, including the plate
and sleeve [10]); image 2 = `hy17_front.png`; image 3 = `mother_front.png`; image 4 = optional apartment photo.

```
IMAGE 1 is the ONLY source of truth for geometry and composition. Reproduce it EXACTLY: same camera, same framing
and crop, the door edges, window, desk, girl, sleeve and plate at the same position, size and silhouette. Repaint
surfaces only. Do not reframe, recenter or zoom out.
IMAGE 2 gives only the girl's clothes and hair; IMAGE 3 gives only the mother's clothes; IMAGE 4 gives only
materials of an old Taipei apartment. Ignore their composition, background, lighting and computer-rendered style.
Spatial survey of IMAGE 1: seen from a dark hallway through a half-open door. A dark vertical door jamb at 23–32 % of
the width with a grey wall to its left; everything from 70 % to the right edge is dark hallway and door. Through the
door: an iron-grille window with rain at 37–60 % width, 15–50 % height; below it a wooden desk at 35–62 % width,
48–60 % height with stacked workbooks at its left end and a white LED lamp at its right. A schoolgirl sits at the desk
with her back to the camera at 46–56 % width, 40–65 % height; her face is not visible. In the foreground, out of
focus: a grey cardigan sleeve enters diagonally from the top right corner down to 55 % width, 80 % height, and a white
plate of cut red and green apple wedges fills the bottom edge at 43–93 % width, 78–100 % height. Nothing else.
[STYLE BLOCK]
Cold white desk-lamp key light, blue rain light through the window grille, the hallway foreground in near darkness.
Self-check: overlaid at 50 % on IMAGE 1 there are no double edges on the door jamb, window grille, desk, the girl,
the sleeve or the plate.
```

---

## 5. Identity and look consistency across 62 separate takes

**Reference kit per look.** Looks: HY17 uniform, HY17club, HY20, HY23, HY26, Hai, mother, father.
- **Stylized set (Seedance via fal):**
  - `*_face_front.png` cropped to the head, neutral expression, no shoulders or background ("headshot …
    retaining only the face; no expression is best" [1]);
  - `*_front.png` cropped tight to the figure (the current full-body images show a tiny figure in a big grey
    frame).
  - Bisect each face alone first [17].
- **Photoreal set (H3, LTX and QA):** approved anchor headshot and full body per look, made with §3.5 and kept as
  the ArcFace targets.
- **Scene plates:** per set and light state, made face-free (the people removed, or a Blender frame with
  characters hidden, then restyled). They pass any filter, and "the face-free scene plate is the
  highest-leverage control we have" [17].

**Order of approval.** The anchor sequence follows the README (N16 first, then S11 Hai, then S07 Taipei night).
Derive the other ages from the approved HY26 photoreal face with image edits ("the same woman nine years
younger…", same mole), then check that each age's AuraFace cosine against HY26 stays in the same-person range
(§9). Keep the mole, brows and eye shape as the invariant triad in every prompt.

**Per segment:**
- Same verbatim style block.
- Same reference files in the same order: reference numbering is by upload order, and "the right description
  attached to the wrong reference number is still wrong" [5].
- Same seed per scene where the model has one (Seedance, H3 R2V, LTX). Seeds don't fully reproduce [6], so they
  reduce variance rather than lock it.

**CG and stylized-face leaks.** Say what must not transfer from each CG reference (rule 3.1-4). Prefer stylized
refs only for *face shape*, and carry realism in the scene plate and the style block. Detect leaks with the
"closer to CG ref than to photoreal anchor" test (§9). If Seedance faces keep leaking CG, move those shots to
H3/LTX with photoreal anchors.

**Multi-character shots** (S02, S03, S04, S09, S10, S14, S16, S17, N04, N05, N09, N10, S44, S46, S47):
- one label per person, bound to its image;
- the anti-twin sentence;
- never more than 4 people in references [1];
- screen-position binding ("the seated girl", "the woman entering from the right").

Mother and daughter resemblance invites face blending, so give them non-overlapping descriptors (age,
hairstyle, garment colour).

**In-shot look swaps** (N12 green dress → HY20 behind a pillar; N13 HY20 → HY23 behind an umbrella):
- bind both looks;
- state when she is fully hidden and that the change happens only while hidden;
- repeat the few invariant features on emergence (fal's occlusion rule [5]).

The README rule "don't let the model blend two looks into one" is the acceptance test.

**Identity normalisation (optional, unverified).** If a whole scene comes back with drifting faces, H3 Max Recast
replaces the people in a 5–30 s clip with people from up to four photos while aiming to keep "motion, gestures,
camera, shot timing" [11]. Pilot it on one segment and run mouth and timing QA before trusting it.

---

## 6. Segmentation

### 6.1 Principles

- **Group consecutive shots of one scene and light state into one request when the model's minimum demands it,
  or when it helps continuity.** Seedance claims identity holds across internal cuts within a take [4][5a], and
  one long take beat blocks "whenever continuity matters" [17].
- **Never group across a look change you need to keep separate**, except the designed in-shot swaps (N11–N13).
  Never group across the match cut (N13 | N14).
- **Pad every shot inside the segment with its own handles** (padded concatenation). The model's cut can then
  land anywhere in the pad, and any blur the model carries over at a cut also falls in pad frames. Cut each shot
  back from its core frames afterwards.
- **Fix length problems in Blender first** [10]. The animation already runs through `t0−0.5 … t1+0.5` (project
  rule), so re-exporting **12-frame handles for all shots** costs about 744 extra frames (~37 min at ~20
  frames/min) and gives 0.5 s pads that cover Seedance's ≤0.4 s shortfall [2].

### 6.2 Algorithm

```
inputs:
  shots[]: id, song_t0, song_t1, core_frames, handle_head, handle_tail (frames), location, light_state,
           looks[] (with in-shot swap frames), characters[], sing (none|hum|soft|full|falter), has_text,
           transition_in (cut|flash|whip|zoom|dissolve|match_cut), face_px (face height in px when acting)
  model: {min_in_s, max_in_s, soft_max_s, max_shots, grid(n)->bool or None, bill_min_per_shot_s,
          accepts_photoreal_face_refs, has_seed, out_shortfall_s}
  e.g. SEEDANCE_EDIT = {4.0, 30.0, 10.0, ∞, None, –, False, True, 0.4}
       H3_3D        = {≈1.0?, 15.0, 15.0, 32, None (hosted), 5.0, True, False, 0}
       LTX_R2R_720  = {0.38, ~6.0, 6.0, 1, 8k+1, –, True, True, 0}

1. route each shot (needs a pilot; default rules):
   - photoreal face readable (face_px ≥ 1/8 frame h) AND identity must match anchors  → H3_3D or LTX (anchor route)
   - otherwise                                                                           → SEEDANCE_EDIT
   - has_text                                                                            → same as neighbours, plus TEXT_COMP post step
2. scene_key(shot) = (location, light_state, frozenset(looks)); the designed swap run N11–N13 gets its own key.
3. greedy walk in film order, per route:
     open segment g; add shot s while
        scene_key(s) == scene_key(g.last) and route(s) == route(g)
        and s.transition_in != match_cut
        and padded_len(g + s) <= model.max_in_s and shots(g + s) <= model.max_shots
        and (padded_len(g) < model.min_in_s or padded_len(g + s) <= model.soft_max_s)
   where padded_len = Σ(core + head + tail) / 24.
4. repair undersized segments (padded_len < min_in_s):
     a. merge with an adjacent segment of the same key if the result <= max_in_s;
     b. else re-render longer handles in Blender (≤12 frames each side keeps real motion);
     c. else switch route for that segment (H3_3D or LTX have no 4 s floor);
     d. last resort: hold-frame pad at the tail (freeze), flagged pad_source = "freeze", trimmed afterwards.
5. frame grid: if model.grid: extend the tail pad to the next valid length (17k+5 local H3; 8k+1 LTX).
6. emit the segment guide = concat(shot_handles for shots in g), hard cuts, 24 fps CFR, all-intra or high bitrate;
   record for every shot its core range [a_k, b_k] inside the guide and every expected cut frame.
7. emit the prompt from the per-model template (§3) with one SHOT line per shot, the refs bound in fixed order,
   the scene seed.
8. after generation, per take (§6.6): count frames, detect cuts, align, cut back, QA (§9), select.
```

### 6.3 Segment-plan data (fields to carry in the skill's `restyle/plans/<model>.json` ledger)

```json
{
  "plan_version": 1,
  "film": {"fps": 24, "width": 1920, "height": 1080, "audio_master": "work/master.wav",
           "vocal_stem": "work/vocals.wav", "style_block_file": "restyle/prompts/STYLE_BLOCK.txt"},
  "models": {
    "seedance25_edit": {"endpoint": "bytedance/seedance-2.5/reference-to-video", "task": "editing",
      "min_in_s": 4.0, "max_in_s": 30.0, "soft_max_s": 10.0, "out_shortfall_s": 0.4, "grid": null,
      "accepts_photoreal_face_refs": false, "seed": true},
    "h3max_3d": {"endpoint": "minimax/h3-max/3d-to-video", "max_in_s": 15.0, "max_shots": 32,
      "bill_min_per_shot_s": 5.0, "max_refs": 8, "seed": false}
  },
  "references": {
    "hy26_face_stylized": {"path": "deliverables/character_refs/hy26_face_front.png", "kind": "identity_head",
      "look": "hy26", "photoreal_face": false, "filter_test": "pass|fail|untested", "sha256": "…"},
    "grand_plate_empty":  {"path": "restyle/anchors/grand_empty_v3.png", "kind": "scene_plate",
      "photoreal_face": false, "approved": true},
    "hy26_anchor_N16":    {"path": "restyle/anchors/N16_mid_pick.png", "kind": "look_plate",
      "photoreal_face": true, "edge_psnr_db": 17.8, "approved": true}
  },
  "segments": [{
    "seg_id": "P1", "route": "seedance25_edit", "scene_key": ["grand", "night_BA", ["hy26"]],
    "shots": [
      {"id": "N16", "song_t0": 157.59, "song_t1": 159.96, "src": "ai_shots/N16/N16_handles.mp4",
       "core_frames": 57, "guide_in": 0, "core_a": 6, "core_b": 62, "guide_out": 68,
       "sing": "full", "looks": [{"look": "hy26", "from": 0, "to": 68}], "face_px": 380},
      {"id": "N17", "song_t0": 159.96, "song_t1": 161.50, "src": "ai_shots/N17/N17_handles.mp4",
       "core_frames": 37, "guide_in": 69, "core_a": 75, "core_b": 111, "guide_out": 117, "sing": "full"}
    ],
    "pad_source": "handles", "guide": {"path": "restyle/guides/P1.mp4", "frames": 118, "fps": 24,
      "duration_s": 4.917, "sha256": "…"},
    "expected_cuts": [69],
    "refs": [{"slot": "@Image1", "ref": "hy26_face_stylized", "role": "face only",
              "do_not_copy": ["background", "studio light", "CG skin"]},
             {"slot": "@Image2", "ref": "hy26_body_stylized", "role": "dress and hair"},
             {"slot": "@Image3", "ref": "grand_plate_empty", "role": "materials, colour, light"}],
    "audio_ref": null,
    "prompt_file": "restyle/prompts/P1_seedance.txt", "seed": 4242, "resolution": "720p",
    "generate_audio": false,
    "continuity": {"prev": "G21", "next": "G23", "match_cut_with": null, "shared_plate": "grand_plate_empty"},
    "post": {"lipsync": {"model": "fal-ai/sync-lipsync/v3", "audio": "work/vocals.wav",
                         "slices": {"N16": [157.59, 159.96], "N17": [159.96, 161.50]}},
             "text_comp": null, "upscale": "1080p", "grade_ref": "restyle/anchors/N16_mid_pick.png"},
    "takes": [{"take": 1, "request_id": "…", "seed": 4242, "out": "restyle/takes/P1_t1.mp4",
               "out_frames": 113, "cuts_found": [66], "shot_offsets": {"N16": -3, "N17": -3},
               "qa": {"edge_psnr_med": 16.4, "sil_iou_med": 0.88, "motion_lag": 0, "id_cos_med": 0.47,
                      "flicker_ratio": 1.12, "mouth_r": 0.41}, "verdict": "lipsync-needed"}],
    "selected_take": 1
  }]
}
```

### 6.4 Proposed grouping for the Seedance-edit route (computed from SHOTLIST.json and the real handle counts)

Grouping rule: same location and light state, ≥4 s padded, soft cap 10 s (hard 15 s). N11–N13 form one designed
swap segment. "With handles" uses today's 6/12-frame pads, which are present in all segments.

| Seg | Shots | Scene | Core s | With handles s | Short of 4 s | Singing | Notes |
|---|---|---|---|---|---|---|---|
| G01 | S01 | street, night rain | 5.58 | 6.08 | – | – | |
| G02 | S02–S04 | apartment, night | 10.33 | 10.83 | – | – | over soft cap, accepted (S04 alone is 2.42 s) |
| G03 | S05 | cram school, night | 2.92 | 3.42 | **0.58** | – | 12-frame re-export → 3.92 s, still short: route to H3/LTX, or freeze 2 frames |
| G04 | S06 | street, night rain | 3.67 | 4.17 | – | – | only 0.17 s spare: re-export 12-frame handles |
| G05 | S07–S08 | apartment, night | 7.75 | 8.25 | – | S07 hum | |
| G06 | S09 | apartment, night | 5.00 | 5.50 | – | S09 hum | |
| G07 | S10–S11 | underpass, night | 9.88 | 10.38 | – | S10 | |
| G08 | S12–S14 | underpass, night | 9.21 | 9.71 | – | S12, S13 | |
| G09 | S15–S16 | apartment, night | 8.62 | 9.12 | – | – | |
| G10 | S17–S18 | apartment, night | 8.46 | 8.96 | – | – | |
| G11 | S19 | street, night rain | 2.96 | 3.46 | **0.54** | – | same remedy as G03 |
| G12 | S20–S21 | livehouse | 7.83 | 8.33 | – | – | |
| G13 | S22–S23 | livehouse | 7.88 | 8.38 | – | S23 | |
| G14 | S24–S25 | livehouse | 9.33 | 9.83 | – | S25 | |
| G15 | S26–S27 | livehouse | 9.62 | 10.12 | – | S26, S27 | |
| G16 | S28–S29 | livehouse | 8.96 | 9.46 | – | S28, S29 | |
| G17 | N01–N02 | livehouse | 4.83 | 5.33 | – | – | |
| G18 | N03–N04 | street, night rain | 9.17 | 9.67 | – | – | |
| G19 | N05–N07 | street, night rain | 8.12 | 8.62 | – | – | |
| G20 | N08–N10 | street, night rain | 5.96 | 6.46 | – | – | N10 text slip → §8 |
| G21 | N11–N13 | street, night → morning → evening | 6.04 | 6.54 | – | – | designed look swaps; match cut **out** |
| G22 | N14–N17 | grand stage | 9.38 | 9.88 | – | N16, N17 | match cut **in** |
| G23 | N18–N22 | grand stage | 9.62 | 10.12 | – | N18, N19, N21, N22 | 5 shots of ~1.5–3 s |
| G24 | N23–N25 | grand stage | 6.88 | 7.62 | – | N23–N25 | |
| G25 | S43–S44 | apartment, morning | 9.00 | 9.75 | – | S43 | |
| G26 | S45 | grand stage | 4.33 | 4.83 | – | S45 | |
| G27 | S46–S47 | apartment, morning | 7.50 | 8.25 | – | – | |
| G28 | S48 | street, morning | 3.75 | 4.75 | – | – | |
| G29 | S49 | grand stage | 3.50 | 4.50 | – | S49 hum | |
| G30 | S50 | street, morning | 8.67 | 9.67 | – | – | |

30 requests instead of 62. The nine shots under 1.8 s (N01, N15, N17, N20–N24 and N09 at 1.49 s) never travel
alone. For the H3 route, segmenting is only bookkeeping: each shot costs at least 5 s either way [8].

### 6.5 Shots too short or too long

- **Seedance edit:** a source under 4 s is outside the BytePlus contract [2]. Use the repair order in §6.2 step 4.
  The *reference* task accepts a 1.8 s guide [6] but returns an integer 4–30 s, so the timing has to be re-found
  by alignment. Avoid it for singing shots.
- **H3 3d-to-video:** no documented minimum per shot (**unverified** below ~1 s). Our shortest is 1.46 s.
- **H3 R2V:** a reference video must be at least 2 s [9]. N23 plus 6-frame pads is 1.96 s, so it needs the
  12-frame re-export.
- **LTX render-to-real:** round up to 8k+1 (e.g. 35 → 41 frames by tail pad). 720p is capped at ~6 s [15], so
  S10 (7.36 s), N03 (6.81 s) and S50 (8.66 s) need 480p or a two-part split with an overlap of 12 or more frames.
- **No shot exceeds 15 s**, so no hard splits are needed.

### 6.6 Measuring drift and cutting back to exact frames

1. **Decode by frame, not by time:** `ffmpeg -i take.mp4 -vsync 0 f_%05d.png`. Record `out_frames` and fps.
   Seedance returns 24 fps per a dated log [17]; verify with ffprobe.
2. **Find the cuts:** `scenedetect -i take.mp4 detect-adaptive list-scenes` (installed), or ffmpeg `scdet`.
   Match each found cut to the nearest expected one within ±4 frames.
3. **Align per shot:**
   - Build per-frame descriptors on both guide and output: 256-px Canny edge maps; DINOv2 features for robustness.
   - Compute a similarity matrix S[i,j] and run DTW constrained to a ±12-frame band.
   - Report the shot's constant offset (median of j−i over its core) and its slope (speed change).
   - Cross-check with motion energy: the mean DIS optical-flow magnitude inside the person mask, per frame.
     Normalised cross-correlation of the guide and output curves gives the lag.
4. **Correct:**
   - Constant offset → shift the trim window inside the pads.
   - Slope ≠ 1 → the take failed timing. Only as an explicit, reported exception, and never for singing shots,
     resample along the DTW path. This matches the `render-to-real` skill rule: drift over 2 frames fails, and
     `--retime` is explicit.
   - Missing frames (Seedance shortfall) → find them through the DTW path and make sure they fall in pads.
5. **Write two files per shot** at 24 fps CFR: `Sxx_restyled.mp4` with exactly `core_frames` frames, and
   `Sxx_restyled_handles.mp4`. `reassemble_ai.py` takes the *first* n frames of `_restyled` and holds the last
   frame if short, so the file must be core-exact. The handles copy feeds `blender/tools/assemble.py`'s
   flash/whip/zoom/dissolve transitions (4–6-frame overlaps).

### 6.7 The match cut N13 → N14 and segment boundaries

- N13 and N14 sit in different segments (G21, G22) and different sets. The match lives in the guides: same
  screen position and silhouette height.
- The turn hides her face across the cut, so N13's restyled **last frame is face-free**. It can go to G22 as a
  Seedance reference ("@ImageK fixes only her silhouette, hair height and the turn; not the place or the
  dress").
- QA: person-mask IoU between N13's last core frame and N14's first core frame should be ≥0.75, against the
  guides' own IoU as baseline. Also check that her head height on screen is within 2 % of the frame height.
- Same-scene neighbours (e.g. G22 → G23) share the scene plate, the style block, the seed and the identity
  refs. Before grading, match colour per scene to its anchor still: a per-channel histogram or a Reinhard
  transfer, judged on the overlap pads.

---

## 7. Singing and lip sync

**What restyle keeps.** No primary source shows frame-exact mouth preservation for any of these models:
- Seedance editing promises only that "parts not mentioned remain unchanged" [1].
- H3 says motion is "not guaranteed" [7]. A local H3 clay test found "large motions followed, poses and timing
  drift" and an added turn [19].
- LTX's newest adapter is "far better" on talking characters [10][15]: better, not exact.

Treat the guide's mouth animation as a hint, measure it (§9), and plan a lip-sync pass.

**Seedance audio references.** BytePlus/fal marketing shows four performers that "lip-sync to the track supplied
as an audio reference" [5a]. That is a *reference-to-video* generation, not an edit of our guide, and its frame
accuracy is **unverified**. Use it only as A/B variant B (§4.1a).

**Recommended chain per singing shot** (S07, S09, S10, S12, S13, S23, S25–S29, N16–N19, N21–N25, S43, S45, S49):
1. Restyle (any route), then cut back to frame-exact `Sxx_restyled.mp4` (§6.6). Run the mouth check (§9). Steps
   2–6 apply only to shots that fail it and whose mouth is readable.
2. Upscale to 1080p if the take came back at 720p. sync.so recommends 1080p input [22], and sync-3 returns
   up to 4K faces [21].
3. Audio: slice `work/vocals.wav` (the isolated stem) to the shot's song times: `ffmpeg -ss t0 -to t1`, same
   length as the video. Use `sync_mode: "cut_off"` [20][22].
4. Model:
   - **sync-3** (`fal-ai/sync-lipsync/v3`, $8/min on fal [20]): handles close-ups, profiles, extreme angles,
     and auto-detects occlusions such as hands and mics [21]. Use it for every shot whose face is ≥1/8 of
     frame height.
   - lipsync-2-pro (`fal-ai/sync-lipsync/v2/pro`, $5/min [20]) for medium shots.
   - Skip wides where the mouth is under ~20 px.
   - Cheaper fallbacks to A/B:
     - VEED lipsync v2: $0.07/s.
     - HeyGen v3 lipsync precision: $0.10/s; it has `enable_dynamic_duration` on by default, so set it to
       false to keep length.
     - LatentSync: $0.20 flat up to 40 s.
     - Kling lipsync: video 2–10 s, 720–1920 px.

     All from [20].
   - H3 Max lip-sync image-to-video needs ≥5 s of audio and animates a still, so it discards our motion [20].
5. Composite (optional): if sync-3 shifts colour outside the mouth, paste only a feathered lower-face mask
   (from face landmarks) back onto the restyled plate. sync.so: export SDR BT.709 with explicit tags,
   yuv444p [22].
6. QA:
   - Mouth-aperture series of the result vs the vocal RMS envelope (`work/vocal_env.npz`) and vs the guide.
   - Lag ≤1 frame.
   - Wordless vocalise is mostly sustained vowels, so check that the mouth *opens wide enough* on held notes,
     not just that it moves.

Multi-face shots (none sing with another face in frame) would need sync-3's `active_speaker_detection` [20].

---

## 8. The N10 text slip ("NEVER GIVE UP")

Video models still garble text. A production team's standing rule is "text rendering is broken, so composite
every word" [17]. BytePlus supports generated text only for "common characters" in slogans and subtitles [1], not
faded handwriting under occluding hands.

1. **In Blender** (no lib change; a shot-level variant), render N10 twice plus passes:
   - (a) the card *without* text, for the restyle guide;
   - (b) the text layer alone with alpha (from `textures/make_postcard_back.py`, which writes "NEVER" / "GIVE UP"
     in Hannotate);
   - (c) a holdout matte of the card's visible area (hands occlude it);
   - (d) the four card-corner screen positions per frame, the exact 2D track.
2. **Restyle the textless guide** with the rest of G20. Prompt the card as "a plain cream postcard back, wet, with
   water beads".
3. **Composite:**
   - Corner-pin (b) with the Blender track (d).
   - Refine per frame with an ECC/homography fit between the guide card region and the restyled card region,
     because the restyle can drift a few pixels.
   - Multiply-blend at the faded blue level, then match blur and grain, and lay the water beads over the ink.
   - Matte with (c), refined by a segmentation of the restyled hands.
4. **QA:**
   - Rectify the card per frame (inverse homography) and OCR it: `tesseract … --psm 6` with eng, plus Apple
     Vision via `ocrmac` as a second reader.
   - Expect "NEVER" and "GIVE UP" on ≥90 % of frames where the card is ≥80 % visible.
   - Normalised cross-correlation of the rectified ink against the clean text layer should be ≥0.8 (proposed).
5. Fallback if the restyled hands drift too far: keep the original card pixels and comp the restyled hands
   over them (the README's mask option).

---

## 9. Automatic QA on a Mac

Set up a separate env so the WhisperX torch pin in `.venv-mv` is never touched: `~/.venvs/restyle-qa` with
`opencv-python-headless`, `onnxruntime` (CoreML EP), `scikit-image`, `mediapipe`, `transformers`, `torch` (MPS)
and `ocrmac`. Already present: ffmpeg-full, `scenedetect` (uv tool), tesseract with 162 languages including eng,
and torch 2.8 with MPS in `.venv-mv` (read-only use). Whether `mediapipe` has wheels for this macOS/Python is
**unverified**: try it, else use OpenCV's YuNet/FaceMesh ONNX.

| Check | How (per shot, core frames) | Threshold | Basis |
|---|---|---|---|
| Structure (anchors) | Canny or ffmpeg `edgedetect` on both, PSNR | **≥17 dB good** | fal pipeline [10] |
| Structure (video) | same per frame; median and 10th percentile | median ≥16, p10 ≥14 dB | proposed: calibrate on pilot |
| Silhouette | person mask (BiRefNet/YOLO-seg/MediaPipe) IoU, guide vs output | median ≥0.85, p10 ≥0.75 | proposed |
| Motion agreement | DIS optical flow; Pearson r of motion-energy curves; cosine of flow vectors in moving pixels | r ≥0.9, flow cos ≥0.8 | proposed |
| Timing | frame count after cut-back = core; cut found within ±1 frame; NCC lag of motion curves | exact; ±1; lag 0 (±1) | proposed (project needs frame-exact cuts) |
| Identity | AuraFace (`fal/AuraFace-v1`, glintr100 ONNX + SCRFD, **Apache-2.0** [24]) cosine of the largest face vs the approved photoreal anchor of that look | ≥0.45 pass, 0.35–0.45 review, <0.35 fail | InsightFace: same-person thresholds "land in the 0.30–0.45 cosine range at FMR 1e-4 to 1e-5 … always recompute" [23]. Don't ship InsightFace's own `buffalo_l` packs in a commercial pipeline: "non-commercial research only" [25]. |
| Identity stability | std of per-frame cosine; cross-shot median per look | std ≤0.05; cross-shot spread ≤0.08 | proposed |
| CG / stylized-face leak | cos(out, photoreal anchor) − cos(out, CG ref); CLIP zero-shot "a photograph" vs "a 3D render" | ≥+0.05; P(photo) ≥0.7 | proposed |
| Flicker | VBench temporal flickering: "static frames … mean absolute difference across frames" [26], on a static-background mask; ratio output/guide | ≤1.3 | metric [26]; threshold proposed |
| Subject consistency | DINOv2 feature cosine of each frame to frame 0 and to the previous frame (VBench uses DINO [26]) | ≥0.90 | proposed |
| Mouth | inner-lip distance / face height per frame; r vs guide aperture and vs vocal RMS (`work/vocal_env.npz`) | r ≥0.6 before lip-sync, ≥0.75 after; lag ≤1 frame | proposed |
| Text (N10) | OCR on the rectified card; NCC vs the clean layer | exact words on ≥90 % visible frames; NCC ≥0.8 | proposed |
| Match cut | IoU of the last N13 mask and the first N14 mask vs the guides' IoU | ≥0.75 and within 0.05 of the guide | proposed |

Also log, per take: the moderation outcome (input refusals are unbilled, output refusals are not [17]), seed,
cost and wall time. A practitioner kept 6 of 22 Seedance takes, mostly because the spec changed mid-run [16];
budget about 3–4 takes per segment.

---

## 10. Pilot: the smallest runs that decide the routes

All steps follow the user's approval of spend. They are listed here so the plan is ready.

1. **Filter bisect (unbilled if refused [17]):** Seedance 480p, 4 s, reference task, run separately with (a)
   `hy26_face_front.png` plus a plate, (b) `N16_handles.mp4`, (c) `S02_handles.mp4`. This tells whether our MPFB
   faces count as "photoreal".
2. **Anchors:** N16_mid and S02_first, 20–40 candidates each across Nano Banana Pro edit and Seedream 5.0 Pro
   edit. Pick by edge-PSNR and a human look.
3. **P1 = N16+N17** (4.92 s padded) and **S02** (5.96 s), three routes each:
   - Seedance editing at 720p, two seeds;
   - H3 3d-to-video at 768p with photoreal plates;
   - LTX render-to-real `strong-v2` at 720p with the photoreal anchor as `image_url` and frames 8k+1.

   Run the §9 battery on all of them.
4. **Lip test on N16:** sync-3 vs lipsync-2-pro on the best P1 take, using the vocal stem slice.
5. **N10 comp test** on the G20 take.
6. Decide the route per scene: faces readable and identity-critical vs wides and backs. Then lock the style block
   and the seeds.

---

## 11. Open questions and unverified items

- Whether fal's `task: "editing"` accepts sources under 4 s (fal says 1.8 s for video refs [6]; BytePlus says
  4 s for edits [2]). Also which end loses frames when the output is shorter.
- Whether Seedance editing keeps internal cuts at the source frames in a multi-shot guide.
- Whether H3 3d-to-video returns exactly the input frame count, keeps cut frames, has a per-shot floor below 1 s,
  and resolves "Image 1" in the scene intent.
- Whether MPFB CG faces pass the Seedance filter (bisect, §10.1).
- The "3–10 s drift less" rule, the banned clay phrases, and the "reference room overrode the guide room" test:
  no primary source found.
- Recast as an identity pass, and `@Audio` lip steering in Seedance: untested for frame accuracy.
- Draft mode (480p preview, then 1080p "complete") with the editing task: not documented.

## 12. Project files to fix before writing the final prompts

- `story/SHOTLIST.json` N10 `camera.notes` still says "four English words … two lines (GIVE IT / YOUR ALL)". The
  card and the action say **NEVER GIVE UP** (three words: "NEVER" / "GIVE UP"). `ai_shots/N10/prompt.txt` says "four
  faded … words NEVER GIVE UP" and also "Avoid: text".
- Every `prompt.txt` carries the retired "stylized animated-feature look … painterly 3D faces … soft skin … plain
  untextured fabrics" block. Replace it with the photoreal style block (§3.5) when regenerating prompts.
- `hy*_front.png` full-body refs show a small figure in a large grey frame. Crop them to the figure before using
  them as references.
- N16's render shows her looking slightly above the lens, while the shot list says "looking straight out". The
  prompts above follow the render.

---

## 12b. What this changes in the `render-to-real` skill (`~/.claude/skills/render-to-real`, built 2026-10-04)

The skill's `models/h3-max-3d2v.json` is marked "DRAFT … replace from the 2026-10-04 survey". Points that bear
on its rules:

1. **The reference lint has to depend on the model.**
   - Today `prompts.py` blocks CG identity refs everywhere ("approve photoreal refs from lookdev first").
   - That rule is right for H3, LTX and Recast.
   - Through fal, Seedance refuses *photoreal* faces [17][18]: approved photoreal headshots would be rejected
     at input. A Seedance profile should instead block photoreal faces and allow only:
     - face-free plates;
     - headless wardrobe crops;
     - stylized faces that passed a filter bisect (§10.1).
   - Keep "never send CG faces" for every profile that accepts real faces.
2. **Seedance editing timing vs `conform.py`.**
   - `conform.py` allows ±2 frames at the tail.
   - Seedance editing may return up to 0.4 s (≈10 frames) less [2].
   - The Seedance profile needs a tail roll or hold of at least 10 frames plus alignment (§6.6). Otherwise every
     short take would FAIL even when the core shots are intact.
3. **Isolated shots and the 4 s floor.**
   - `segment.py` isolates text and transformation shots. On Seedance editing:
     - N10 alone is 2.53 s + 0.5 s roll = 3.03 s, so it needs about 1 s of hold.
     - N12 and N13 alone are about 2.5 s each.
   - Either accept long holds (trimmed) or route those shots to H3/LTX. Both have no 4 s floor.
4. **H3 profile numbers to check:**
   - `input.min_s: 2.0` has no fal source. The 3d-to-video docs give no minimum, only "5 second minimum
     each" for billing [8].
   - `frame_grid: null` is right for the hosted endpoint (17k+5 applies to local ComfyUI [13]).
   - Pricing differs between the model page ($0.05/0.08/0.16 per s, 5 s minimum, plus tokens [7]) and the
     landing FAQ (first 5 s $0.75/0.90/1.30, $0.10 per generated reference image [8]). Left to the pricing
     survey.
5. **QA.** `qa.py` uses edge NCC (mean ≥0.55) and motion r ≥0.6. §9 adds:
   - identity: AuraFace, Apache-2.0;
   - a CG-leak score;
   - mouth-aperture correlation for the lip-sync gate;
   - match-cut IoU.

   Calibrate both sets on the first real takes, as `qa.md` already says.
6. **Singing.** The skill runs lip sync "only if mouth motion does not survive". That fits §7: gate by the mouth
   check. Use sync-3 for readable close-ups and the vocal stem `work/vocals.wav`, not the mix.

---

## 13. Sources (all read on 2026-10-04; times UTC)

| # | Source | Captured |
|---|---|---|
| 1 | BytePlus ModelArk, "Dreamina Seedance 2.0 series prompt guide" — https://docs.byteplus.com/en/docs/modelark/2222480 (redirects to …/seedance-2-0-prompt-guide) | 14:22 |
| 2 | BytePlus ModelArk, "Dreamina Seedance 2.5 tutorial" (task types, edit 4–30 s, output ≤0.4 s shorter, input limits; updated 2026-09-28) — https://docs.byteplus.com/en/docs/modelark/seedance-2-5 | 14:23 |
| 3 | BytePlus ModelArk, "Create portrait videos with Dreamina Seedance models" (no real-face references; trusted outputs only on ModelArk) — https://docs.byteplus.com/en/docs/modelark/seedance-portrait-asset-guide | 14:24 |
| 4 | ByteDance Seed, "One-take Creation, Flexible Referencing: Introducing Seedance 2.5" (2026-07-31; clay-render R2V prompts) — https://seed.bytedance.com/en/blog/one-take-creation-flexible-referencing-introducing-seedance-2-5 | 14:22 |
| 5 | fal Learn, "Seedance 2.5 Prompting Guide + Real Examples" (Ilker, 2026-08-07) — https://fal.ai/learn/devs/seedance-2-5-prompting-guide | 14:25 |
| 5a | fal, Seedance 2.5 landing page (3D layout references, timestamps, multi-shot; updated 2026-08-12) — https://fal.ai/seedance-2.5 | 14:19 |
| 6 | fal llms.txt, `bytedance/seedance-2.5/reference-to-video` (and `/us/`) input schema — https://fal.ai/models/bytedance/seedance-2.5/reference-to-video/llms.txt | 14:18 |
| 7 | fal llms.txt, `minimax/h3-max/3d-to-video` — https://fal.ai/models/minimax/h3-max/3d-to-video/llms.txt | 14:18 |
| 8 | fal, "H3 Max 3D to AI Video Generator" landing and FAQ (scene intent ≤2,000 chars, 32 shots, per-shot 5 s billing; info as of 2026-09-22) — https://fal.ai/h3-max-3d-to-video | 14:19 |
| 8a | fal model page / playground — https://fal.ai/models/minimax/h3-max/3d-to-video | 14:33 |
| 9 | fal llms.txt, `minimax/h3-max/reference-to-video` — https://fal.ai/models/minimax/h3-max/reference-to-video/llms.txt | 14:19 |
| 10 | fal blog, "From clay 3d render to a real action short" (Lovis Odin, 2026-07-13) — https://blog.fal.ai/from-clay-3d-render-to-a-real-action-short-a-3d-to-ai-pipeline-with-total-control/ | 14:17 |
| 11 | fal llms.txt, `minimax/h3-max/recast`, `/insert-video` — https://fal.ai/models/minimax/h3-max/recast/llms.txt | 14:19 |
| 12 | fal public model index (edit models by date) — https://fal.ai/api/models?keywords=edit | 14:31 |
| 13 | Mickmumpitz, "AI Rendering with MINIMAX: Free & Local" guide (2026-08-12; template, 17k+5 lengths, 24 fps, look plates) — https://mickmumpitz.ai/posts/new-video-free-166463119 | 14:26 |
| 14 | RunComfy, "3D AI Rendering with MINIMAX H3" (Mickmumpitz workflow notes) — https://www.runcomfy.com/comfyui-workflows/3d-ai-rendering-with-minimax-h3-clay-to-cinematic-video | 14:26 |
| 15 | fal llms.txt, `fal-ai/ltx-2.3-quality/render-to-real` — https://fal.ai/models/fal-ai/ltx-2.3-quality/render-to-real/llms.txt | 14:19 |
| 16 | TKVRPG (note.com), "Claude x Blender x Higgsfield x Seedance 2.5" (2026-09-19; mirroring, intent not inherited, 6/22 kept, ip_detected) — https://note.com/tkvrpg/n/nfa791c421336?hl=en | 14:25 |
| 17 | recoupable/skills, `references/seedance.md` (dated run log: fal face refusals, stylized faces pass, PHYSICS LAWS, negatives that work) — https://github.com/recoupable/skills/blob/main/skills/recoup-internal-marketing/references/seedance.md ; PR #145 — https://github.com/recoupable/skills/pull/145 | 14:29 / 14:28 |
| 18 | Comfy-Org/ComfyUI_frontend PR #19638 (2026-09-30; Seedance blocks realistic faces even AI-generated, per-image classifier) — https://github.com/Comfy-Org/ComfyUI_frontend/pull/19638 | 14:28 |
| 19 | koshihikari77/paperspace-comfyui issue #2 (H3 local clay test, 124 frames, drift findings) — https://github.com/koshihikari77/paperspace-comfyui/issues/2 | 14:26 |
| 20 | fal llms.txt for lip-sync models: `fal-ai/sync-lipsync/v3`, `/react-1`, `/v2/pro`, `veed/lipsync/v2`, `fal-ai/heygen/v3/lipsync/precision`, `/speed`, `fal-ai/pixverse/lipsync`, `fal-ai/kling-video/lipsync/audio-to-video`, `fal-ai/latentsync`, `fal-ai/musetalk`, `minimax/h3-max/lip-sync/image-to-video`; sync-3 OpenAPI — https://fal.ai/models/<id>/llms.txt ; https://fal.ai/api/openapi/queue/openapi.json?endpoint_id=fal-ai/sync-lipsync/v3 | 14:19–14:20 |
| 21 | sync.so docs, "sync-3" (updated 2026-10-02) — https://sync.so/docs/models/sync-3 | 14:27 |
| 22 | sync.so docs, "Improving Lip Sync Quality" (isolate vocals for songs; 1080p; colour tags) — https://sync.so/docs/compatibility-and-tips/improving-lip-sync-quality | 14:27 |
| 23 | InsightFace guide, "Choosing a Face Recognition Model … Threshold Selection" (2026-04-30) — https://www.insightface.ai/guides/choose-face-recognition-model-and-evaluate | 14:30 |
| 24 | fal/AuraFace-v1 model card (Apache-2.0, ONNX) — https://huggingface.co/fal/AuraFace-v1 ; HF API JSON | 14:32 |
| 25 | deepinsight/insightface python-package README (model packs non-commercial research only) — https://github.com/deepinsight/insightface/tree/master/python-package | 14:32 |
| 26 | VBench paper (temporal flickering, DINO subject consistency) — https://arxiv.org/html/2311.17982 | 14:34 |
| 27 | MiniMax-H3 model card and reference-mode prompt guide (Context-IR, `[Shot N] At MM:SS.mmm`, VAE t4) — https://huggingface.co/MiniMaxAI/MiniMax-H3 ; https://huggingface.co/MiniMaxAI/MiniMax-H3/blob/main/docs/VIDEO_PROMPT_WRITING_GUIDE_ref_en.md | 14:24 / 14:25 |

Search engines (Bing, Google, DuckDuckGo, Brave, Startpage, Mojeek) refused the headless browser, so discovery used
the WebSearch tool. Every page cited above was opened and read through the gstack browse fallback (`$B`), or for
llms.txt and API JSON, fetched with curl. Project facts (frame counts, handles, shot data) come from local files.
