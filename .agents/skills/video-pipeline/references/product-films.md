# Product films

Choose the job first. [Screened examples and sources](../../../../docs/product-film-direction-2026-12.md)

| Cut | Give the viewer | Pace and sound | Reject if |
|---|---|---|---|
| Teaser | One surprising change and a recognizable brand. Finish with a reason to look again. | Enter on impact. Use a short, strongly accented phrase and an unmistakable landing. | The reveal is interchangeable, gets buried in setup or needs a tutorial to explain it. |
| Product overview | A product, a category, a human need and one credible example. Return from the example to the benefit. | Start fast with a clear pulse. Let the beat play through a legible hold. Give the answer and the name their own space. | An unfamiliar listener can retell the example but cannot say what the product does. |
| [Feature introduction](feature-intros.md) | A recognizable job, a reason to act and a decision the feature helps someone make. | Set the scene before the question. Give the evidence room, then return to the person who needed it. | A newcomer can describe the footage but has to guess why it mattered, how the product helped or what changed for the person. |
| Feature lesson | A repeatable decision. Establish the starting state, isolate the real action and hold its actual response. Show what success looks like. | Hook with the job. Cue the eye before the pointer. Thin the music under instructions. Allow a learner to read, act and check. | A new operator must guess a control, prerequisite, sequence or outcome. |

## Direct the idea

Write a short column for the ear and one for the eye. Read aloud with pauses. Let speech give context and the picture supply evidence. Cut a line only if the remaining film still explains why the next action happens. When the result lands, show what it means for the opening situation. Time the chosen performance at native speed.

Design a representative hero, the hardest transition and the least attractive real frame together. Cover the logo and look for a visual idea specific to the product. Check silhouette, surface, shadow, type spacing and empty space at phone size. Reject decorative movement that competes with the subject. Compare the move with a direct cut. Sequence the first accents to the kick, bass or a tactile sound, then vary the spacing. Play the full draft before detail work.

A recording earns its place by answering a question. Establish what to look for first. Scout for good light, composition and a visible consequence. Crop to one focal action with enough context to orient the eye. Carry an object, value or location into the next shot. Separate a possibility from confirmation. Keep actual controls, clocks and marks faithful. Distinguish conceptual illustrations and commentary from live UI. Record the source and transform.

## Review the export

For [an operator lesson](../../../../docs/product-film-direction-2026-12.md#what-changes-for-an-operator), pause just before the gesture. Can a new viewer point to the control? Play through the response. Can they identify what changed and tell a pending state from success? If the first test fails, establish the location and name the control earlier. If the second fails, hold the response and explain its meaning.

Set budgets for this brief before editing. For a contested cut, compare it to the revision under identical rules. In the [editorial checker](../../../../skills/codex-harness/film_review.py) mark every interval containing camera imagery, including stills and thumbnails. Mark actual settled reads, timed spoken anchors and important musical hits. An SRT match depends on accurate captions. A hit in a stem still needs to cut through the mix.

```sh
.venv-mv/bin/python skills/codex-harness/film_review.py "$PLAN" "$FINAL" --srt "$SRT" --score "$SCORE" > "$REPORT"
```

Omit unused evidence options. Inspect the [actual frames and audio](review.md), including [critical reads at player size](review.md#check-small-player-text). Listen blind for the promise. Watch muted at the smallest size for eye direction and the consequence. Watch at speed with sound for drive, awkward joins and masking. Ask a fresh viewer for an unaided retelling and the weakest moment when useful. Name the miss, fix it and rescreen the relevant sequence in context. Bind the review to the exact exported file. The checker measures timing and declared intervals. The editor owns taste, accuracy and comprehension.
