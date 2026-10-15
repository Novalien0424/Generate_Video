---
name: render-to-real
description: Prepare, quote, submit, recover or verify paid fal.ai restyles of CG shots using this repository's job ledger. Use only when the user explicitly asks for a paid fal run (video-generation APIs are opt-in; local video generation is retired).
---

# Paid render to real

Run `.venv-mv/bin/python skills/render-to-real/scripts/<tool>.py --help` from repo root.
Exception: run `qa_face.py` with `~/.venvs/restyle-qa/bin/python` (OpenCV/face dependencies).
`--project` takes the project's `restyle/restyle.json`, not its directory. Begin with
`status.py --project <config>` to reuse existing plans/jobs. Local video generation was retired
on 2026-10-15; this skill runs only on the user's explicit instruction with a quoted, capped batch.

Read only the reference needed for the stage:

| Stage | Shared reference / tools |
|---|---|
| New project | [Project schema](../../../skills/render-to-real/references/project-setup.md) |
| Route and segmentation | [Model profiles](../../../skills/render-to-real/references/models.md), [segmentation](../../../skills/render-to-real/references/segmentation.md); `segment.py`, `guides.py` |
| References and prompts | [Prompting](../../../skills/render-to-real/references/prompting.md); `refprep.py`, `lookdev.py`, `prompts.py` |
| Upload, quote or paid request | [Credentials and spend](../../../skills/render-to-real/references/credentials.md); `quote.py`, `fal_jobs.py` |
| Conform and inspect | [QA](../../../skills/render-to-real/references/qa.md); `conform.py`, `qa.py`, `qa_face.py`, `repair.py` |

Treat saved model prices, endpoint schemas and restrictions as dated evidence: verify the chosen
route and calibrate live pricing before finalizing a quote. Prepare exact requests and `BATCH.md`
before asking for the user's cap. Approval covers that frozen scope only; a different model,
resolution or reroll needs a new quote. Image generation and lip-sync submits also spend money.

Submit once per job. An interrupted/ambiguous submit is an unknown outcome: recover using
request history or request ID. Only abandon after history and dashboard show no request;
never use a retry to resolve uncertainty. Credentials stay in owner-only ignored `.env` or
Keychain, loaded by the harness; never echo them into chat or command arguments.

Keep every take on the film clock. Timing-locked output permits at most ±2 frames; otherwise
align by content without silent retiming, especially for singing. Composite text locally.
Inspect framing, identity and mouth motion before promotion; preserve prior takes. Rebuild
through the project's editor and the `video-pipeline` audio/verification contract.
