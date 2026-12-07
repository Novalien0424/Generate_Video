---
name: blender-shots
description: Makes finished animated shots in headless Blender from Python scripts, in a flat toon look (three tones, ink lines, light as flat colour) over a painted backdrop, with one model directing and reviewing frames while sub-agents build and render. Covers the shot brief, a reusable toon kit, tracing a logo from its file into geometry, contact-sheet review and Blender 5.x API pitfalls. Use when a film needs shots that must be exact (a logo, a product, an object that generated video draws wrong), when generation credits have run out, when the user asks for Blender, 3D, cel-shaded or toon shots made by code, or asks one model to direct while another renders.
---

# Blender shots

Short finished shots (0.4–3.5 s) written as Python, rendered by `blender -b`, and cut into a film
beside drawn or generated footage. Free and repeatable: the same script gives the same frames.
Worked example with every file: `pdoom-video/films/vortex-heroes/blender/` (seven shots, 2026-12-03).

A grey-box blockout that only steers a video model is a different job: the `higgsfield` skill's
`references/previs.md`.

## What to build here, and what not

| Build in Blender | Leave to drawn or generated footage, or to the edit |
|---|---|
| a logo or product that must be exact | characters acting, faces, hands, cloth |
| hard objects: cameras, chains, locks, blades, vehicles, architecture | anything that needs a drawn face to carry feeling |
| a symbol as light: thrown, slicing, locking on | titles, lyrics, screen overlays, glow (the edit adds them) |
| a camera move through a painted backdrop | long takes: a toon prop holds for about three seconds |

Measured on one film (2026-12-04, the user's ranking of a four-way people test): people who act stay
generated footage; drawn cut-out cards and light effects came out better and about thirty times faster
in the MV studio's three.js engine than in Blender (`mv-studio`, `references/people.md`). For that film's
next cut the product, chains and logo light were rebuilt in the engine as well (`mv-studio`,
`references/toon-inserts.md`): inside the MV studio start there, and use Blender when the user asks for it
or the work is outside that repo. **A real product is researched before it is modelled**: the maker's
photos and datasheet dimensions first, then a likeness sheet beside the real photo for the user.

## Workflow

```
- [ ] 1. Shot list: for each shot its seconds on screen, the one thing it must tell, the frame where it reads best
- [ ] 2. Kit copied into the project; logo traced and its check image read
- [ ] 3. Per shot: stills at 5–6 times → sheet → Read it → write what is wrong → fix (at least two rounds)
- [ ] 4. Full render (one at a time, under caffeinate), frame count, encode
- [ ] 5. Director's review on frames; numbered notes; one fix pass a round
- [ ] 6. Cut in at the best in-point; check the frames the cut really uses
```

1. **A shot tells one thing.** A 13-frame insert (0.45 s) carries one idea and must read on its
   middle frame; render twice that length so the edit has handles.
2. **Set up**: copy `scripts/toon_kit.py` to the project's `blender/`; write one script per group of
   shots that imports it. Trace the logo (below). Colours, lamp and ink come from one look
   dictionary shared by every shot.
3. **Stills before renders.** `--still 0.1,0.5,0.9` costs seconds; a full shot costs minutes. Judge
   only from a contact sheet that has been Read, cropped to the rows the film shows.
4. **Every transform is a pure function of time**: a `shot(R, t, dur)` function sets the whole scene
   for one time. No keyframes, physics or `random` without a fixed seed, so any frame re-renders alone.
5. **With sub-agents**, the main session directs and the builders own the scripts:
   [references/director-builder.md](references/director-builder.md). Alone, keep the same loop and
   review the sheet as if someone else had made it.
6. **In the edit**: glow, grain and letterbox are added there, on the same pass as the rest of the
   film, so the shot matches its neighbours.

## Scripts

Run them; read one only to extend it.

- `blender -b -P scripts/toon_kit.py -- demo --out DIR [--still 0.1,0.5] [--logo trace.json] [--plate IMG]`:
  the kit (looks, `toon`, `flat`, `image_mat`, `prim`, `outline`, `setup_scene`, `logo_curve`,
  `render_shot`) with one worked shot. Its header shows how a shot script imports it.
- `uv run --with numpy --with opencv-python-headless python scripts/trace_logo.py LOGO.png OUT.json --check CHECK.png [--x0 0 --x1 640]`:
  the logo's own alpha channel as contours (silhouette with holes, opaque core, two halo bands).
  Read `CHECK.png` before building from it. The logo is traced, never redrawn, never mirrored.
- `uv run --with pillow python scripts/sheet.py FRAMES_DIR|CLIP.mp4 OUT.jpg [--rows Y0 Y1] [--from A --to B]`:
  labelled contact sheet of a shot, or of the span the cut uses.
- Encode: `ffmpeg -framerate 30 -start_number 0 -i DIR/f%04d.png -c:v libx264 -crf 10 -pix_fmt yuv420p OUT.mp4`,
  then compare `ffprobe`'s frame count with the frames on disk.

## References

| File | Read when |
|---|---|
| [references/toon-look.md](references/toon-look.md) | building any shot: the look as rules, staging and motion for very short shots, story devices that worked |
| [references/director-builder.md](references/director-builder.md) | sub-agents build the shots: roles, the brief, review |
| [references/blender-5x.md](references/blender-5x.md) | writing or debugging the Python: 5.x API changes, the failure table, speed |

A third party's logo or product is never modelled; an antagonist may allude to a kind of rival, never
to a real mark.
