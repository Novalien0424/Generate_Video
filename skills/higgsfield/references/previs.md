# Guiding a take with a Blender previs

A rough 3D blockout rendered to video and attached as `video_references` fixes camera, staging,
cut times and scale, so fewer takes are lost. Evidence: producers' reports on MAGI-2 and Seedance
(survey with URLs: `~/Projects/pdoom-video/films/vortex-heroes/sources/research-blender-guided.md`) and one
measured take. Tags: **D** documented, **R** a producer's report, **M** measured on this account.

A previs only steers a video model. A shot that must be exact in the film itself (a logo, a
product) is rendered as a finished toon shot instead: the `blender-shots` skill.

## When to use one

| Use a previs video | Use stills or text instead |
|---|---|
| camera travel, chases, flying, orbits | close hand-to-hand fights and acting-led shots: the proxy's stiffness is copied (R, several) |
| entrances, line-ups, who stands where | calm shots whose first frame must be exact: Frames mode from a keyframe |
| size relationships (giants against people) | shots a sentence can describe |
| several cuts that must sit on beat times | |

For a fight, plan it in 3D, then pass key frames from the layout (one grid image) or a timed text
list, not the video (R).

## What the previs looks like

- **Abstract proxies**: a capsule body and a ball head. No face, fingers, hair or cloth. One
  identifying prop at most. Detailed figures leak a CG look; blocks do not (R: 10 of 15 shots
  against 0 of 15, on Seedance).
- **Animate position, facing and timing only.** No walk cycles. The acting is written in text.
- **One flat colour per character**, taken from the costume, clearly apart from the others; giants
  neutral grey at true scale; dark neutral ground and sky; nothing pure white.
- **The silhouette must read from that camera.** A shape seen head-on that hides its body is
  drawn wrong and text does not fix it; move the camera to a three-quarter view (R, MAGI-2).
- Only model scenery the shot needs for parallax or occlusion: what is modelled is reproduced.
- Render flat (Blender Workbench: studio light, material colour, no outline, no shadows, no
  cavity). No Freestyle or pencil look: the drawing style of a reference leaks (R).
- Nothing burned in: no timecode, labels, safe frames.
- 1920×1080, 25 fps, H.264 MP4, **exactly the length of the take**; hard cuts baked in at the
  times the prompt lists. Keep the last second simple (late drift is reported).

A scripted scene is quicker to correct than a hand-built one. Start from `scripts/previs_kit.py`
(helpers for proxies, cameras and a per-frame render loop, plus one worked two-shot take): copy it
into the project, add a `take_<name>()`, render a few `--still` frames, Read them, then render the
take and encode it with the ffmpeg line in the script's header.

## What the prompt says about it

```
Video 1 = a 3D camera-blocking video. It is the master reference for camera position, lens,
camera movement, staging, timing and cuts. It is not a reference for appearance or performance.

HOW TO USE VIDEO 1
- Copy from Video 1: camera position, height, angle, lens and movement in each shot, every hard
  cut at the same time, where each figure is, which way it moves and when.
- Video 1 is a grey-box layout. The <colour> capsule is <NAME> (Image 1). ... The grey tower
  with <shape> is the giant (Image 3). The <shape> is <what it really is>.
- The capsules give position, facing and timing only, not body performance. Draw every action
  freshly with full body acting. Do not copy their rigid sliding.
- Never copy the grey-box look: no primitive shapes, no flat untextured surfaces, no 3D viewport
  or CG render look.
```

- Say what every proxy and every block is; an unnamed one comes back as a flat shape.
- The shot list describes **action, not camera**: restating the camera differently from the
  previs changes the camera (R).
- Time fast action in tenths of a second, and give a motion to everything that should move:
  MAGI-2 leaves unmentioned things still (R).
- Restate scale in words ("a hundred metres tall; a hero is smaller than its pupil").
- When a result is wrong, remake the reference, not the sentence: on MAGI-2 references outweigh
  the prompt (R).

## Measured on this account (2026-12-02)

One 4 s take, two shots, capsule heroes, a grey tower giant, a slab for a chain, Workbench render:
the result was clean 2D cel animation with no trace of the grey-box look; both capsules bound to
the right sheets by colour; the slab became a chain of bus-sized links as the prompt named it; the
camera, the staging and the cut (1 frame late) followed the blockout. The blockout is followed
literally: heroes that are small in the previs are small in the result, so frame the previs the
way the shot should look, not just where things are.
