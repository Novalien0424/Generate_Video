---
name: render-to-real
description: Use only when the user explicitly asks for a paid fal.ai run. Turns Blender or other 3D renders, animatics or previz shots into photoreal live-action video through fal.ai video models (Seedance, LTX, Wan). Splits a cut film into model-legal requests and cuts the takes back frame-exactly, prepares restyle prompts and reference images, and quotes, submits, recovers, conforms, lip-syncs and checks paid fal jobs.
---

# Render to real

Blender owns timing, camera and blocking; the video model only replaces the look. Two invariants: every frame
stays on the film's clock, and every dollar is quoted and approved before it is spent.

Scripts in `scripts/` (Python 3.10+; run with the project venv, which has numpy and Pillow; ffmpeg on PATH;
`qa_face.py` runs with `~/.venvs/restyle-qa/bin/python`). Every stage script has `--help`; `refprep.py`,
`pricing.py` and `r2r_common.py` are libraries the others import. Project files live in
`<project>/restyle/`: `restyle.json`, `bible.json`, `beats.json` ([project-setup.md](references/project-setup.md)).
Model contracts: `models/<id>.json`, each with a dated `verified` block.
Shot IDs (N10–N16, HY26), the 62-shot counts and the film totals in these files come from the first film,
*Y sin embargo* (offline dry run, 2026-10-04); read them as examples.

## Stages

| # | Stage | Command | Cost |
|---|---|---|---|
| 0 | Where am I | `status.py --project P` | free |
| 1 | Segment shots into requests | `segment.py --project P --model M [--resolution R]` -> `plans/M.json/.md` | free |
| 2 | Guide videos + stills | `guides.py --project P --plan PLAN --resolution R` | free |
| 3 | Look development: photoreal refs, then anchors (`--frame first` for LTX), face-free plates (Seedance) | `lookdev.py refs / anchors / plates / score / approve` | image jobs |
| 4 | Prompt packs + lint; the user reviews `PROMPTS.md` | `prompts.py --project P --plan PLAN` | free |
| 5 | Exact requests, upload, price | `quote.py draft` -> `fal_jobs.py upload` -> `quote.py finalize` -> `BATCH.md` | free |
| 6 | Approve (user's words + cap), submit once, fetch, back up | `fal_jobs.py approve / submit / status / download / backup` | **paid at submit** |
| 7 | Cut back, check, look, promote | `conform.py conform` -> `qa.py` (+ `qa_face.py`) -> user -> `conform.py promote` | free |
| 7b | Mouth repair where the mouth check fails | `repair.py lipsync-draft / lipsync-apply` (vocal stem) | paid |
| 8 | Rebuild the film | the project's editor (`assemble.py --src restyled`), mux, verify | free |

| File | Read when |
|---|---|
| [models.md](references/models.md) | choosing a route, a limit or a price; what `fal_jobs.py` sends |
| [segmentation.md](references/segmentation.md) | planning or cutting back (stages 1 and 7) |
| [prompting.md](references/prompting.md) | writing `bible.json`, `beats.json` or an override (stage 4) |
| [qa.md](references/qa.md) | reading a QA verdict or reviewing a take (stage 7) |
| [credentials.md](references/credentials.md) | storing or checking the key; how approval and budgets are recorded |

## Pilot before the film (each step needs its own quote and approval)

0. With the user's key stored: `fal_jobs.py key-check`, then `quote.py calibrate --model M` for each model in the
   pilot; compare the live unit price with the profile and `--accept` only if they agree. Quotes fail closed
   until a profile is calibrated.
1. Lookdev refs for the hero look (+ the looks the pilot needs); the user picks.
2. Anchors for the pilot segments; pick by edge PSNR (>= 17 dB) and eye.
3. The same 2-3 segments (a singing close-up, a two-person wide, a short-shot run) on Seedance 480p draft
   (after a one-face filter bisect) and LTX 720p. Measure frames, fit, cuts, mouth, identity.
4. Read the first real invoice against the quote; correct the profile where they differ; recalibrate QA
   thresholds.
5. Route each scene, then quote the film at delivery resolution.

## Rules

- **Spend:** only `submit` costs money (plus repair submits), and only for a job whose frozen quote the user
  approved in their own words with a USD cap. One cap over several batches (plates + video): `approve --budget
  NAME`. A key in the Keychain is not permission. More takes, another model, a higher resolution or a re-roll
  after review = a new quote. If the user's request can't run as asked (e.g. a photoreal face for Seedance),
  ask one concrete A/B question with prices before spending.
- **One POST per job.** Timeout or dropped connection = unknown outcome: `fal_jobs.py recover --search` (request
  history, exact input), the dashboard, or `--request-id`. Do not POST a job whose outcome is unknown a second
  time: it may already be queued and billed. If the user asks for a retry, run `recover` first and show them
  what it found. Only when the search and the dashboard show no request: `fal_jobs.py abandon` (releases its budget), then a
  new job and a new quote.
- **References follow the model:** LTX and Wan need approved photoreal refs and a look plate of the *same* set
  (CG character renders are refused by the lint). Seedance on fal refuses photoreal faces: stylized face crops
  + face-free plates only.
- **Timing:** timing-locked takes must match the guide's frame count (+-2); others are aligned by content and
  must keep every shot's core frames at one offset. No silent retiming; never retime singing shots.
- **Fields never transfer between endpoints:** every request is validated against the saved OpenAPI schema.
- **Text on screen is composited, never generated.**
- The key lives in the owner-only, git-ignored `.env` named by `restyle.json` (`FAL_KEY=`) or the Keychain; the agent
  never reads that file into the conversation, prints the key, or puts it on a command line.

## Common mistakes

| Mistake | Instead |
|---|---|
| One request per 1.5 s shot on Seedance | `segment.py` merges same-scene shots to reach the 4 s edit minimum |
| Photoreal anchor as a Seedance reference | Refused upstream; use a face-free plate from `lookdev.py plates` |
| A turnaround sheet as identity reference | One headshot + one figure crop per look (`lookdev.py` and `prompts.py` prepare them through `refprep.py`) |
| Approving "the batch" without a number | Show `BATCH.md`; record the user's cap |
| Re-rolling a bad-looking take automatically | Report defect and cause; fix input; quote a new take |
| Deleting takes or selections | Keep everything; promote moves old frames to `stale_frames/` |

## Higgsfield
Generation on Higgsfield goes through its MCP server: the `higgsfield` skill. Its REST API is a separate
prepaid balance (a key id and secret from its API console; not in `.env.example`) that these scripts do not speak; on the first
instructed API job add a provider adapter here instead of calling it ad hoc. API facts as checked 2026-10-15
(re-verify before quoting): base `https://api.higgsfield.ai`, header `Authorization: Key <key_id>:<key_secret>`;
the Python SDK is `higgsfield-client`; submit, then poll `GET /requests/{id}/status` (queued, in_progress,
completed, failed, nsfw, canceled); a price-estimate endpoint exists; failed and NSFW jobs are not charged; the
API's model catalog differs from the website's. Docs: https://docs.higgsfield.ai/docs/llms.txt

