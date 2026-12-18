---
name: video-interaction-mapper
description: Extract UI interactions, timestamps and evidence frames from a recording for a storyboard, edit or Figma handoff.
---

# Screen recording to storyboard

Probe dimensions, rotation, start time and duration locally. Skim for meaningful changes, then inspect the real input, response and first stable result with [timestamped frames](../video-pipeline/references/review.md#inspect-a-disputed-moment). Separate previous results, loading states and refreshed content. If a trigger is offscreen, label it inferred.

Keep each selected state’s source ID, timestamp, screenshot, visible change and link to the next action. For separate takes, match identifiers and values before joining. Keep capture time, displayed time and edit time distinct. Place annotations on a separate layer using the [picture transform](../video-code-render/references/finishing.md). Check readability and privacy in the delivered crop.

For paired inputs, record the intermediate state after just one changes. Keep the unchanged field visible. A cut from two defaults to two final values under one click can teach an action the product never performed. If the selected day looks identical after two clicks, show which field each click fills.

For an authorized Figma board, use chronological pairs at source aspect ratio, attach native timestamped annotations and inspect the result for clipping and missing fills. If write access is unavailable, deliver the local board and timestamp list and identify the remaining operation. For design-to-video, keep the chosen renderer or consider [HyperFrames](../hyperframes/SKILL.md) for HTML.

## Verify a VORTEX take

After [filing](../vortex-portal/SKILL.md#astra-checks-the-take), use the full ID including suffixes above 99. Choose increasing times from the source file. Example marks from a public FAQ test follow.

```sh
.venv-mv/bin/python skills/codex-harness/take_proof.py --project "$P" --id "$ID" \
  --mark before=2.60 --mark arrow=2.64 --mark visible=2.96 --mark settled=3.20 --out "$NEW_DIR"
```

Inspect `sheet.png` and the motion between marks. `proof.json` binds the original hash, displayed frame times and sheet to this take. Labels are your hypotheses. If only a chevron changes in frame, the answer still needs proof. Reframe and retake within scope or narrow the claim.
