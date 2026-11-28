---
name: render-to-real
description: Use ONLY when the user explicitly asks for a paid fal.ai run (video-generation APIs are opt-in per the 2026-10-15 policy) to turn Blender or other 3D renders, animatics or previz shots into photoreal live-action video through fal.ai video models (MiniMax H3 Max 3d-to-video, Seedance 2.5, LTX render-to-real, Wan, Kling), when a cut film must be split into model-legal requests and cut back frame-exactly, when preparing restyle prompts or reference images, or when quoting, submitting, recovering, conforming, lip-syncing or checking paid fal video jobs.
---

# Render to real

Blender owns timing, camera and blocking; the video model only replaces the look. Two invariants: every frame
stays on the film's clock, and every dollar is quoted and approved before it is spent.

Scripts in `scripts/` (Python 3.10+; run with the project venv, which has numpy and Pillow; ffmpeg on PATH;
`qa_face.py` runs with `~/.venvs/restyle-qa/bin/python`). Every script has `--help`. Project files live in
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

Read before acting: [models.md](references/models.md) (routes, limits, prices, API), [prompting.md](references/prompting.md),
[segmentation.md](references/segmentation.md), [qa.md](references/qa.md), [credentials.md](references/credentials.md).

## Pilot before the film (each step needs its own quote and approval)

0. With the user's key stored: `fal_jobs.py key-check`, then `quote.py calibrate --model M` for each model in the
   pilot; compare the live unit price with the profile and `--accept` only if they agree. Quotes fail closed
   until a profile is calibrated.
1. Lookdev refs for the hero look (+ the looks the pilot needs); the user picks.
2. Anchors for the pilot segments; pick by edge PSNR (>= 17 dB) and eye.
3. The same 2-3 segments (a singing close-up, a two-person wide, a short-shot run) on H3 at 480P, Seedance 480p
   draft (after a one-face filter bisect), LTX 720p. Measure frames, fit, cuts, mouth, identity.
4. Read the first real invoice; fix the H3 price variant in its profile; recalibrate QA thresholds.
5. Route each scene, then quote the film at delivery resolution.

## Rules

- **Spend:** only `submit` costs money (plus repair submits), and only for a job whose frozen quote the user
  approved in their own words with a USD cap. One cap over several batches (plates + video): `approve --budget
  NAME`. A key in the Keychain is not permission. More takes, another model, a higher resolution or a re-roll
  after review = a new quote. If the user's request can't run as asked (e.g. a photoreal face for Seedance),
  ask one concrete A/B question with prices before spending.
- **One POST per job.** Timeout or dropped connection = unknown outcome: `fal_jobs.py recover --search` (request
  history, exact input), the dashboard, or `--request-id`. Never submit the same job again, even when asked.
  Only when the search and the dashboard show no request: `fal_jobs.py abandon` (releases its budget), then a
  new job and a new quote.
- **References follow the model:** H3/LTX/Wan need approved photoreal refs and a look plate of the *same* set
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
| Expecting H3 merging to save money | H3 bills each shot >= 5 s; merging saves only the 0.50 USD request fee |
| Photoreal anchor as a Seedance reference | Refused upstream; use a face-free plate from `lookdev.py plates` |
| A turnaround sheet as identity reference | One headshot + one figure crop per look (`refprep.py`) |
| Long visual prompt for H3 | Scene intent, <= 2,000 chars (renderer shortens beats) |
| Approving "the batch" without a number | Show `BATCH.md`; record the user's cap |
| Re-rolling a bad-looking take automatically | Report defect and cause; fix input; quote a new take |
| Deleting takes or selections | Keep everything; promote moves old frames to `stale_frames/` |

## Higgsfield (second paid provider, not yet integrated)
Same rule as fal: only when the user names Higgsfield, with a quoted, capped batch. The scripts here speak
fal only; on the first instructed Higgsfield job, add a provider adapter rather than calling it ad hoc.
Facts checked 2026-10-15 (re-verify before quoting):
- Official API `https://api.higgsfield.ai`, header `Authorization: Key <key_id>:<key_secret>`.
- The Python SDK `higgsfield-client` reads `HF_KEY="id:secret"` or `HF_API_KEY` + `HF_API_SECRET`. Keep them in
  the owner-only `.env` (`.env.example`); read them with `opus-video-pipeline/scripts/secret.sh`.
- Jobs: submit → poll `GET /requests/{id}/status` (or webhook). Statuses: queued, in_progress, completed, failed,
  nsfw, canceled.
- A price-estimate endpoint exists; quote from it. Failed or NSFW jobs are not charged.
- Billing: a prepaid API balance, separate from website plans and credits.
- Models via API: Seedance, Kling, Wan, MiniMax, PixVerse, LTX, Higgsfield Soul/DoP, … (the API catalog
  differs from the website's).
- Docs: https://docs.higgsfield.ai/docs/llms.txt

