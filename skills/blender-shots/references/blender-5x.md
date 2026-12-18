# Blender 5.x in background mode: API rules, failures, speed

Tags: **D** documented, **R** a named user's report, **M** measured on this Mac. Installed here: Blender 5.2.2 LTS (`/opt/homebrew/bin/blender`),
Python 3.13 inside it, EEVEE on Metal in background mode (M).

## API rules that old habits get wrong (D: `EL4CTEO/blender-skills`, checked against 5.2)

- Engine ids: `BLENDER_EEVEE` (the `_NEXT` name of 4.2–4.5 is gone), `CYCLES`, `BLENDER_WORKBENCH`.
  Assign engine, view transform and look inside `try/except TypeError`.
- `action.fcurves` is gone: `obj.keyframe_insert(...)` still works. This skill avoids keyframes
  altogether (transforms are set per frame from time).
- The compositor is `scene.compositing_node_group`, not `scene.node_tree`. This skill does not use it.
- New materials already have nodes; `material.use_nodes = True` is deprecated but still accepted (M).
- `material.surface_render_method` replaces `blend_method`. Principled sockets: `Emission Color`, …
- Set `image_settings.media_type` before `file_format` when changing it.
- Use `bpy.data` and `bmesh` before operators; operators need a context that background mode may
  lack. Mesh primitives through `bpy.ops.mesh.primitive_*_add` do work in background (M).
- Find nodes by type, not by name. When unsure: `dir(obj)`, `T.bl_rna.properties.keys()`.
- No user site-packages inside Blender: do image tracing or numpy-heavy work in a `uv run` script
  and hand Blender a JSON file.

## What goes wrong

| Seen | Fix | Tag |
|---|---|---|
| Bevels and ink shells invisible | the size was on the object's scale: put it into the mesh (`mesh.transform`), then add modifiers | M |
| A toon surface comes out one tone | lamp too weak for the ramp's thresholds: raise the lamp, do not move the ramp | M |
| The subject leaves the visible crop late in the shot | keep the action inside the centre rows the edit shows; check the last frame, not only the middle | M |
| A logo comes out mirrored or stretched | compare a front still with the file before anything else | M |
| Camera inside geometry, subject hidden | ray-cast camera to subject; clearance check | R |
| Floating, detached or sunk parts | separate look at contact points; keep resting objects 1 cm apart | R |
| Wrong scale | metres; read `obj.dimensions` | R |
| Flat colours washed out | view transform Standard | D |
| Render 5× slower | do not toggle `hide_render` per frame for many objects; park them out of frame | R |
| Frames missing after a crash or sleep | `caffeinate -i`; skip existing frames; count frames before encoding | R |
| Machine freezes | one render at a time; two builders at most | R, M |
| Blender hangs at launch, 0 % CPU, even `-b --version` | macOS 27 found `.pyc` files written inside the app bundle. Prevent it: `import sys; sys.dont_write_bytecode = True` at the top of every script run with `blender -P`. `codesign --verify --deep --strict /Applications/Blender.app` lists the added files; deleting them did not end the hang, so tell the user | M |

## Speed on this Mac (M)

- EEVEE, 1920×1080, 24 samples, a toon prop over an image plane: about 3 s a frame; three shots of
  177 frames in about 9 minutes.
- Stills first: `--still T` for one frame, `--step N` for a sparse pass.
- The Python compositor in the film's `edit/` needs about 1.4 s a frame while builders render.
