---
name: elevenlabs-voice
description: Direct and quote ElevenLabs voice takes, recover jobs, align captions, or generate authorized music and effects.
---

# ElevenLabs voice

Follow the [workspace approvals](../../../AGENTS.md) and [project contract](../../../skills/opus-video-pipeline/references/project-contract.md). Use local demos before paid finals, except for an approved series voice. Keep project spending limits.

## Performance

Protect the spoken words in a clean transcript. Direct the change of intent, then place a short tag where it happens. Compare delivery in the scene, including Mandarin and English names, phrasing, breath and the space for the visual response. Use free library previews first. Include paid audition variants and retakes in the quote. [V4 settings](references/v4-direction.md) · [Measured direction](../../../skills/elevenlabs-v4/references/emotion.md)

## Quote and recover

- For new narration use the [guarded batch](references/guarded-batch.md). Quote the voice, tagged character count, takes, verified rate and USD ceiling. Keep the original directory for reservations and resume. Check uncertain calls before a replacement.
- For existing `segments` projects keep their [shared ledger](../../../skills/elevenlabs-v4/references/api.md). `el.py` caps each invocation separately. Reconcile cumulative spend and remaining authorization. Check `history` and recover a matching take before using `resolve`, which marks it lost and permits a new request. Keep unknown charges reserved.
- For shared provider operations use `.venv-mv/bin/python skills/elevenlabs-v4/scripts/el.py --help`. Metered `sfx`, `music` and `forced-align` need authorized scope, `--max-usd` and `--authorized-by`. Reconcile uncertain SFX before retrying. Keep history and credentials private.

Use `voice_qa.py` on compatible takes with cached ASR or `--skip-asr` for signal checks. Listen for spoken tags, mispronunciations and distracting noises. Map timestamps to clean text and rebuild downstream cues, master and [sidecars](../video-pipeline/references/review.md) from the selected takes.
