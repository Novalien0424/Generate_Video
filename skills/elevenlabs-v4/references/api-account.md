# ElevenLabs API: pricing, quota, rate limits, errors

Holds §5 Pricing, credits, quota and §9 Rate limits, errors, retries, retention. `[Sn]` sources are in `api-sources.md`; conventions (UNVERIFIED, CONFLICT) are in `api.md`.

## Contents

- 5. Pricing, credits, quota
  - 5.1 Plans and credits [S11, S12, S13]
  - 5.2 Free quota-reading endpoints [S14, S15]
  - 5.3 Estimating a ~12-min zh-TW narration (my arithmetic, UNVERIFIED rates)
  - 5.4 Provider-side spend caps
- 9. Rate limits, errors, retries, retention

## 5. Pricing, credits, quota

### 5.1 Plans and credits [S11, S12, S13]
- Monthly credits:

  | Plan | Credits |
  |---|---|
  | Free | 10k |
  | Starter | 30k |
  | Creator | 121k |
  | Pro | 600k |
  | Scale | 1.8M (3 seats) |
  | Business | 6M (10 seats) |

  Credits are shared across products [S11].
- In the UI, TTS costs 1 credit per character. "Generations made via API are discounted" [S38, S47].
- The API pricing page says "API usage is billed in US dollars, not credits" [S10]. It shows per-plan v4 inclusions
  equal to the plan fee at $0.08/1k: Free 10k, Starter 75k, Creator 275k, Pro 1,238k, Scale 3,738k and Business
  12,375k v4 characters [S10].
  - The exact credits-per-character for v4 API calls on each plan is **not published** (UNVERIFIED).
  - Measure it with the `character-cost` header and the `character_count` delta.
- Rollover: up to 2 months of unused credits while you stay on the same plan. A downgrade or cancellation forfeits
  them. The Free plan gets no rollover [S11, S12].
- Pay-as-you-go [S13]:
  - Prepaid, minimum $5, and expires after 12 months.
  - Used **after** subscription credits run out.
  - Optional monthly spend cap.
  - Service pauses at $0, with no overage.
  - Legacy usage-based billing still exists on old plans.
- Commercial use requires a paid plan. The Free plan is non-commercial and needs attribution [S12].
- No free regenerations through the API. The two free regenerations exist only on the website [S46].
- A request priced under one credit costs one credit (changelog check 2026-11-13).
- Some Voice Library voices carry a legacy **custom-rate credit multiplier**, e.g. 2×. Check `rate`/`fiat_rate` in
  library results [S17, S47].

### 5.2 Free quota-reading endpoints [S14, S15]
`GET /v1/user/subscription` returns these fields:
- `tier`, `status` (`trialing|active|incomplete|past_due|free|free_disabled`)
- `character_count` (used this period) and `character_limit`
- `next_character_count_reset_unix`, `billing_period`, `character_refresh_period`, `currency`
- `can_extend_character_limit`, `max_credit_limit_extension` (`"unlimited"`, `0` or int)
  - `allowed_to_extend_character_limit` and `max_character_limit_extension` are deprecated
- `current_overage`, `voice_slots_used`, `voice_limit`, `professional_voice_*`
- `can_use_instant_voice_cloning`/`can_use_professional_voice_cloning`, `open_invoices`, `next_invoice`,
  `pending_change`

Notes:
- The response has **no PAYG balance field**.
- Remaining included quota = `character_limit − character_count`. The values appear to be in **credits** despite the
  field names (UNVERIFIED).

`GET /v1/history` and `GET /v1/history/{id}`:
- An item includes `request_id`, `model_id`, `voice_id`, `text`, `settings`, `character_count_change_from/to`,
  `alignments{alignment, normalized_alignment}` and `output_format` [S15].
- **Music and SFX generations are not in history and cannot be retrieved through the API** [S15]. Save them at once.

Recovering an uncertain TTS request:
1. List with `source=TTS`, `voice_id`, `date_after_unix`.
2. Match on `request_id` when the error body gave one, else on text and time (the ledger learns the id only
   from a completed response).
3. Fetch `/history/{id}/audio`. The alignment is in the item JSON.
4. `el.py resolve --billed | --not-billed` closes the ledger entry; `tts --only ID` then takes the segment again
   (el.py does not rebuild a take from a history item).

History can lag a fresh generation slightly (old blog, UNVERIFIED today).

Cost of these reads: the docs state no credit charge for these GETs and describe them as account reads. Treat them as
free. The docs do not say so explicitly; still UNVERIFIED.

### 5.3 Estimating a ~12-min zh-TW narration (my arithmetic, UNVERIFIED rates)
- The official "1k chars ≈ 1 min" heuristic is English-based [S10]. Mandarin narration runs about 240–300 Han
  characters per minute (my estimate), so 12 min ≈ 3,000–3,600 characters before tags.
- At $0.08/1k one full pass is about **$0.25–0.30**. Three takes of every segment plus tags still come to about $1.
- CJK billing per character (1 vs 2) is **UNVERIFIED**; one third-party vendor counts CJK as 2. Bill from the
  `character-cost` header of the first approved request, not from `len(text)`. What the header measured in
  production is in `SKILL.md`, "Costs and environment".

### 5.4 Provider-side spend caps
API keys support [S48]:
- **scope restriction** (limit the endpoints a key can reach)
- a **credit quota** per key
- IP allowlisting
- expiry from 15 min to 30 days on user keys, and 15 min to 90 days on service-account keys (2026-10-26) [S54]

A per-member monthly credit limit is set with `PUT /v1/workspace/members/{user_id}/usage-limit`; personal limits count
API-key usage since 2026-11-09 [S56].

A dedicated key scoped to TTS, user and history reads, with a credit quota equal to the approved batch, gives a real
**provider-side ceiling**. The local helper's guard is client-side only. PAYG also has an optional monthly spend cap
[S13]. History downloads need the `speech_history_read` scope (2026-11-02) [S55], so a scoped key used with
`el.py history --download` must include it.

---

## 9. Rate limits, errors, retries, retention
- Concurrency by plan [S1, S27]:

  | Plan | Concurrency |
  |---|---|
  | Free | 2 |
  | Starter | 3 |
  | Creator | 5 |
  | Pro | 10 |
  | Scale | 15 |
  | Business | 15 |

  - The table is labelled "Multilingual v2"; Flash limits are double. **v4 is not listed** (UNVERIFIED which column
    applies).
  - Over the limit, requests queue at about +50 ms of latency; Enterprise is best-effort [S1].
  - Headers `current-concurrent-requests`/`maximum-concurrent-requests` [S1].
  - Free+PAYG gets Starter-level concurrency (3) [S13].
  - Since 2026-11-09, SFX concurrency is 4 (Free, Starter), 6 (Creator, Pro) and 8 (Scale, Business), with HTTP 429
    above it; Music is 2 on Starter–Pro [S56, S1].
- Error envelope: `{"detail": {type, code, message, status (legacy), request_id, param}}` [S26].

  | HTTP | Type | Codes |
  |---|---|---|
  | 400 | `validation_error` | `text_too_long`, `invalid_voice_settings`, `unsupported_model`, `invalid_output_format`… |
  | 401 | `authentication_error` | `invalid_api_key`… |
  | 402 | `payment_required` | `insufficient_credits` |
  | 403 | `authorization_error` | `feature_not_available`, `subscription_required`, `voice_access_denied`, `model_access_denied` |
  | 404 | `not_found` | `voice_not_found`, `history_item_not_found` |
  | 422 | validation | |
  | 429 | `rate_limit_error` | `rate_limit_exceeded`, `concurrent_limit_exceeded`, `system_busy` |
  | 500/503 | | |

- **CONFLICT on code names:** the help center uses `quota_exceeded` (400/401 page) and `too_many_concurrent_requests`
  [S27, S28]. Handle both name sets.
- Retry guidance [S26, S27]:
  - Rate limit: exponential backoff.
  - Concurrency: wait for in-flight requests to finish.
  - `system_busy`: "Generally, if you retry the request, it will succeed".
  - Whether a rejected 429 or 5xx is billed is **UNVERIFIED**. The project rule stands: never retry a paid request
    blindly. First check history for a matching `request_id` or text, and only then decide.
- Logging and retention [S29, S4]:
  - Retention is **on by default**.
  - Zero Retention Mode (`enable_logging=false`) is **Enterprise-only**. It disables history and request stitching, and
    covers `/v1/text-to-speech/*`, text-to-dialogue, `/v1/sound-generation` and the music generation endpoints.
- Keys [S48]:
  - Keys leaked to public GitHub are auto-disabled.
  - Use expiring, scoped keys with a credit quota.
- MCP and skills [S53, S63, S64]:
  - The local MCP server repo (`github.com/elevenlabs/elevenlabs-mcp`) is archived. Add the hosted server to Claude Code
    with `claude mcp add --transport http elevenlabs https://api.elevenlabs.io/v1/mcp`, then `/mcp` for OAuth.
  - Official skills: `npx skills add elevenlabs/skills` (12 skills, MIT, updated 2026-11-26).
  - The hosted MCP has no spend cap (per-tool approval in the client is the only control, and every retry is charged),
    returns signed links that expire in about 2 h instead of saving files, and documents no stitching ids, character
    alignment, forced alignment, stems or isolation. So `el.py` stays the paid path, and the MCP is only for browsing
    or designing voices.
  - `elevenlabs generate-skills` (a CLI that writes `SKILL.md` files offline) [S9 cookbook] could not be verified on
    2026-11-29: UNVERIFIED.
