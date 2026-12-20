# VORTEX showcase, built twice

**Approved 2026-12-20** (script draft 2, facts, capture plan, comparison). Feature mode (opus-video-pipeline). One film, directed
once by the main session, built twice: once on the Codex Astra route, once on the Opus route.
The owner compares the two and decides who builds product films. Draft 2 takes in an
independent Fable review of draft 1 (its findings are in PROGRESS.md).

## Approval

The owner, 2026-12-20, in reply to the plan and its six questions: "YES all approved this is our
internal demo site and video only for internal, also this video is for Delta Security Services".
What that settles:

- The film is internal and for Delta Security Services. It is marked internal and is not sent
  outside Delta.
- Footage stays as recorded: no blurring, as in the earlier internal operator cut. The licence
  banner is still closed before a take. No colleague is staged; the film follows a person
  already in the recordings.
- One case named `test-showcase` may be created in the demo Case Vault, summarised with AI,
  exported once as a PDF and deleted after capture.
- The Port Macquarie Koala Hospital figure and "a Delta Group company" may be used.
- This demo organisation is the one to use.
- A blind Codex reviewer may score both films.

Where the sections below still say "customers", "blurred" or "staged", this approval overrides
them.

**Owner, 2026-12-20, during capture:** "there is no need for redaction or blur in any video,
this is for internal education only not on youtube". Settles: footage, faces, plates, names
and the demo account's address stay as recorded in every frame; the film is not uploaded to
YouTube or any public page.

**After capture, 2026-12-20:** the followed case is a delivery with a cart (192 side street and
192 site street PTZ, 2026/11/20), not the ladder: SCRIPT.md lists the five changed beats and
FACTS.md what the capture showed. Capture was done by the main session after three Codex Terra
sessions returned incomplete (PROGRESS.md); both builders receive the same captures.

## The film

- **Job.** Leaders of Delta's Building Automation Business Group, who do not know VORTEX, play
  it to their customers at the start of a meeting. After it a customer can say what VORTEX is,
  name three things it lets them do (find, follow, hand over), and wants to see more. The
  presenter needs no product knowledge: the film explains itself and hands the room back.
- **Viewer.** Building owners, facility and security managers, IT. They doubt marketing claims,
  so every claim is a real question with a real result, and one limit is stated.
- **Format.** Feature film with voice and light score, 2 min 22 s after capture (285 words; the voice runs
  at about 155 words a minute while speaking, and 32 s of the film are holds on clips and the
  report, so the pace a listener meets is about 120). 1920 × 1080, 50 fps (portal takes
  are 25 fps). English. No burned caption bar. A 45-second cut can be made later from the same
  captures; it is not part of the comparison.
- **Story.** One person carried from a typed sentence to a finished case:
  the question (S01) → ask (S02) → what this is (S03) → follow, and filter (S04) → hand over
  (S05) → what it changes, with a limit and one customer figure (S06) → three words to repeat
  (S07). [SCRIPT.md](SCRIPT.md) · [FACTS.md](FACTS.md), which also answers the colleagues'
  outline item by item · [scout record](shared/vortex/PORTAL.md).
- **Why this shape.** Gong's analysis of recorded demos, Cohan's "do the last thing first" and
  the clearest competitor film found (Genetec, 2026-01) agree: a few seconds of context, the
  best result first, one case instead of a menu tour, plain wording, a stated limit. The
  colleagues' "magic first" is kept; their page-by-page tour is replaced by the case.
- **The person followed.** Preferred: a colleague who agrees to be filmed carries a ladder past
  three VIVOTEK HQ cameras on a set day, so the film follows someone who consented, on footage
  that will not expire, along a route we know is true. Only the owner can arrange this.
  Fallback: a passer-by already in the recordings, face blurred, with the "follow" step limited
  to what the portal returns on the day.
- **Privacy.** Customers will see it. Faces and plates of anyone who did not agree are blurred,
  staff e-mail addresses, case titles and the licence banner are hidden. Masking is done once
  on the shared captures, before either builder reads them.
- **Voice.** Local voice for both builds, the same file. A paid final voice is quoted for the
  winning film only, after the owner has picked.
- **Delivered with the film.** Transcript, caption file, poster frame, and a one-page presenter
  sheet: which plan and cameras the search needs, how faces are handled, where data is stored,
  what the limit line means.
- **Spend.** None planned. Codex runs use the ChatGPT plan; Opus builders use the Claude plan.

## Capture plan (Terra, one session, after approval)

Demo organisation `VORTEX_Pro_Demo_Org`, English interface, 1440 × 900 (the size the recorder
and the 2× still tool are measured for), 2× stills, 25 fps takes, marks file. Rehearse first; where the
page differs, the script changes. Settle first which clock each time on a card is (camera local
or client) before any time is spoken.

1. AI Hub > Think search, empty box. Type "a person carrying a ladder", Enter. Expected: header
   "Found … results for person carrying a ladder.", a one-month range chip, cards from Bogotá and
   Taiwan cameras. Open the card of the person the film follows and play it.
2. Glimpses: "a person in a hard hat and a safety vest"; "a blue car" (not yet scouted across
   all devices: if weak, use "a person pushing a cart of boxes").
3. Click the followed person's picture: Re-search. Narrow the range and the sites on screen.
   Expected: the second camera's sighting near the top. Report what comes back, in its words.
4. Deep search > People > Attribute: one colour and one accessory chosen; the grid before and
   after.
5. Customized view, four sites live, unsaved 2×2 (or reuse take V20261218-03). Event insight,
   a range that has cards from more than one site (the last hour may be empty at night).
6. *Needs the owner's yes:* More > Add to case > New case `test-showcase`; open it in Case
   Vault; Summary with AI; pointer to Export (pressed once only if the owner allows the PDF);
   delete the case; confirm the list is as it was. If deleting a case turns out not to be
   offered, stop before creating one and report.

Nothing else is created, changed or exported. The tab is closed after each step group.

## The comparison

**Question.** With the same direction and the same inputs, which route makes the better
picture: Codex Astra, or Opus? Each contestant is the model together with its standing
instructions in this repository, because that is what the owner would be choosing.

**Held the same** (written or made once): script, facts, captures as recorded and marks, voice and
timing, score, TREATMENT.md, STORYBOARD.md with the animation map, engine (HyperFrames, one
pinned version: hyperframes@0.10.52, the latest release on 2026-12-20), size and frame rate, compose and verify scripts, and **one BUILD.md sent word
for word to both**, with the same read list (screen-in-picture.md among it) and the same
definition of done. Both may render drafts and look at their own frames. One builder each, no
splitting into parts. The treatment is written at the pipeline's normal level of detail, not
tightened to rescue either: layout, spacing, easing and composition are the builder's, because
that is what is being compared.

**Different:** the builder only. Astra through `codex --profile nova-auto exec`, Opus through
the `video-implementer` agent, each in its own folder, neither able to read the other's.

**Rounds, equal for both.**
1. Look test: the film's hardest shot (S02: typing, grid, zoom to a card; about 10 s), built
   three times fresh by each builder, so the spread between runs is seen. Run 1 goes forward.
2. One note round each: a blind reviewer's notes on that builder's own test, passed on word
   for word.
3. Full build.
4. One fix round each, from a blind review with the standard rubric (review.md), passed on
   word for word.
5. Stop. No hand edits by the main session to either build. A fault counts as a shared-input
   fault, fixed for both, only when a blind reviewer finds it in both films.

**Blinding.** After both finals exist, a script re-encodes each the same way, strips metadata,
assigns "Film A" and "Film B" at random and writes the key to a file the main session does not
open until the owner has picked. Cost figures are shown after the pick.

**What is recorded.**

| Measure | How |
|---|---|
| The owner's pick | A and B watched blind, twice, order swapped; overall, then five axes: layout, type, motion, how readable the product screen is, pace and finish. "Cannot tell" is an answer |
| Reviewer scores | A fresh Fable agent per film with the review.md rubric, blind; a side-by-side comparison run twice with the order swapped; if the owner agrees, one blind Codex reviewer as well, since Fable shares a family with one contestant |
| Story survives the picture | Muted retelling test on each (feature-film.md F7) |
| Phone size | Frames at 390 px wide, each named control readable |
| Faithfulness | Cues hit; anything decided that was changed without asking |
| Faults at first hand-in | Freeze scan, verify.py, OCR spelling of added words |
| Cost | Wall-clock, turns and tokens per builder, fix rounds used |

**Limits of the test.** One film. Three look tests show some of the run-to-run spread, but the
full build is one run each. The Fable reviewers' scores explain the owner's pick and do not
replace it. Astra's run sends the captures it reads to OpenAI, as on the existing route.

**Decision, proposed in advance.** A clear result is the same film preferred overall and on
three of the five axes in both of the owner's viewings. A clear result decides the builder for
the next two product films, after which the owner looks again. Without a clear result Astra
keeps the job: it costs nothing on the Claude plan, though it does send footage to OpenAI. The
winning film returns to the normal review rounds, then the final voice and delivery; the other
is kept until sign-off, then removed.

**Expected cost (an estimate from the course-lesson measurements; nothing has been measured on
a film like this).** Opus: one builder at 12–42 M input tokens for the build, 4–26 M for the
fix round, plus three short look tests. Astra: no Claude tokens for the build. Direction,
capture checks and about six reviewer runs fall on the Claude plan either way.
