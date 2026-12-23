---
name: higgsfield
description: "Paid, opt-in: generates images and video on the user's Higgsfield account through its MCP server (mcp__higgsfield__* tools), only when the user names Higgsfield or a model on it (MAGI-2, Soul, Seedance or Nano Banana on Higgsfield) for the job. Covers model choice, MAGI-2 prompts, character sheets, a Blender previs as video reference, a consistent 2D anime look across takes, shots timed to a song, and the credit budget and log. Also when the Higgsfield tools are missing or ask for sign-in."
---

# Higgsfield

If `LOCAL.md` exists beside this file, or in `~/.claude/skills/higgsfield/`, read it: it holds this
machine's hosts, accounts and standing decisions (here: where an earlier music-video project's files are).

One account, many image and video models, paid in credits. The server is registered in Claude Code
as `higgsfield` (`https://mcp.higgsfield.ai/mcp`, browser sign-in, no API key). Its tools are
deferred: load schemas with ToolSearch (`select:mcp__higgsfield__<name>`) and trust the schema over
this page. Models, limits and prices change: read them live before planning.
Without an account there is no free equivalent of generated video: say so and make the shot in code
(HyperFrames, Manim, `blender-shots`); the rest of the film does not wait for it.

**Terms used on every page.** *Take*: one generation. *Shot*: one camera setup between cuts; a
take can hold several. *Reference*: a file attached to a take. *Sheet*: a character's model sheet.
*Plate*: a background still. *Previs*: a grey-box 3D video that fixes camera and timing.

## Tools

| Job | `mcp__higgsfield__…` | Cost |
|---|---|---|
| Credits and plan | `balance` | free |
| Models, their parameters and media roles | `models_explore` (`list` by type, `search`, `get`) | free |
| Price of one request | `estimate_video_cost`, `estimate_image_cost` (returns a `quote_ref`) | free |
| A bundled workflow's instructions | `get_preset_instructions` (`/character-sheet`, …) | free |
| Upload a local file | `media_upload` → `curl -X PUT` → `media_confirm` | free |
| Generate | `generate_image_batch`, `generate_video_batch` (no widget; 1–12 requests) | credits |
| Wait | `jobs_wait` (15 s a call; repeat until `all_terminal`) | free |
| Remote shell with ffmpeg and files | `sandbox_exec` | free |

`medias` entries are `{role, value}`: `value` is an upload's media id or a finished job's id, never
a URL. Roles differ per model.

## Spending

- Credits are money and the account has no cap. The user cannot top up: plan the whole job inside
  the balance and never propose buying credits as the way through.
- Write the budget before the first paid call: every take and image, its credits, the total, and
  what is held back for retakes. **Recompute the balance by subtraction after each submission and
  check it against `balance`**; a reserve that exists only in memory gets spent.
- Run a paid generation only when the user named Higgsfield, or a model on it, for this job
  (AGENTS.md: video generation is opt-in per service). The written budget is the quote and its
  total is the cap: go ahead once the user agreed to it or had already set a credit limit for the
  job. Sign-in alone is not a request to spend.
- A generation is not idempotent. After a transport timeout, find the job before any retry.
- `failed` and `nsfw` jobs were refunded here; confirm with `balance`.
- Log every paid job in the project: job id, model, seconds, credits, prompt file, kept or not, why.
- Leave `use_unlim` and `use_free_gens` out unless the user asks for them by name.

## Workflow for a multi-shot piece

Copy this list and tick it off:

```
- [ ] 0. Story written: stakes, where the brand's product and logo live in the picture, what is
         drawn by the model and what is made exact elsewhere (references/music-video.md, section 2)
- [ ] 1. Catalog and prices read; budget written and inside the balance
- [ ] 2. Sheets and plates generated, downloaded, looked at
- [ ] 3. Shot table written; shots grouped into takes of 4–6 s
- [ ] 4. For each take: prompt file → (previs) → quote → submit → wait → download →
         scripts/look_at_take.py → Read the sheet → keep, or change the reference and retake
- [ ] 5. Edit: real cut points, retime, reframe, titles and audio added outside the model
- [ ] 6. Balance and log match
```

- **Stills before video.** A sheet costs about as much as half a second of video.
- **One take at a time while learning; two at once after that.** Each result corrects the next
  prompt. The most informative take goes first, not the easiest.
- **In video takes, text, logos, UI and the soundtrack are added in the edit**, not generated
  (models misspell and redraw them). A logo or product
  that must move in 3D is a finished Blender shot (`blender-shots` skill), which costs no credits.
- **Never judge a take from its first frame.** Run `scripts/look_at_take.py`, then Read the sheet.

## Mechanics that save credits and typing

- **Submit the quote**: `estimate_video_cost` with the full params, then
  `generate_video_batch` with `params: {"ref": "<quote_ref>"}`. A quote lives 2 hours.
- **Several long prompts**: write them into one JSON file, upload it as a general file, `curl` its
  permanent URL into the sandbox, then use `prompt: {"ref": "sandbox:~/dir/takes.json#/T3"}`.
  Change wording with a small script run both locally and in the sandbox so the copies match.
- **Uploads**: `media_upload` answers ~5 KB per file, so ask only for what the next request needs;
  the signed URL stops working within hours. `curl -X PUT -H "Content-Type: <type>" --data-binary
  @file '<url>'` must print 200. Keep media ids in the log: they stay valid.
- A finished job's id works as a reference with no upload.

## Picking a model

| Need | Model id | Notes |
|---|---|---|
| Timed multi-shot video that follows references | `magi_2` | the user's preference; [references/magi-2.md](references/magi-2.md) |
| Sharper, more violent motion | `seedance_2_5` | costlier at 1080p |
| Drawn character sheet | `seedream_5_5` at 2K | through `/character-sheet`; repaint its white ground with `scripts/grey_ground.py` |
| Plates and wide stills with no fixed character | `z_image` | very cheap, no references; make variants |
| Exact text or logos in a picture | `gpt_image_2_6` | |

## Scripts

Run them; do not read them into context.

- `python3 scripts/look_at_take.py TAKE.mp4`: contact sheet, cut times, frozen frames. Needs ffmpeg.
- `uv run --with numpy --with opencv-python-headless python scripts/grey_ground.py SHEET.png`:
  white sheet ground to dark grey without touching white clothes.
- `blender -b -P scripts/previs_kit.py -- demo`: the grey-box previs helpers with one worked take;
  copy it into the project and add takes.

## References

| File | Read when |
|---|---|
| [references/magi-2.md](references/magi-2.md) | writing any MAGI-2 prompt |
| [references/previs.md](references/previs.md) | a take needs its camera, cut times or scale fixed |
| [references/anime.md](references/anime.md) | a 2D anime or cartoon look |
| [references/music-video.md](references/music-video.md) | pictures for an existing song |
| [references/sign-in.md](references/sign-in.md) | the tools are missing or ask for sign-in |

Original characters only: no real likenesses, no existing franchise characters, no third-party
logos. A named show is a register to work in, not a design to copy.
