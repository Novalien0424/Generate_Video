---
name: render-to-real
description: Plan, quote, submit, recover or conform explicitly requested fal video restyles, including reference plates and face or lip-sync QA.
---

# fal render to real

Follow the [project contract](../../../skills/opus-video-pipeline/references/project-contract.md). Keep the renderer, blocking, cuts and audio clock. For a new fal project or pilot, use the [shared workflow](../../../skills/render-to-real/SKILL.md). Use [Higgsfield](../higgsfield/SKILL.md) for that provider. Exclude local video generation and MiniMax H3.

Run `.venv-mv/bin/python skills/render-to-real/scripts/<tool>.py --help` from repo root.
For an existing restyle, begin with `status.py --project "$P/restyle/restyle.json"` to reuse plans and jobs. Use the face-QA environment in the QA guide when running `qa_face.py`.

| Stage | Shared instructions |
|---|---|
| New restyle config | [Project schema](../../../skills/render-to-real/references/project-setup.md) |
| Model, segmentation and guides | [Model profiles](../../../skills/render-to-real/references/models.md), [segmentation](../../../skills/render-to-real/references/segmentation.md) |
| References and prompts | [Prompting](../../../skills/render-to-real/references/prompting.md) |
| Upload, quote, approve and recover | [Credentials and spend](../../../skills/render-to-real/references/credentials.md) |
| Conform, face checks and repair | [QA](../../../skills/render-to-real/references/qa.md) |

- Treat saved schemas, prices and model restrictions as dated evidence. Before a live quote,
  calibrate the selected model with `quote.py calibrate` and compare the live unit price to the
  profile before accepting it. Use the saved OpenAPI schema for the exact endpoint.
- Use `quote.py draft`, authorized upload of the selected project media, then
  `quote.py finalize` to write `BATCH.md`. Offline quotes are planning estimates.
  Upload only media approved for fal. Obtain the user's approval of the frozen batch and
  its USD cap. Save their words with `fal_jobs.py approve --message-file … --cap …`. Image
  generation and lip-sync submits count. Added requests, higher resolution or a reroll
  need a new quote. A named budget can track several approved batches under one cap.
- Submit once per job. Resume with `status` or `recover --search` or `recover --request-id` and
  download the recovered result. For `abandon`, keep evidence from history and the
  user's dashboard confirmation with the job using `--reason` and `--confirmed`.
  Preserve job and take records. Let the harness resolve credentials and keep
  signed asset URLs out of shared notes.
- Conform on the film clock. Timing-locked sources have a two-frame default
  input tolerance. Check zero drift and planned cuts after conform. Align other
  takes by content without silent retiming. Preserve singing timing and composite
  text locally. Compare framing, planted contacts, occlusion and identity during the fastest move. Inspect mouth motion across phonemes and both sides of each cut, then verify the rebuilt film
  with the pipeline's audio.
