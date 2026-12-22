# Feature mode: films of a software feature on the real product (VORTEX and others)

Contents: F0 the job and its format · F1 story · F2 facts · F3 approval · F4 capture · F5
treatment, voice and map · the screen in the picture · F6 build · F7 review · deliver · other
languages · after release

A feature-mode film shows one person getting one job done with the real product, so that a viewer
who has never seen the brief can say what happened and what they would do next. The studies
behind this page: [vortex-feature-film-craft-2026-12.md](vortex-feature-film-craft-2026-12.md)
(what leading launches do and what the evidence supports),
[vsaas-feature-films-2026-12.md](vsaas-feature-films-2026-12.md) (worked cuts) and
[product-film-direction-2026-12.md](product-film-direction-2026-12.md).

Roles: the main session directs; Terra captures the portal; Astra builds and renders
([codex-dispatch.md](codex-dispatch.md)). Stage 0 (cost gate) and Stage 1 (brief) run as in
SKILL.md. The treatment and its look test come after capture (F5), because the look is tested
on a real screen shot.

## F0 The job and its format

Ask where the film will play and what the viewer should be able to do afterwards. One film does
one of these jobs:

| Format | Length | Sound | It has to |
|---|---|---|---|
| Page loop (a tile beside a heading) | 5–15 s | none | show one readable change; the page supplies the topic. Frame one must stand as the poster |
| Scenario short (social, a product page) | about 30 s | score, few words on screen | carry one scene from the typed words to the consequence, with the feature's name in the picture |
| Feature film (product page, YouTube, a forwarded link) | 30–90 s | voice, light score | stand alone: who needs what, the real product settling it, what the person does next |
| Operator lesson | 2–3 min a task | voice | let someone do the task: one task a film, the answer early, a recap, chapters when longer |
| Overview | 30–90 s | voice | say what the product is and who it is for; see product-film-direction |

Length is a range, not a target: viewing data shows little loss inside five minutes and cannot
tell 30 s from 60. A lesson viewer who leaves with the answer is a success. Plan one capture
session per feature and cut it for each placement the brief names; compose a page loop for its
own box, not as a crop of the 16:9 film. Any shot that plays a recorded take makes the film 25
or 50 fps (screen-in-picture.md): settle that here and record it in BRIEF.md.

## F1 Story: write the opening and the ending together

- Find the request first: who needs help today, what is in the way, what they will do with the
  answer. Take it from the brief, a customer's own telling that the user supplies, or an
  operator. If a different result would leave the ending unchanged, find a better question.
- Scout before writing the result. Run the candidate requests on the demo site at Read level (a
  page or two yourself, a longer pass as a Terra brief) and write the script around a result
  that came back, citing its capture id. Prefer a request a plain object detector could not
  answer, whose matching detail is visible by eye in a 200 px thumbnail. A search or alert film
  needs someone or something to pass a demo camera: ask the user in the brief who and when,
  since only they can arrange it.
- The viewer knows the subject and the promise within 5–10 seconds. A standalone cut names the
  product and the job inside that window (title, thumbnail and page heading count); a page loop
  may open on the product.
- Name the two or three parts the viewer will see (the description typed, the candidates, the
  clip opened), then follow one case from input to result. Leave out how it works inside unless
  it changes what the viewer does.
- A buyer film ends on what the person can now do. A lesson ends on a short recap and a prompt
  to try it.
- One film, one task, one incident: a typed request, a result opened and played, one step
  onward (the person, then the car), a consequence. A list of capabilities with no person and
  no outcome is the commonest fault in competitors' films, and a search film that never opens a
  result leaves its claim unproven. Other examples become other cuts.
- Trust is the scarce thing with these buyers: a real query, a real result, a stated limit.
  "Instant" and "AI-powered" are not claims a viewer can check.

Scene-first or benefit-first is a choice, not a settled question; the worked cuts show both.

Measured on public films (2026-12-18), as a check on a draft, not a quota:

| | Clear competitor films | Public VORTEX promos |
|---|---|---|
| Feature named by | 3–12 s | 0–21 s, or only at the end |
| Real interface first seen | 0–12 s | 22–48 s |
| Share of the film on the real interface | 25–87 % | 0–18 % |
| English narration | 125–160 words a minute | none in the lessons |

For zh-TW, 220–260 characters a minute matches recorded normal speech (a corpus figure, not
measured on films): confirm by ear.

The way these films make an AI feature understood is the same everywhere: the sentence typed in
the real input, one scene, one mark on the camera picture, then the consequence. Staged footage
is shown twice, as a film shot and as the camera's view of the same event. The event the
product shows must be the one the story set up: a promo that sets up three scenes and then
shows an alert from a fourth does not close.

## F2 Facts

`FACTS.md` lists every statement about the product with one of: a capture id and its date, a
manual page, a dated public page, an owner statement with its date. A recording proves what
happened on screen that day and nothing about how the product works inside. What the owner has
confirmed about VORTEX, and what a film does not say or show (no AI vendor or model named),
is kept in one product-facts file (`videos/<slug>/PRODUCT-FACTS.md` of the course that owns it;
`LOCAL.md` names this machine's current one): copy what applies into the film's `FACTS.md`. A brief to a worker carries the resulting rule, not the private background.

## F3 Approval (the one gate)

Present together: the script, `FACTS.md`, and the capture plan (each step the film will show,
with the control's label as scouted and the result seen on its date, and how people and plates
in the result are handled). Run the de-AI pass first: `speak-human-tw` for zh-TW; for English
apply the rules in `.agents/skills/humanizer/SKILL.md` by hand. After approval the film runs to
delivery. Come back only if the capture shows the product
behaving differently enough to change the story.

## F4 Capture

Brief Terra with the capture plan (codex-dispatch.md; the `vortex-portal` skill holds the
rules, and its `references/film-capture.md` what the recorder can deliver). Rehearsal comes
first: where the page differs from the plan, change the script, not the picture. Decide before
capture where the frame needs empty space for a title or a callout, and set filters in advance
when setting them is not the story.

## F5 Treatment, voice, storyboard and animation map

Write TREATMENT.md now (design-spec.md), from the product's brand and the captured interface.
The look test is Astra's first brief: the film's hardest screen shot, about 10 s, one review
round.

Voice and timing as in explainer mode (E2). The storyboard follows delegation.md §2, with cues
quoted from the narration. For each screen shot the map also names: the plate (take or still
pair, by capture id), the step in `marks.json`, the zoom target and scale, the hold, and how a
wait is shown. Say the control's name as the pointer reaches it. Have the narration say the
result ("one blue car turned in at seven oh four"), so the film works for someone who cannot
see it. The planned beat of delight (delegation.md §2) is the result opened and what it lets
the person do; no jokes at the expense of people on camera. Tell the reviewer so.

## The screen in the picture

The page is real; the pointer, zooms and click marks are drawn in the compositor from the
marks file. [screen-in-picture.md](screen-in-picture.md) holds the rules (text size, sharpness,
holds, zooms, pointer, waits, typing, frame rate) that the animation map and the build brief
both use.

## F6 Build

Brief Astra (codex-dispatch.md) with the approved script, the map, the treatment, the captures
and screen-in-picture.md. Accept the work as that page says, then start the review.

## F7 Review

The gates, the reviewer and the round caps of review.md apply. Feature mode adds one fresh
sub-agent (`model: "opus"`, named) with no brief, and two checks the main session makes itself:

1. **Muted, then retelling** (the extra agent). First from a one-frame-a-second sheet alone,
   then with the transcript, it answers: what happened, who was it for, what would they do
   next? A page loop must pass muted; a narrated film should carry product, job and result
   muted. A wrong or missing answer is a story fault, fixed before polish.
2. **Phone size** (main session). View frames one at a time at 390 px wide, not a tiled sheet.
   Each named control and the result are readable, and the opening says what the film is
   about. Two delivered films failed here round after round.
3. **Facts** (main session, and the standard reviewer's accuracy axis). Re-read `FACTS.md`
   against what is on screen and in the voice, including dates on product screens and the
   label on every shortened wait. OCR the frames (`tesseract`) and read every word the film
   added for spelling.

Speed words ("in seconds") need a wait shown at its real length or labelled with it. Mix every
film to the same loudness (ffmpeg-compose.md).

These model readers are a screen, not a substitute for viewers. For a film that matters, the
user shows it to about five people from the audience and asks the same three questions.

## Deliver

The film; a transcript that also says what is shown; a caption file per language (no burned
bar); the poster frame; for a page loop a one-sentence text equivalent and a still for
reduced-motion visitors (the page gives a moving loop a pause control); `marks.json` and the
capture ids used; the render command. Report what was not tested. Then tidy as in SKILL.md.

## Other languages

Each language gets its own voice-led edit, not a subtitle swap on one picture lock. Record the
interface in the viewer's language where the portal offers it; where it does not, translate
only the control the viewer must find, beside it, once. Keep words out of baked artwork so a
label can change length. zh-TW captions: 16 characters a line.

## After release

Judge by the job: a feature film by the share of viewers reaching the result shot and the
click that follows; a page loop by the page's demo clicks with and without it; a lesson by
first use of the feature and by rewatch spikes at the step people miss. Record the denominator.
YouTube shows no key moments under 60 seconds or 100 views (YouTube Help, read 2026-12): read
the raw retention curve.
