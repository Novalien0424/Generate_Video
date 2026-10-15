# Prompt preparation (render -> photoreal)

`prompts.py` builds every prompt from `bible.json` + `beats.json` with a per-model renderer, and lints it. Edit
content in those two files (or a `<seg>.override.txt`), never in the job folders. The user reviews
`prompts/<plan>/PROMPTS.md` before any quote.

## Rules for every model

1. The guide owns geometry and time; the prompt owns look and meaning. Repeat layout only to disambiguate
   (left/right, what a proxy is, who holds what).
2. Screen terms, never mirrored: "a small dark mole just below her left eye (on the right side of the image when
   she faces the lens)".
3. Say what each proxy is: silhouette crowds are real people in low light; a dark foreground wipe is a passer-by
   out of focus. Unnamed proxies come back as flat shapes. (`beats.json` -> `proxies`)
4. One job per reference image, and say what must not transfer from it ("their grey background, flat studio
   light or computer-rendered skin"). 4-5 references, not the maximum. One headshot + one full body per look;
   no turnaround sheets (they make "twins").
5. One verbatim style block in every prompt of the film (`bible.style.block`; H3 uses `block_short` for its
   2,000-character limit). Never paraphrase it per shot.
6. Positives instead of bans: "one continuous take", "keep it subtitle-free". Name forbidden additions only when
   the model is known to add them (text, logo, watermark, music).
7. Never the old stylisation words ("animated", "painterly", "stylized", "soft skin", "untextured fabric"):
   the lint warns on them.
8. Seconds in a prompt order events coarsely; they do not place frame-exact cuts. Timing comes from the video.

## Per model

| Model | Shape | Hard limits |
|---|---|---|
| H3 3d-to-video | scene intent: place; `Image k` is the exact look; who is who (`Image n` face / clothes); one short clause per shot; singing intent; proxies; `Look:` + short style; shot count | prompt <= 2,000 chars (best <= 1,200; the renderer shortens beats to fit); no `@` syntax documented |
| Seedance 2.5 edit | `EDIT` (edit keyword, `@Video1` directly, keep everything, never mirror) / `SUBJECTS` (label, features, `@ImageN` roles, what not to copy) / `SCENE` (face-free plate `@ImageN` for materials and light only) / `SHOTS` / `REAL-WORLD DETAIL` (style block) / `CONSTRAINTS` | refs: no photoreal faces; source >= 4 s; don't write "reference @Video1" (turns it into a reference task) |
| LTX render-to-real | `3DREAL.` + one action sentence + style block; the first-frame anchor does the identity | `num_frames` 8k+1, 720p <= ~6 s |
| Image edit (anchors) | `IMAGE 1 is the ONLY source of truth for geometry and composition ...`, roles of images 2-N, what image 1 shows, style block, people, self-check clause | inputs padded to 16:9; several candidates; keep >= 17 dB edge PSNR |

## Identity across 62 separate takes

- Approve the hero look first (HY26 headshot from N16), then derive the other ages from it with image edits
  ("the same woman nine years younger", same mole); check same-person scores with `qa_face.py`.
- Same reference files, same order, same style block for every segment of a scene; same seed where a model
  has one (Seedance, LTX). Seeds reduce variance, they don't lock it.
- Multi-character shots: one label per person bound to their image, screen-position binding ("the seated
  girl", "the woman entering from the right"), "each person appears once".
- In-shot look swaps (N12, N13): bind both looks, state that the change happens only while she is hidden.

## Text and singing

- On-screen text (N10 "NEVER GIVE UP"): don't ask a video model to write it. Composite the slip from the Blender
  source after restyle (best: a textless guide variant + the text layer + Blender's 2D card track).
- Singing: prompts ask for mouth motion "exactly as the figure's mouth", but no model guarantees it. Gate with
  `qa_face.py`; repair failed close-ups with `repair.py lipsync-*` and the isolated vocal stem.
