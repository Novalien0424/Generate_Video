# Guarded Codex ElevenLabs batches

Start from the [example manifest](../assets/batch.example.json). The helper preserves
each item's clean text and prepends the listed tags. For performance and request limits
see [V4 direction and timing](v4-direction.md). Use the same output directory on resume.

```sh
PY=.venv-mv/bin/python
VOICE=skills/codex-harness/elevenlabs_voice.py
D="$P/work/elevenlabs"
"$PY" "$VOICE" check-env
"$PY" "$VOICE" plan --batch "$D/batch.json" --usd-per-1k "$RATE" \
  --rate-date "$RATE_DATE" --rate-source "$RATE_SOURCE" --out "$D/plan.json"
```

`check-env` is an offline presence and permissions check. Set RATE, RATE_DATE and
RATE_SOURCE to the verified rate, date and HTTPS source for the quoted batch.
After the applicable user approval, record this in `approval.json`:

```json
{
  "plan_sha256": "DIGEST_FROM_PLAN",
  "demo_approved": true,
  "user_confirmation": "Actual user approval covering this batch and its estimate ceiling",
  "max_usd": "0.25"
}
```

Set `demo_approved` to true only for actual acceptance. If the user gave explicit
production authorization without separately accepting a demo, record that accurately
with `production_authorized: true`, the actual `user_confirmation`,
`authorization_basis`, and `demo_approved: false`. Include the project brief
reference when using an applicable standing approval. Record the plan digest and
finite USD estimate ceiling in every case. Quotes are valid for seven days in this
helper. Obtain fresh authorization when a changed quote exceeds the existing scope.

```sh
"$PY" "$VOICE" generate --plan "$D/plan.json" \
  --approval "$D/approval.json" --out-dir "$D/takes"
```

Resume with the same plan, approval and output directory after a clean stop. The
helper verifies completed files and stops at any uncertain request. The shared
`el.py history` command can look up recent requests by ID or by voice for comparison
with text and time. If there is a unique match, save recoverable audio to a separate
path. The guarded helper has no command to clear or reconcile an uncertain entry.
Preserve its reservation and records while recovering. Quote any replacement
separately against the remaining budget.

Each take has an MP3 plus `<id>.alignment.json` with raw and normalized timing.
`el.py captions` can take that sidecar directly through a timeline entry with `id`,
`json` and `start` in seconds. For `voice_qa.py`, derive a separate `<id>.json`
beside the MP3 with `clean_text`, `synthesis_text` and `clean_timing` from
`el.py`'s `map_alignment(alignment, clean_text)`. Verify mapped coverage and
timestamps against the approved transcript and keep the original sidecar.
