# Segmentation: shots -> model requests -> shots

The film's clock never moves. Every cut frame of every shot lands in exactly one request, and the plan's
ledger says where, so a take can be cut back frame-exactly. Model limits shape the requests, never the edit.

## Vocabulary

| Term | Meaning |
|---|---|
| shot | one cut on the edit timeline: `n` frames, its render frames on disk, plus real handle frames before/after |
| segment | one model request: one or more consecutive shots sent as one guide video |
| roll | real handle frames added before the first / after the last shot of a segment (`roll_s`, default 0.25 s) |
| hold | copies of the final frame, only when roll can't reach the model's minimum length; always trimmed |
| ledger | per shot: `guide_a`/`guide_b` (half-open frame range inside the guide) and its song range |

## Rules in `segment.py`

1. **Hard breaks** between shots A and B (never one request):
   - location changes;
   - any character's look changes (outfit / age / hair);
   - either shot is flagged `isolate` in `bible.json` (text inserts, on-screen transformations, anything that
     needs its own prompt or references);
   - B starts with a dissolve, fade or match cut (dissolves need real handle frames on both sides; a match cut
     is checked across two takes);
   - the profile has `multi_shot: false`.
   Shots sharing a `group` in the bible (the designed look swaps N11-N13) ignore the look-change and isolate
   rules among themselves.
2. **Within a run of compatible shots**, a min-cost partition (dynamic programme) chooses the segments:
   cost = the profile's price for the segment (so minimum-billing seconds push short shots together) plus
   `--cut-penalty` USD per extra cut (fewer cuts per request = less for the model to get wrong).
   Limits: `input.max_s` (or `max_s_by_res` for the planned resolution), `input.max_cuts`; `input.soft_max_s`
   adds a penalty per second above it (Seedance ~10 s). A single shot over the resolution's limit is planned at the
   model's absolute limit and flagged `over_res_limit` (send it at a lower resolution or on another route).
3. **Length legality**: roll from real handles first (after, then before), reserve `guide.min_tail_frames` after
   the last cut frame (Seedance: 10, because its edit output can come back up to 0.4 s short), then hold-pad up to `input.min_s`
   and the profile's frame grid (`frame_grid: {mult, add}`, e.g. 17k+5 for H3-native, 4n+1 for Wan, 8k+1 for LTX).
   A single shot longer than `input.max_s` stops the plan: split it in Blender, not in the edit.
4. **Guide fps = project fps** (24). A model that needs another rate gets a separate profile and the conform
   step resamples, never the plan.

## Why merge consecutive shots (and when it doesn't matter)

- Seedance: a 1.5 s shot can't be an edit source on its own (>= 4 s); merging same-scene shots keeps every
  padded second real picture. Seedance also claims identity holds across internal cuts of one take.
- H3: it renders each shot separately and bills each at a 5 s minimum, so merging saves only the $0.50 fee per
  request and adds no consistency when you supply your own references. It keeps the bookkeeping small.
- LTX and Wan (here): one shot per request.
- QA verifies every planned cut lands on its frame and that no extra cut appears.

## Cutting back

`conform.py conform`: the take is resampled to the project fps and size. Aspect within 3 %: stretch and
center-crop are both measured against the guide's edges and the better one is kept (H3 768P is 1344x768).
Timing-locked models must match the guide's frame count (tolerance 2, at the tail); more drift stops the stage.
Models that don't lock length (Seedance) are aligned by content: one global frame offset by edge matching, then
every shot's core frames must exist in the take and the first and last shots must agree on the offset
(otherwise the model changed speed). `--retime` is an explicit, reported exception, never for singing shots. Then each shot is cut out by its ledger range; the outer shots also get their roll frames as
handles. `conform.py promote` writes the approved shots' frames with the render's own frame numbers, so the
project's editor applies every transition (dissolves included) unchanged.

## Special cases

| Case | Handling |
|---|---|
| Match cut across two locations (N13 -> N14) | two segments; same framing; QA both sheets side by side |
| On-screen text (N10 slip) | isolated segment; QA OCR; if mangled, composite the slip from the source frames |
| Transformation inside a shot (N12, N13) | isolated; both looks' refs attached; prompt names the exact frame of change |
| Singing close-ups | mouth motion must survive; QA motion check; lip-sync pass only if it does not (see prompting.md) |
| Edit-level transitions (flash, zoom, whip) | not in the guide; the editor adds them after restyle |
