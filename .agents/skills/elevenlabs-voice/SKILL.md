---
name: elevenlabs-voice
description: Direct expressive ElevenLabs narration for videos, prepare emotion-tagged takes and quotes, and generate approved Eleven v4 speech with timing. Not for video generation, music, voice cloning or unapproved spend.
---

# ElevenLabs voice direction

Pair with `video-pipeline`; it retains story approval, audio timing, mixing and delivery.
Read the [project contract](../../../skills/opus-video-pipeline/references/project-contract.md).
Read [V4 direction and API notes](references/v4-direction.md) before preparing a new voice batch.
Executable: `skills/codex-harness/elevenlabs_voice.py`; Python: `.venv-mv/bin/python`.

## Choose and direct

- Confirm current official model docs before a new batch. Pin `eleven_v4` for this workflow;
  V4 is a model name, not a `/v4` API path. Do not silently substitute another model/provider.
- Preserve the approved spoken words, numbers, terminology and protected passages. Keep clean
  transcript text separate from performance tags; never send stage directions into subtitles.
- For Taiwan Mandarin, select a consented/licensed Taiwan-accent Mandarin voice and test it with
  the actual Chinese/English mix. `language_code: zh` is not a Taiwan-accent guarantee.
- Build a restrained arc: curious opening → clear explanation → considered contrast → confident
  close. Use one intention per short semantic segment, not excitement everywhere. Avoid laughter,
  whispering and sound-effect tags unless the story calls for them. Follow `speak-human-tw` for prose.
- V4-specific settings take precedence over generic TTS examples: use Stability and Similarity;
  do not port Speed/Style sliders, speaker-boost assumptions, SSML or V3's preset restrictions.
  Pace through wording, punctuation and tested voice-direction tags, never time-stretch the voice.

## Prepare without spending

`check-env` reports presence/placeholder/permissions only; no key value or authentication attempt.
Keys belong in exported `ELEVENLABS_API_KEY`, owner-only repo `.env`, or the existing Keychain
resolver. Never put them in manifests, command-line arguments, logs or skill assets.

```sh
PY=.venv-mv/bin/python
VOICE=skills/codex-harness/elevenlabs_voice.py
$PY "$VOICE" check-env
$PY "$VOICE" plan --batch "$P/work/elevenlabs/batch.json" \
  --usd-per-1k 0.08 --rate-date YYYY-MM-DD \
  --rate-source https://elevenlabs.io/pricing/api --out "$P/work/elevenlabs/plan.json"
```

The rate is an example, not a standing quote. Check current account/model/voice charges first.
Start from [batch.example.json](assets/batch.example.json), replacing the voice placeholder.
The helper keeps input text intact and prepends tags only; split at semantic boundaries for
changes within a scene. It supports single-voice TTS, not the separate dialogue endpoint.

## Authorize, generate, evaluate

1. The user must explicitly accept the free/local demo. This skill request, an API key and an
   agent's review do not count. Quote the exact candidate voices, tagged characters, takes,
   price assumptions and USD ceiling. Paid blind A/B samples need their own approved batch.
2. Only after the user's actual approval, record it in `approval.json` using the schema below.
   Never fabricate acceptance. A plan digest binds approval to text, tags, voice, settings and rate.
   A later explicit instruction to proceed with paid final production takes precedence over
   the demo/voice-choice checkpoints. Record `production_authorized: true`, the actual
   `user_confirmation` and an `authorization_basis`; leave `demo_approved: false` if the
   user did not literally accept a demo. Keep the plan digest and finite USD cap. Never
   reinterpret credentials, silence or a research request as production authorization.
3. Run `generate` once. No automatic retries, fallback voices, new takes or "free" regenerations.
   An uncertain request reserves its estimated cost and blocks resume; inspect provider history
   and save/recover that result before considering a separately approved replacement request.

```json
{
  "plan_sha256": "DIGEST_FROM_PLAN",
  "demo_approved": true,
  "user_confirmation": "Actual user approval of this exact batch and USD ceiling",
  "max_usd": "0.25"
}
```

```sh
$PY "$VOICE" generate --plan "$P/work/elevenlabs/plan.json" \
  --approval "$P/work/elevenlabs/approval.json" --out-dir "$P/work/elevenlabs/takes"
```

The local guard enforces the quoted estimate, not an account-wide/provider billing ceiling.
Resolve taxes, voice surcharges and account limits before treating the quote as a spend cap.
Keep one output directory/ledger per approved batch; moving it is not permission to rerun it.

4. Compare the same words in neutral and directed takes, blind-label audio A/B, and have the
   user choose. Listen for accent drift, English names, omitted words, spoken tags, unintended
   effects, emotion and pacing. ASR/signal checks cannot certify naturalness. Quote the full
   chosen-voice batch separately; do not replace the current film on a sample approval.
5. Retain raw takes, request IDs, payload/price digest, clean transcript and alignment. Measure
   new durations and rebuild the pipeline's master/cues/captions; old Edge timestamps no longer
   apply. Map timing to the clean text explicitly and check complete coverage before rendering.
   Follow the pipeline's delivery/cleanup routine; source takes and ledgers are not scratch.

Validation boundary: offline tests cover request construction, preservation, spend gates,
resume and secret handling. They do not prove live model access, billing or Taiwan voice quality.
