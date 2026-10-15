# Models on fal for render -> photoreal (verified 2026-10-04)

Full evidence: the project's `restyle/research/MODELS_2026-10-04.md` (schemas, page captures, cost script) and
`PROMPTING_SEGMENTATION_2026-10-04.md`. Profiles in `models/` carry the exact fields, limits and prices, each with
a `verified` block. Re-verify a field with `fal_jobs.py schema --endpoint <id> --out <restyle>/schemas` (free).

## Routes

| Route (profile) | Use for | Timing | Identity refs | Price basis (1080p unless noted) |
|---|---|---|---|---|
| **H3 Max 3d-to-video** (`h3-max-3d2v`) | default for every shot | output length = input ("taken from the video"); camera, trajectories, timing from the video, "not guaranteed" | photoreal, <= 8 images, used for every shot | $0.50/request + per shot max(5, ceil(s)) x $0.16 + tokens over 4,096/shot; ~$100 for 62 shots |
| **Seedance 2.5 edit** (`seedance-2.5-edit`, `task: editing`) | singing close-ups, shots H3 fails | ~input length, may be up to 0.4 s short; conform aligns | **stylized only**: fal refuses photoreal faces in refs (even AI ones); face-free plates OK | tokens on input + output seconds x 0.6; ~$326 at 1080p, ~$132 at 720p |
| **LTX 2.3 render-to-real** (`ltx-render-to-real`, strong-v2) | timing-safe baseline, cheap A/B, fallback | exact: you set num_frames (8k+1) | one photoreal first-frame anchor | $0.0024075/MP; ~$14 at 720p (6 shots > 6 s need 480p) |
| **Wan 2.7 edit-video** (`wan-2.7-edit`) | cheap 1080p cross-check | duration 0 = match input | one reference image | $0.15/s 1080p |
| **H3 Max recast** (no profile yet) | optional identity pass on H3 output, 5-30 s windows | aims to keep motion and cuts | 1-4 photos, 1 per person | $0.45/s 1080p |
| **sync lip-sync v3** (`sync-lipsync-v3`) | mouth repair on singing shots after a failed mouth check | keeps the video | n/a | $8 per minute |
| **Nano Banana Pro edit** (`nano-banana-pro-edit`) | lookdev: refs, anchors, plates (default) | n/a | up to 4 inputs here | $0.15/image (4K x2) |
| **Seedream 5 Pro edit** (`seedream-5-pro-edit`) | lookdev alternative, strongest photoreal push | n/a | | $0.0675/image + $0.0045 per extra input |

Not used: Luma Ray 3.2 v2v (5/10 s outputs only), Kling O3 v2v (input >= 3 s, length undocumented), Happy Horse
edit (input >= 3 s, double billing), id-v2v (keeps the CG likeness), Wan 3.0 reference (loose reference),
Gemini Omni edit (no refs), FLUX-3 edit / Lucy (720p, prompt only), Veo 3.1 (extend only).

## Facts that change decisions

- **H3 bills each shot at a 5 s minimum** (detailed price text; the summary text conflicts, budgets use the higher).
  Merging shots saves only the $0.50 fee, not seconds. Settle which text applies from the first invoice
  (dashboard, or `GET /v1/models/billing-events` with an ADMIN key) and update the profile.
- **H3 768P output is 1344x768** for a 16:9 input (7:4, not 16:9); 1080P size unknown. `conform.py` measures
  stretch vs crop against the guide and keeps the better one. H3 output carries an AAC track; conform drops it.
- **H3 has no seed and no draft**: iterate at 480P; a re-run is a new roll and a new quote.
- **Seedance via fal refuses photoreal faces in references** (BytePlus rule; dated logs on fal). Stylized MPFB
  faces should pass; bisect once with one face + one plate at 480p, 4 s (refused inputs are not billed).
- **Seedance editing needs >= 4 s sources** (BytePlus); the planner pads with real handles, then holds.
- **Seedance `draft: true`** gives a 480p preview + `draft_id`; `draft/complete` re-renders at 1080p within 7 days
  and is billed again at the 1080p rate.
- **LTX 720p tops out near 6 s**, 480p near 15 s; a request over the cap returns 422 (422s can be billed).
- **fal has no documented per-key spend cap.** Prepaid credit is the hard cap; load only the planned budget.
  Concurrency starts at 2 running requests per account (queued requests wait, never drop).

## API mechanics (what `fal_jobs.py` does)

- Auth: `Authorization: Key <FAL_KEY>`; an **API-scope** key is enough for everything here.
- Submit `POST https://queue.fal.run/<endpoint>` once; keep the returned `status_url`, `response_url`, `cancel_url`.
  Status `GET <status_url>?logs=1` (IN_QUEUE / IN_PROGRESS / COMPLETED); result `GET <response_url>`;
  cancel `PUT <cancel_url>`. 5xx and queue time are never billed; a 422 can be.
- Upload: `POST https://rest.fal.ai/storage/auth/token?storage_type=fal-cdn-v3` -> token; `POST <base_url>/files/upload`
  with that token (<= 100 MB) -> `access_url`; fallback `rest.fal.ai/storage/upload/initiate` + PUT.
  Inputs are uploaded with a 30-day lifetime; outputs are downloaded at once.
- Recovery: `GET https://api.fal.ai/v1/models/requests/by-endpoint?endpoint_id=..&expand=payloads` (last 24 h) is
  searched for the job's exact input (`fal_jobs.py recover --search`).
- Pricing API (`/v1/models/pricing`) and estimate API need a key; their unit prices can't express H3 minimums or
  Seedance tokens, so `pricing.py` computes estimates and the live unit price is a tripwire: `quote.py calibrate
  --model M --accept` records it once per profile, and every later quote stops if fal's unit price changed.
- Gateway errors (408/409/429/5xx) and non-JSON answers on submit leave the job `submission_unknown` (it may be
  queued and billed); only clean 4xx rejections are `submit_rejected`. `abandon` always needs a clean history
  search or the user's dashboard confirmation. Submits take an exclusive `claim.lock` first.
- H3 with no reference images auto-generates 2 ($0.10 each + tokens): the harness sends
  `max_generated_reference_images` explicitly and prices it; better, give every H3 segment an anchor.
