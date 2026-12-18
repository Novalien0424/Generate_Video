---
name: vortex-portal
description: Scout VORTEX website placement, verify demo workflows or capture authorized screen evidence with the Macmini Research Browser.
---

# VORTEX browser evidence

Astra checks the brief and project rules. For demo evidence consult `shared/vortex/PORTAL.md` and capture index as available. Reuse dated evidence where sufficient. [Operator paths](../vortex-operations/SKILL.md) explain the product. [Feature direction](../video-pipeline/references/feature-intros.md) belongs to the editor.

For missing evidence, use the [live capture procedure](references/live-capture.md)
before opening a browser. Give Terra one bounded task on the authorized public page or
demo organization. Keep one operator on the tab. Stay read-only unless the project
explicitly authorizes a named test object. Keep sensitive material local.

## Astra checks the take

File each original separately using a verified absolute path and a safe URL.

```sh
.venv-mv/bin/python skills/vortex-portal/scripts/capture.py \
  --project "$P" --file "$SOURCE" --url "$PAGE" --note "$OBSERVED"
```

[Inspect the indexed take](../video-interaction-mapper/SKILL.md#verify-a-vortex-take). Distinguish pending results, settled candidates and playback. Match filters and check client and camera clocks separately. Cite full IDs, observation dates and exact terms in `FACTS.md` or use dated public sources. Flag translation gaps.

Keep originals out of git and external services. Follow [footage rules](../../../skills/vortex-portal/SKILL.md#footage-is-other-peoples) and explicit project permissions. Distinguish product screens from illustrations in the film’s language. For explicitly requested unredacted footage, verify the indexed original and record its SHA-256. Treat a masked edit separately.
