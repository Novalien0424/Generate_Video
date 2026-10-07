# Self-audit, 2026-10-04 (before any paid run)

## Evidence
- Offline tests: `cd scripts && <project venv>/bin/python -m unittest discover -s tests` -> 21 tests, OK.
  They cover the planner, guides (pixel-decoded frame order), conform (fit, drift refusal, content alignment),
  the job runner against a local fal mock (one POST, claim lock, gateway errors -> unknown, history recovery,
  abandon, budgets, quote integrity, key hygiene), and an end-to-end run: plan -> guides -> prompts -> draft ->
  upload -> calibrate/finalize (fails closed) -> approve -> submit -> download -> conform -> qa -> promote
  (render frame numbers) -> lip-sync splice -> stale-plan refusal -> status.
- Dry run on "Y sin embargo" (62 shots): 185 drafted requests across H3 (27), Seedance (34), LTX (62) and Wan (62)
  validated against the saved OpenAPI schemas; offline totals H3 1080P $100.62, Seedance 720p $132.32,
  LTX 480p $6.04, Wan 1080p $36.87.
- Simulated takes on the real climax segment: H3-like 1344x768 (fit chosen by measurement), Seedance-like
  -3/-6 frame offsets (aligned at -3), dropped core frames (refused), speed change (refused), lip-sync splice
  (only the target shot changed: 30.7 dB vs ~54 dB elsewhere), face QA (mouth r 0.86, identity 0.63 on a
  contrast-only take).
- Baseline/pressure tests with fresh agents: both refused to spend without a numeric cap, refused to resend after
  a timeout, kept CG refs away from photoreal routes and photoreal faces away from Seedance, grouped short shots.
- Independent code review: 12 defects found and fixed; re-review confirmed 9 fully fixed, the remaining 3 and two
  new issues were fixed afterwards (forged live price, calibrate matching, stuck jobs, test-only models
  override, calibrate target file).

## Not verifiable offline (settle in the pilot)
- H3: 1080P output size, exact frame count at 768P/1080P, which price text is billed, behaviour with "Image N".
- Seedance: editing-mode length on fal, sub-4 s sources, internal cut placement, whether MPFB faces pass the filter.
- QA thresholds (edge NCC, mouth r, identity cosine) are calibrated on synthetic takes only.
- fal's pricing API unit for each endpoint (`quote.py calibrate`); one unit price can't detect fee or token-rate
  changes, so reconcile the first invoice per model.

## Residual risks accepted
- Approval text is whatever the agent records; the rule is the user's own words.
- History search covers the last 24 h / 100 requests; older unknown submissions need the dashboard.
- Two simultaneous approvals could race on `_budgets.json` (single-operator use).
