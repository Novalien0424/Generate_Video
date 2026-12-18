---
name: higgsfield
description: Connect, quote, generate or recover requested Higgsfield images and video, including character sheets and shot previs.
---

# Higgsfield

Read the [project contract](../../../skills/opus-video-pipeline/references/project-contract.md).
For live operations, use the [shared tool table](../../../skills/higgsfield/SKILL.md#tools). The contract governs approval, timing and delivery.
Higgsfield runs only when the user names the service. A model name by itself may refer
to a different provider. Exclude MiniMax H3 and local video generation.

Discover live tools and use their returned schemas. [Connect Higgsfield in Codex](references/connection.md) only for requested account setup. Website credits, developer API funds and fal jobs have separate authorizations.

## Prepare, authorize and inspect

1. Describe the subject’s action, the camera move and the final pose against the approved clock. Use the
   shared [MAGI-2](../../../skills/higgsfield/references/magi-2.md),
   [anime](../../../skills/higgsfield/references/anime.md),
   [Blender previs](../../../skills/higgsfield/references/previs.md) and
   [music video](../../../skills/higgsfield/references/music-video.md) guides as needed.
2. Get a live estimate for the exact requests. Show the models, durations, resolutions,
   reference roles, credits per request and total, and proposed USD cap with its pricing
   basis. Cover charged sheets, plates, video and intended retakes. Check available
   credits and obtain approval for the quoted scope and USD cap before the first paid
   call. A credit balance by itself cannot establish a USD cap. Upload only source
   media approved for this provider. Keep signed upload URLs out of project notes.
3. Submit with the approved parameters or quote reference where supported. Save job
   IDs, prompts, quote references and credits. Check job history after an uncertain
   response before considering another request. Confirm actual balance changes and
   any refunds. Changes that exceed the approved scope need a fresh quote.
4. Download and decode each candidate. Inspect the contact sheet and moving shot with
   `.venv-mv/bin/python skills/higgsfield/scripts/look_at_take.py TAKE.mp4`.
   Compare start, contact, fastest motion and exit to the guide. Watch identity, silhouette, weight and occlusion between the keys. Keep the master
   audio and timing, composite exact text and graphics locally, then verify the
   final edit. Preserve prior takes.
