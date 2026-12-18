# ElevenLabs API: directing emotion with v4

Holds §11 Directing emotion with v4. `[Sn]` sources are in `api-sources.md`; conventions (UNVERIFIED, CONFLICT) are in `api.md`.

## Contents

- 11. Directing emotion with v4: energy only at the peaks
  - 11a. Official audio-tag guidance
  - 11b. Punctuation, emphasis, sentence length, paragraphing
  - 11c. Stability on v4
  - 11d. Emotion map method for a 12-minute lesson (pre-production proposal, superseded by emotion.md)
  - 11e. Consistency when tags change between segments

## 11. Directing emotion with v4: energy only at the peaks

### 11a. Official audio-tag guidance
- **Placement and scope** [S35, S36]:
  - "Place a tag before the words it affects."
  - "When you add a tag, its emotion carries forward across the line, meaning you only need to introduce another tag
    when you want the delivery to shift."
  - Use **one tag per clause or phrase**: "Contrasting tags on the same words can blur the performance."
  - To change emotion mid-sentence, put a new tag before that clause.
- **Implication:** a peak tag keeps colouring later sentences until the next tag. **End every peak with an explicit
  return tag**, e.g. `[calm, even narration]`.
  - How far the effect carries across *requests* is undocumented. With stitching, the next request is conditioned on
    the previous audio (inference, UNVERIFIED), so open every segment with its baseline tag.
- **Combining:** put several directions in one bracket separated by commas, e.g. `[whispering, playful]` or
  `[nervous, trying to sound confident]` [S35].
  - Descriptive natural-language tags work: `[Quiet, measured narration]`, `[Warm, conversational tone]`,
    `[Building tension, measured pace]`, `[Gentle pause, then quiet realization]` [S2, S3].
- **Official v4 emotion families** [S35, blog 2026-09-30]:

  | Family | Tags |
  |---|---|
  | High energy | `[excited]`, `[playful]`, `[amazed]`, `[powerful]`, `[proud]`, `[optimistic]`, `[startled]` |
  | Heated | `[mad]`, `[aggressive]`, `[bitter]`, `[critical]`, `[repelled]` |
  | Tense | `[anxious]`, `[stressed]`, `[scared]`, `[threatened]`, `[vulnerable]`, `[confused]`, `[busy]` |
  | Low energy | `[tired]`, `[bored]`, `[distant]`, `[despair]`, `[let down]` |
  | Calm and reflective | `[peaceful]`, `[content]`, `[curious]`, `[thoughtful]`, `[trusting]` |
  | Delivery and volume | `[softly]`, `[quietly]`, `[hushed]`, `[whispers]`, `[shouts]`, `[booming]`, `[low, threatening]` |
  | Pacing | `[slowly]`, `[rushed]`, `[pause]`, `[long pause]`, `[drawn out]`, `[snappy]`, `[speedy]` |

  Other official examples: `[professional]`, `[reassuring]`, `[sympathetic]`, `[questioning]` [S3].
- **Risky tags for professional teaching:**
  - **Sound-effect tags** generate SFX: `[applause]`, `[clapping]`, `[footsteps]`, `[gunshot]`, `[thunder rumbling]`
    [S3, S35].
  - **Reactions** produce non-verbal audio: `[laughs]`, `[sighs]`, `[gasps]`, `[clears throat]` [S35].
  - **Experimental tags** are "less consistent across voices": `[sings]`, `[strong X accent]` [S3].
  - v4 is trained on both delivery and SFX, so an ambiguous tag "can occasionally be interpreted as a request for a sound
    effect". Write tags that describe **voice quality**, e.g. `[low, gravelly voice]` [S3].
  - A serious professional voice "may not respond well to playful tags like [giggles] or [mischievously]" [S3].
  - v4 sometimes adds stammers or groans on its own when the emotion calls for it [S35]. Listen for them at peaks.
- **Tags read aloud:** this "usually" happens when the model does not support tags or the brackets are wrong (parentheses
  or braces) [S35].
  - Whether **Chinese-language tags** such as `[興奮]` work is **UNVERIFIED**; every official example is English.
  - Keep tags in English inside Chinese text, and audition them.
- Tags guide delivery and do not guarantee it. "They're not perfect yet" [S2, S3]. When a tag misses, swap it for a
  neighbouring emotion (`[let down]` instead of `[despair]`) rather than rewriting the line [S35, S36].
- Without tags, "v4 infers emotion from context, meaning well-written passages will typically perform correctly even
  without tags" [S36]. That makes **untagged or lightly tagged text a valid baseline**.

### 11b. Punctuation, emphasis, sentence length, paragraphing
Official guidance:
- **Ellipses** add pauses and weight [S3].
  - On older models they also add "hesitation or nervousness" [S42].
  - Use them sparingly in confident teaching lines.
- **Dashes** are short pauses or cut-offs [S36, S42].
- **Exclamation marks** add intensity [S36].
- **Capitalization** increases emphasis [S3, S37].
- **Quotation marks** around a phrase add emphasis [S50].
- **Line breaks** and `[pause]` replace `<break>` [S37].
- "Text structure strongly influences output with v4. Use natural speech patterns, proper punctuation" [S3].
- "You can also add punctuation or **vary sentence length** to help further shape an output" [S36].
- The model reads the whole passage. "Context is key… it ties to preceding and succeeding text" [S50].

**Mandarin specifics are not documented (UNVERIFIED).** Practical adaptation:
- Unit letters (`GB`, `MB`) can be read as mainland unit words; the fix is in `SKILL.md`, "Pronunciation fixes".
- Capitalization does nothing for Han characters. It may make English acronyms be spelled letter by letter; avoid caps
  for emphasis.
- Use full-width 。，？！ and test `……` against `...` and `——` against `-`.
- For emphasis on a key term, try 「」 quotes (unverified analogue of the quotation-mark tip) or a short preceding
  clause such as 重點是， instead of tags.
- Short declarative sentences read as firm. Longer sentences with commas read as explanatory and calm.
- Use paragraph breaks between ideas to get natural resets.

### 11c. Stability on v4
- Officially, lower is "more expressive, varied delivery" and higher stays "closer to a fixed baseline" [S2].
  - Too low: "odd performances that are overly random and cause the character to speak too quickly".
  - Too high: "monotonous" [S45].
  - "For a more lively and dramatic performance… set the stability slider lower and generate a few times" [S45].
  - Default 0.5 [S4].
- **No official v4 numeric recommendation.** My suggested test grid for an energetic-but-professional teaching voice:
  - Baseline **0.50**.
  - Audition **0.40** (livelier) and **0.60** (steadier) on the same 3-sentence sample with one peak tag.
  - Keep similarity at 0.75. Raise it only if the Taiwan accent drifts; lower it if the voice sounds stiff.
  - UNVERIFIED: whether high stability damps how strongly tags are followed. That is the main thing the grid should
    reveal.
- Keep one stability value for a film's first takes. Vary the tags, not the settings, between segments. That keeps
  voice identity constant. The one exception is the retake of a flat take at 0.4 (SKILL.md), kept only when
  `voice_qa.py --against` measures it more varied.

### 11d. Emotion map method for a 12-minute lesson (pre-production proposal, superseded by emotion.md, which holds the method in use; tags from S3/S35 unless noted as mine)
1. **Baseline (about 85–90% of the runtime):** warm, clear, mid-pace. Open every segment with
   `[warm, clear, measured narration]`. This descriptive tag is mine, built on the official pattern
   `[Quiet, measured narration]`. Or use no tag at all and let context carry it.
2. **Peaks:** one or two turns per scene of 30–60 s (emotion.md; a turn only every two minutes measured flat and
   the user asked for more feeling without exaggeration). Scope each to 1–2 sentences, then reset to baseline.

| Peak | Purpose | Candidate tags | Then |
|---|---|---|---|
| Hook (first 15–30 s) | invite curiosity | `[curious]` (official), `[intrigued]` (blog example) | `[warm, clear, measured narration]` |
| Key reveal / "aha" | lift energy and confidence | `[optimistic]` or `[proud]` (official); for more lift `[excited]`, safest as `[quietly excited]` (mine, unverified) | reset tag |
| Warning / common mistake | seriousness without alarm | `[thoughtful]` (official), `[serious, measured]` or `[firm, concerned]` (mine); avoid `[anxious]`/`[scared]` | reset tag |
| Contrast / reasoning | slow down | `[slowly]` + `[thoughtful]`, an ellipsis before the punchline | reset tag |
| Takeaway / CTA | calm confidence | `[confident, encouraging]` (mine, cf. official `[reassuring]`, `[optimistic]`) | end segment |

3. Write the peak into the **words** as well: a rhetorical question, a short sentence, an exclamation. Tags amplify the
   text; they do not replace it [S36].
4. Budget: at most 1 tag per clause, about 1–3 tags per 300 characters, and never stack contrasting emotions [S35, S36].
5. Audition loop:
   - Use the same text neutral and tagged, blind A/B.
   - If a tag is ignored, swap in its neighbour.
   - If it is spoken aloud or produces SFX, rephrase it as a voice-quality description.

### 11e. Consistency when tags change between segments
- v4 "preserves speaker identity more reliably across generations, dialogue, narration, and regenerated lines" [S34].
  Request stitching is "significantly more reliable in Eleven v4" [S34].
- Use the same `voice_id`, `model_id`, settings and output format throughout. `seed` is best-effort only [S4].
- With `previous_request_ids`, the next segment is conditioned on the prior audio. After a peak segment, that may carry
  energy forward (inference, UNVERIFIED), which is why each segment opens with its baseline tag.
- If a peak sits mid-paragraph, the documented way is an inline tag plus a reset tag **inside one request**. Splitting
  a paragraph at the peak loses context (S36: v4 works best with passages). `el.py` sends the segment text as
  written, so inline peak and return tags reach the model.

---
