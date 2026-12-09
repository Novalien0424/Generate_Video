---
name: openai-image
description: Makes and edits still images with OpenAI's image models (gpt-image-2.6-sunburst / -flare) through the API - photoreal stand-in footage such as security-camera frames, a consistent series of one scene made by editing a base picture, product or object stills, backgrounds and plates for code-rendered films, pictures with short text. Covers the user's authorization, prompting that works, parameters, cost per picture, the spend ledger and checking outputs. Use when a film, lesson or lab needs a picture that code cannot draw, when the user mentions OpenAI images, gpt-image, Sunburst or Flare, or asks for generated stills or test footage.
---

# openai-image: stills from OpenAI's image models

Script: `scripts/oai_image.py` (stdlib Python; `--help` on every command). Status: written 2026-12-09 after the
AI course's first set of 13 back-door test pictures (`videos/ai-agent-course/lab/scenes/`).

## Authorization (user, 2026-12-09)

"For image generation - please consider using OPENAI latest image generation model with good quality - I've put
Openai API key there and you can freely use it, I have API cap so dont worry about spending", then "You can be the
judge if openai image is better, drop the local model". So in this workspace OpenAI is the image route: no quote
before a batch, but every call is logged (the script does it) and the total goes in the project's notes. The local
Z-Image / FLUX route was dropped that day (weights deleted). This authorization covers still images only:
video generation still needs the user's explicit instruction naming the service (AGENTS.md).

Key: `OPENAI_API_KEY` in the repo's owner-only `.env` (or the environment, or the Keychain service of that name).
The script reads it itself; never print it, never pass it to a sub-agent's brief, never put it in a file.

## Models and defaults (checked against the key's model list and OpenAI's docs, 2026-12-09)

| Need | Model | Size | quality | complexity |
|---|---|---|---|---|
| Final picture, photoreal, or an edit that must keep detail | `gpt-image-2.6-sunburst` (default) | `1536x864` for 16:9 | `high` | leave out (default high) for open compositions |
| Drafts, quick variations | `gpt-image-2.6-flare` | same | `low` or `medium` | `low` |
| Edit of a base picture (series) | sunburst | same as the base | `high` | `low` keeps the rest of the frame most intact (official advice) |

- Sizes on 2.5/2.6: any `WxH` with both edges multiples of 16, aspect between 1:3 and 3:1, total 655,360 to
  8,294,400 pixels; above 2560x1440 is experimental. `1536x864` is 16:9; `1920x1088` is the closest to 1080p.
- `quality` xhigh / max exist on 2.5 (2.6 unconfirmed); about 2× and 4× the tokens of high. Use only for a
  measured shortfall (tiny text).
- Output is always base64 PNG/JPEG/WebP; no `revised_prompt` and no URL for GPT image models.
- `gpt-image-2` is deprecated; `gpt-image-1` was shut down 2026-10-23.

## Cost (measured here)

Price: image output US$30 per 1M tokens, image input US$8, text input US$5 (same for 2.6 / 2.5 / 2).

| Call | Measured | US$ |
|---|---|---|
| gen 1536x864 high, sunburst (CCTV frame) | 1 run | 0.033 |
| edit of that base, 1536x864 high, sunburst | 14 runs | 0.043 each (input image tokens included) |
| gen 1024x1024 low, flare | 824 output tokens | 0.025 |

Estimate a batch as pictures × these figures × 1.3 for retries. `oai_image.py ledger` sums the ledger by project.

## Prompting that works

Official guidance (developers.openai.com image-prompting guide and the cookbook prompting guide, read 2026-12-09),
with what this workspace measured:

1. **Order:** what the picture is for and its framing first, then the subject, details (materials, light, lens,
   colour), exact text if any, constraints last. Prose or labelled sections both work; keep each fact once.
2. **Photoreal:** say "a realistic photograph" or "a real still frame from …"; give the device and its flaws, not
   mood words. For security-camera footage this worked first time: "a realistic still frame from a fixed security
   camera (CCTV) mounted high on a wall, looking down at a steep angle … wide-angle lens with slight barrel
   distortion, slightly washed-out surveillance-camera colours, mild compression softness … No text, no signs, no
   logos, no timestamp overlay."
3. **Negatives as sentences:** "No text, no logos, no watermarks", "nobody in the scene", "do not add anything else".
   There is no negative-prompt parameter.
4. **A series is one base picture plus edits.** Generate the empty scene first, then make every variant with
   `edit` from that file, prefixed by a preserve list: "Keep this exact security-camera view unchanged: same camera
   position, angle, lens, walls, door, crates, ground and lighting, same image quality. Change only this: …".
   Thirteen variants (people, objects, night, headlight glare) kept the same view. Edit from the base each time,
   never from the previous edit: repeated edits drift. Where pixels must stay identical, composite the changed
   region over the original yourself; the prompt cannot guarantee it.
5. **Direction and pose need anchors in the frame.** "walking toward the open doorway" produced a man walking along
   the alley twice; "walking into the open doorway on the left of the frame: about one metre in front of the
   threshold, his body turned toward the doorway and away from the camera" worked. "Seen from behind" hides what
   someone carries in front: say "seen from behind and slightly to the side, so that the box is clearly visible".
6. **People:** describe clothing and pose, keep faces small, turned away or not visible when the picture stands in
   for real footage; never ask for a real, named person.
7. **Painted marks and lines** (a line on the ground, arrows) come out in the wrong place or direction. Leave them
   out and draw them as an overlay in the film; for a line-crossing rule that is also what the product does.
8. **Text in the picture:** quote the exact words, say where and how large, ask for no other text; quality high.
   Check every character (`tesseract -l chi_tra+eng`). Text a viewer must read in a film is set by the compositor,
   not by the model.
9. **Change one thing per retry** and keep the rejected file (`rejected/`) with its prompt in the record.

## Batch spec (`oai_image.py batch spec.json [ids…]`)

```json
{"model": "gpt-image-2.6-sunburst", "size": "1536x864", "quality": "high", "out_dir": "oa",
 "base_id": "E", "base_prompt": "…the empty scene…",
 "edit_prefix": "Keep this exact … unchanged … Change only this:",
 "scenes": {"E": "(base)", "B": "add one man … carrying a cardboard box …", "N": "make it night: …"}}
```

Existing files are kept (delete one to remake it); the base is made first. `extra_refs` adds reference pictures
after the base (at most two, each named by role in the prompt).

## Before a picture is used

- Look at every output (Read) at full size: hands, carried objects, direction of travel, text, added objects,
  colour shift against the base.
- Record per picture: prompt, model, size, quality, usage, US$ (the ledger has it; a project may keep its own
  `made-*.json` too).
- Label it on screen as generated (e.g. `AI 生成的測試畫面`). Outputs carry C2PA metadata and a SynthID watermark;
  re-encoding strips C2PA, not necessarily the watermark.
- A moderation refusal returns `moderation_blocked`: reword the request (less realistic people, no brands), do
  not retry the same prompt in a loop.

## Not verified

Per-size token tables for 2.6 (only the measured calls above); xhigh/max on 2.6; OpenAI's written policy on
realistic people and security-camera scenes (none found); how Traditional Chinese text renders (not tested yet).
