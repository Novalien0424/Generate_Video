# Build brief: "Y sin embargo" animated MV (Blender 5.2, EEVEE)

You are a 3D layout/animation artist on a 50-shot, 3:34.76 wordless music video. The story, characters, sets,
colour script and every shot's blocking are fixed and approved by the client. Your job is to turn your assigned
shots into beautiful, emotionally precise, render-ready Blender shots. The client said "make this a piece of
art"; be a cinematographer, not a template filler.

## Read first (in this order)
1. `story/STORY.md` (story, character bible, location bible, motifs, colour script, staging notes).
2. Your shots in `story/SHOTLIST.json` (action, acting, camera, lighting, palette, fx, music_cue, motif). The
   `action` field is the blocking contract; times inside it are SONG seconds.
3. `story/research/MV_SHOT_GUIDE.md` (shot vocabulary, camera speed limits, lighting for drama, checklist).
4. This brief, then the library sources in `blender/lib/` (short, read them).

## Hard rules
- Do NOT edit anything in `blender/lib/`, `blender/chars/`, `blender/textures/` or other workers' files. If a
  shared helper is wrong or missing, write a local helper in your own set module and report it in your final
  summary.
- Your files: `blender/sets/<location>.py` (the set) and `blender/shots/Sxx.py` for your shots only.
- Timing is the song: author everything in song seconds with `S.f(t)` / `S.fi(t)`. Each shot is rendered
  with 12-frame handles before and after the cut, so keep action and camera moving naturally through
  `S.t0 - 0.5` .. `S.t1 + 0.5` (never freeze, never end a move exactly on the cut).
- No on-screen text anywhere (signs, posters, screens = glowing shapes / illegible blocks). The only text in
  the film is the 全力以赴 note (S36, texture provided).
- No motion blur (render setting already off). Faces must stay readable: when an expression matters the face
  is at least ~1/8 of frame height, lit, with a catchlight (a small low-energy light near the lens).
- Camera speed limits for the AI restyle: pans/orbits at most ~18°/s at 35 mm, 13°/s at 50 mm, 8°/s at
  85 mm; ease in/out ≥ 12 frames (default bezier EASE_IN_OUT does this); no whip pans; handheld only via
  `S.handheld()` with small amplitudes (0.004–0.01).
- Plain matte fabrics, no fine patterns. Deterministic only: no physics caches, no random without a seed.
- Hard light changes happen on cuts; in-shot light changes fade over ≥ 12 frames (key light energy).

## The pipeline
Run a shot (from `blender/`):
```
/Applications/Blender.app/Contents/MacOS/Blender -b -P lib/shotkit.py -- S07 --mode stills            # 3 stills at 5/50/95%
/Applications/Blender.app/Contents/MacOS/Blender -b -P lib/shotkit.py -- S07 --mode stills --times 23.0,25.2
/Applications/Blender.app/Contents/MacOS/Blender -b -P lib/shotkit.py -- S07 --mode preview           # all frames, half res, 16 spp
```
Stills land in `renders/stills/`, previews in `renders/preview/Sxx/f_####.png` (encode with
`ffmpeg -y -framerate 24 -i renders/preview/S07/f_%04d.png -c:v libx264 -crf 20 -pix_fmt yuv420p renders/preview/S07.mp4`).
Each run also saves `blender/shots/Sxx.blend` for inspection. FINAL renders are run by the lead, not you.
Use `--mode stills` while composing (fast: about 5–20 s), and `--mode preview` once per shot to check motion.

A shot module:
```python
import bpy, math
import common as C, anim as A, kit as K, props as P, rhymes as R
import apartment as SET              # your set module: blender/sets/ is on sys.path

def build(S):                         # S = shotkit.ShotCtx
    env = SET.build(S, state="night_kitchen")   # returns a dict of named anchors (Vector positions)
    hy = S.char("hy17", loc=env["sink"], rot_deg=0)   # characters face -Y at rot 0; rot_deg turns about Z
    ...pose keys, face keys, singing, props...
    S.camera(lens=50, loc=(...), target=(...), fstop=2.8, focus=(...))
    S.cam_key(S.t0 - 0.5, loc=(...)); S.cam_key(S.t1 + 0.5, loc=(...))
```
`blender/lib`, `blender/shots` and `blender/sets` are on `sys.path` when shotkit runs.

### Characters (`S.char(cid, name=None, loc, rot_deg)`), all rigged (MPFB game_engine rig), face units loaded
| id | who | height | notes |
|---|---|---|---|
| hy17 | Hsiao-yun at 17 | 1.60 m | white blouse, navy skirt, black low ponytail, mole under left eye |
| hy26 | Hsiao-yun at 26 | 1.62 m | deep red long fitted gown with fluted hem, low black bun |
| hai | Uncle Hai, 73 | 1.58 m | grey sweater-vest suit, dark red scarf, cropped white hair |
| mother | Mrs. Lin | 1.54 m | grey cardigan, pale-blue apron, short dark hair (for the coda add grey: tint hair material) |
| father | Mr. Lin | 1.70 m | olive shirt, dark trousers, short dark hair |
Characters face -Y at rot 0; their left is +X. Bone names: pelvis, spine_01..03, neck_01, head, clavicle_l/r,
upperarm_l/r, lowerarm_l/r, hand_l/r, thumb/index/middle/ring/pinky_01..03_l/r, thigh_l/r, calf_l/r, foot_l/r, ball_l/r.
Head bone: +Y = up the head, +Z = toward the face. `A.mouth_world(arm)` gives the mouth point.

### Animation API (`lib/anim.py`)
- Pose by aiming limbs: `A.apply_pose(arm, {"upperarm_r": ("dir", (x,y,z)), "spine_03": ("rot", (x°,y°,z°)), ...})`.
  Directions are in the ARMATURE frame = character frame: forward is -Y, character's left is +X, up +Z.
  ("rot" = local euler offsets; for spine/neck/head, +X tilts forward/down.) Then `A.hand_shape(arm, "l"/"r",
  curl 0..1, spread, thumb)`. Then `A.key_pose(arm, frame)`. Pose-to-pose: set a pose, key it, set the next,
  key it. `A.reset_pose(arm)` restores rest (A-pose arms). Always key a held pose twice (start/end of hold) and
  add life with small differences (breath, a head tilt) instead of dead holds.
- Contacts (hand on chest, on mic, on another's hand/shoulder, holding the flyer): `tgt, con, cr, pole =
  A.ik_target(arm, "r")`, then key `tgt.location` (world) and `con.influence` / `cr.influence` with
  `A.key_value(con, "influence", frame, v)`. Props in hands: place the prop at the hand at frame f, then
  `A.attach(prop, arm, "hand_r", frame_on=f, frame_off=g)`.
- Face: `A.key_expression(arm, frame, "fear"|"sad"|"tearful"|"determined"|"joy"|"wonder"|"tired"|"soft"|
  "neutral"|"lips_pressed"|"eyes_closed", weight)` or `A.set_face(arm, {"browInnerUp": .6, ...}, frame)` with
  ARKit unit names (eyeBlinkLeft, eyeLookDownLeft, jawOpen, mouthSmileLeft, mouthFrownRight, mouthPressLeft,
  cheekSquintLeft, browDownLeft, eyeWideLeft, mouthRollLower, ...). `A.blinks(arm, f0, f1, seed=)`.
- Singing (mouth driven by the real vocal stem): `A.sing(arm, S, t0, t1, mode="hum"|"soft"|"full"|"falter",
  eyes_closed=True/False)`. Only inside the vocal windows of your shot.
- Mocap (CMU, realistic body motion): `A.mocap(arm, clip, frame_at, src_from_s, src_dur_s, place=(x,y),
  heading_deg)`; clips in `assets/mocap/cmu/` (walk: `104_36__slowwalk8__120fps`, `82_08` (stand then casual
  walk), sit/stand: `13_01__sit-on-high-stool-stand-up__120fps`, plus others there). More clips:
  `curl -sfL -o assets/mocap/cmu/<name>.bvh "https://huggingface.co/datasets/EntVista/metrixel-cmu-mocap-clean/resolve/main/data/<name>.bvh"`
  (names: 139_29__sneaking__120fps, 111_24__run__120fps, 104_10__jogstop__120fps, 114_09__walking-up-and-down-stairs__120fps,
  13_36__climb-3-steps__120fps, 23_03__a-sits-holds-face-in-hands-b-kneels-comforts-a-2-subjects-subject-b__120fps,
  19_12__friends-meet-hang-out-a-sits-b-joins-a-2-subjects-subject-b__120fps, 14_31__sit-on-stepstool-stand-up__120fps,
  79_17__playing-violin__60fps, 62_19__opening-a-box__60fps, 141_13__stretch-and-yawn__120fps). Mocap keys are
  baked into the same action; pose keys after the clip blend from its last frame. Check feet on floor.

### Sets kit (`lib/kit.py`), props (`lib/props.py`), crowd (`lib/crowd.py`), rhymes (`lib/rhymes.py`)
- Primitives `K.box/cyl/sphere/plane/instance/collection`; materials `K.plaster/tiles/brick/wood/metal/gold/
  velvet/glass/wet_ground/neon/paper`, `C.mat/C.emissive`; lights `C.area_light/spot_light/point_light`,
  `K.tube_light` (fluorescent), haze `C.volume_haze(S.sc, density, color, center, size)`, `K.rain(...)`,
  `K.dust(...)`, `K.light_key(light, [(frame, energy), ...])`.
- Shared props (identical everywhere): `P.flyer(state="flat"|"folded"|"tiny")`, `P.note()` (全力以赴),
  `P.phone(screen_image=...)`, `P.mic_stand(height)`.
- Crowd silhouettes: `pool = crowd.append()` then `crowd.place(pool["crowd_sit_2"], name, loc, rot_z_deg)`
  (variants `crowd_{sit,desk,stand,walk}_{0..3}`, feet on floor at loc; seated seat height ≈0.47 m; "desk"
  = leaning forward with hands together, reads as looking at a phone).
- Stage convention and the three rhyming set-ups (livehouse ↔ grand theatre): see `lib/rhymes.py`.

## Look (all sets)
Feature-animation realism with painterly restraint: big simple shapes, strong light design, depth (foreground
/ midground / background), atmosphere (haze, rain, steam, dust), motivated practical lights, deep blacks but
faces readable. AgX "Medium High Contrast" is set. Colour script (from STORY.md):
- 0:00–0:22 cold cyan-grey fluorescent, blue TV flicker, teal/magenta neon in rain; one cold-white desk lamp.
- 0:22–0:50 the range hood's small warm bulb as a pool in black; the underpass's cold tubes with one amber dot far away.
- 0:50–1:27 desk lamp white, thermos steel, stairwell fluorescent; the livehouse's flat white spot waiting.
- 1:27–1:58 flat hard 5600K white spot, no haze, phone-blue faces; the iris shrinking to a coin.
- 1:58–2:12 greenish work lights; the empty underpass, blue night; one amber pool at the far end.
- 2:12–2:26 Hai's amber lamp on both faces; mother-of-pearl buttons; the red scarf.
- 2:26–2:32 the darkest frame: black wing, one white circle ahead.
- 2:32.14 → gold stage wash snaps on, red curtain, cyan backlight, haze (grand theatre).
- 2:58–3:35 Taipei morning gold through the open grille: the first daylight of the film.

## Quality bar and self-review (do this before you report)
For each shot: render stills at the key music cues named in `music_cue`/`action`, look at them, and fix:
composition (rule of thirds, lead room, no tangents), faces readable, hands not intersecting the body, feet on
floors, no hair/clothes explosions, lights motivated, palette per colour script, the shot's story function
visible in a single frame. Then one `--mode preview` per shot, encode it, and check motion (no pops, no
sliding feet, no dead holds, camera speed limits). Make a contact sheet of your shots in story order
(`magick montage ... renders/review/<location>_sheet.jpg`) and look at continuity between consecutive shots
(screen direction, positions, light, wardrobe state).

## Report
Final message: list of shots done with one line each (what's on screen, any deviation from the shot list and
why), anything in shared libs that needed a workaround, and the path of your contact sheet.
