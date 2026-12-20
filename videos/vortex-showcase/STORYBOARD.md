# STORYBOARD — VORTEX: from a sentence to a case

1920×1080 · 50 fps · 141.58 s · English voice (work/narration.wav) · one film, 17 beats.
Words: SCRIPT.md. Look: TREATMENT.md. Screens: `shared/vortex/captures/` (ids below are
`V20261220-NN`, written `-NN`), positions and take times in `shared/vortex/marks.json`.

**How to read a cue.** `"words"` = the moment the first quoted word is spoken; `start` = the
beat's span start; `end+1.2` = 1.2 s after the beat's last word (inside its hold);
`"words"+0.5` = half a second after the quoted word. `cues.py` turns every cue into seconds and
frames in `work/cues.json` (`S02a.3` = scene S02a, row 3). Nobody types a time by hand.

**What is fixed and what is yours.** Fixed: which screen, which control, which words, the cue,
the order, what must be readable when. Yours, inside TREATMENT.md: the framing of each shot,
sizes within the type roles, where the film's own labels sit, the exact easing, how a
transition from the allowed vocabulary is drawn. A region written `[x, y, w, h]` is CSS pixels
of the 1440×900 page and names what must be in frame, not the frame itself.

Rules that hold in every scene: the screen is real and never redrawn; the pointer, click marks,
typing and labels are drawn by the film; nothing the film adds covers camera video or text the
viewer is reading; camera video plays at its own speed; no burned caption bar.

---

## Scene S01 — The question
- idiom: Ask
- purpose: the viewer feels the old way (one camera, an hour of timeline at a time) and sees where the new way begins
- reads: the VORTEX mark and the empty box; a recording timeline; the box's own prompt "Tell me who, when, and which cameras!"
- hold: 0.4 s on the focused box
- transition_in: none (first frame is the product)
- sound: none before the first word; one soft click on row 4

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | start | Think search home, still -15, framed close on the upper left of the page so the picture reaches all four frame edges: the VORTEX mark, the AI Hub tabs, and the box with its prompt at least 30 px tall. Nothing below page y 470 is in frame (by framing, not by a mask); the box may run off the right edge | holds, sharp | first frame / cut | a drift toward the box that can be seen |
| 2 | "You don't know which camera" | one camera's playback page, still -05, close on the timeline strip `[66, 700, 1115, 120]`: hour marks 09:05–10:00 and the blue recording bar. Film label: `ONE CAMERA · ONE HOUR` | the camera travels along the bar, left to right | hard cut / hard cut | one steady travel across the strip, slow enough to read the hour marks |
| 3 | "would take hours" | the same page | the travel ends wide enough to show the camera picture above the bar and its name `192 parking lot entrance` | — | pull back, stop before the cut |
| 4 | "With VORTEX" | the box again, still -15, the box across most of the frame, its prompt readable | holds | hard cut / stays | settle, then still |
| 5 | "describe what you are looking for" | pointer | enters, clicks in the box (`pages.think-search-home.prompt_text_line`), the caret starts | pointer glides in / stays | — |

## Scene S02a — Type the sentence
- idiom: Ask
- purpose: the question is one plain sentence, typed where anyone would type it
- reads: the typed sentence, complete; then that an answer came after a short, honest wait
- hold: 2.4 s: Enter, the wait cut openly, the grid arriving
- transition_in: continuous from S01 (same shot)
- sound: quiet key ticks while typing; one click on Enter; nothing on the wait

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | "a person pushing" | the sentence `a person pushing a cart of boxes` in the real field (position and face of still -16) | types at a steady pace and is complete by the word "boxes" | typed / stays | still; the sentence is the largest readable thing in frame |
| 2 | end+0.1 | the line (signature move, first of three) | draws left to right under the typed sentence | draws / stays until the cut | — |
| 3 | end+0.7 | Enter | click mark at the end of the sentence; the page starts its real move (take -09, 8.28 s onward) | — / hard cut | — |
| 4 | end+1.3 | open wait cut. Film label in the label face: `about 4 s` | the label names the wait that is cut | cut in / stays beside the arriving grid, leaves on S02b row 1 | — |
| 5 | end+1.8 | the result grid, still -17 (or take -09 from 12.8 s as the cards paint, then the still) | arrives; top of the grid in frame: sentence, range chip, header, four cards | cut / stays | pulls back to the page |

## Scene S02b — A month, two continents
- idiom: Ask
- purpose: the reach of one question: a month, and cameras far apart
- reads: the range chip `2026/11/19 23:40:00 ~ 2026/12/19 23:40:00`; two camera names with their countries; "Relevance"
- hold: 0.5 s
- transition_in: continuous
- sound: none

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | "a month of video" | the range chip under the sentence | outlined in signal; held long enough to read both dates | outline draws / leaves on row 2 | push to the sentence and chip, stop before the read |
| 2 | "cameras on two continents" | cards 1–4, each with its country in the label face on its own camera-name row, in the empty part of that row right of the name: `TAIWAN` on cards 1, 3 and 4 (the `192 …` cameras), `COLOMBIA` on card 2 (`FD9365 EHTV v2`) | each label belongs to one card and cannot be read as the heading of a row or a column; all four are in place by the word "continents" | mask reveal / leave when the camera moves on | pull back to the four cards |
| 3 | "closest matches first" | the sort control `Relevance ↓` at the right of the grid, above card 2, close enough that its text is at least 28 px tall in the frame; card 2 below it stays in frame | `Relevance` outlined; the page's own grey is not brightened | outline draws / leaves | a short push toward the top right, stopped before the read |

## Scene S02c — Check it yourself
- idiom: Ask
- purpose: an answer is a picture and a recording, not a claim
- reads: the cart of boxes on card 3; `16:56:38 · 192 side street · 2026/11/20`; then the clip itself
- hold: 3.6 s of the clip playing
- transition_in: continuous
- sound: one click on row 2; the clip is silent

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | "a picture you can check" | card 3 (`cards[2]`): the person crop and the wide thumbnail with its cyan path | fills the frame so the boxes on the cart read | — | push to card 3, stop before the read |
| 2 | "one click" | pointer to the thumbnail; the card's PLAYBACK button (`playback_button`; its real hover state is in take -11, `clips.first-sighting.hover_playback_button_visible`) | click mark on the button | — / cut on the click | — |
| 3 | "plays the recording" | the clip `clips.first-sighting` (take -11, its `best` seconds: the cart of boxes nearest the camera). Film label: `192 side street · 2026/11/20 16:56:38` | the thumbnail grows into the playing clip; it plays through the hold | thumbnail grows into clip / hard cut | holds on the clip |

## Scene S02d — Three more questions
- idiom: Ask
- purpose: it was not a lucky question
- reads: each typed question, and at a glance that its cards match
- hold: 0.6 s
- transition_in: hard cut
- sound: a tick per cut

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | "for a ladder" | still -20: `a person carrying a ladder` and its first cards | the question and at least two cards in frame | hard cut / hard cut | still |
| 2 | "for a hard hat" | still -21: `a person in a hard hat and a safety vest` | same framing as row 1 | hard cut / hard cut | still |
| 3 | "a blue car" | still -22: `a blue car` | same framing | hard cut / stays through the hold | still |

## Scene S03a — The name
- idiom: Platform
- purpose: say what this is and whose it is, once
- reads: the VORTEX mark; "cloud video security platform"; "VIVOTEK, a Delta Group company"
- hold: 0.5 s
- transition_in: hard cut to canvas
- sound: none

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | start | `assets/vortex-logo-white.svg` on canvas | in place on the first frame of the scene (the voice says "VORTEX" 0.5 s later) | on the cut / stays | — |
| 2 | "cloud video security platform" | those four words, display or body face | appear beside or under the mark | mask reveal / stay | — |
| 3 | "from VIVOTEK" | `A Delta Group Company` in the label face | appears | mask reveal / stays | — |
| 4 | "a Delta Group company" | the live wall, take -14 from 10.8 s, tiles only (tile boxes are in the notes of marks.json; nothing of the editor or the yellow banner) | begins to arrive in the part of the frame the type does not use; type never sits on video | grows from one tile / continues into S03b | — |

## Scene S03b — Every site, one screen
- idiom: Platform
- purpose: one screen holds sites on three continents, live, and their events in one list
- reads: four live pictures with four country names; then a feed whose cards come from two countries
- hold: 0.8 s
- transition_in: continuous (the wall keeps playing from S03a)
- sound: none

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | "Open a browser" | the wall, take -14, still playing | grows to the widest picture in the film; the S03a type leaves | — / — | the wall takes the frame |
| 2 | "Mexico" | label `MEXICO`, top-left tile (`IB9365 EHTV V2`) | appears outside the tile's picture | mask reveal / stays | — |
| 3 | "France" | label `FRANCE`, top-right tile (`Paris_IB9391v2`) | same | mask reveal / stays | — |
| 4 | "Colombia" | label `COLOMBIA`, bottom-right tile (`Bog_IB9387 EHTV v3`) | same | mask reveal / stays | — |
| 5 | "Taiwan" | label `TAIWAN`, bottom-left tile (`192 side street`) | same | mask reveal / stays | — |
| 6 | "with events from across" | Event insight, still -39 | the feed: rule name and outcome readable on at least three cards (`Intrusion detection 1 › Intruded`, `跨線偵測 1 › Line crossed`, `Think aler… › Person within 2 metres of a movi…`) | hard cut / hard cut | slow travel down the feed |
| 7 | "in a single feed" | labels `COLOMBIA` on one `NVR Bog …` card and `TAIWAN` on one `192 …` card | appear outside the cards | mask reveal / leave on the cut | — |

## Scene S04a — The second camera
- idiom: Follow
- purpose: the same search had already found the delivery twice
- reads: `16:56:38 · 192 side street` and `16:56:55 · 192 site street PTZ`; `+17 s`; then the second camera's clip
- hold: 3.2 s of the second clip
- transition_in: hard cut
- sound: one soft tone as the line lands (the only tone in the film that is not a click)

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | "Now follow that delivery" | grid still -17, cards 3 and 4 side by side across the frame | card 3 carries a signal mark (the followed delivery) | hard cut / — | settle on the two cards |
| 2 | "A second camera" | card 4 | outlined in the rare accent; film label `SECOND CAMERA` | outline draws / stays | — |
| 3 | "seventeen seconds later" | the line (signature move, second of three) from card 3's time to card 4's; film label `+17 s` | draws left to right | draws / stays through the scene | — |
| 4 | end+0.3 | card 4's clip `clips.second-camera` (take -11, its `best` seconds; a 4:3 picture). Card 3's person crop stays pinned beside it | the thumbnail grows into the playing clip; two pictures at once | thumbnail grows into clip / hard cut | — |

## Scene S04b — Click the person
- idiom: Follow
- purpose: following is a click on the person, then a choice of when and where
- reads: `Re-search:` with its Photo chip; `200+ Results`; the range `2026/11/20 16:00:00 ~ 2026/11/20 18:00:59`; `2 cameras`
- hold: 1.5 s, ending on `3 Results`
- transition_in: hard cut back to the grid
- sound: a click per click

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | "Click on the person" | still -23: pointer on card 3's person picture (the magnifier is the product's own hover) | click mark | hard cut / cut on the click | close on card 3 |
| 2 | "looks for people who look alike" | Re-search over the month, still -24: the `Re-search:` row with the Photo chip, `200+ Results`, first row of look-alikes | holds | cut on the click / cut on the next click | the chip row and one row of cards |
| 3 | "alike"+0.1 | the time panel, still -25 (16:00 to 18:00 on 2026/11/20) | pointer on Apply (`customized_panel_apply_point`), click mark | cut on the click / cut on the click | on the panel |
| 4 | "hours"+0.3 | the camera list, still -28, as captured: both cameras already ticked (`2 selected`) | the two ticked rows are outlined in signal; no click mark, because no unticked state was captured | cut on the click / cut on the click | on the list |
| 5 | "choose"+0.2 | still -30 in one settled shot: the range chip, `2 cameras`, `3 Results` and all three cards whole inside the frame, at the largest scale that keeps the third card whole (the 28 px floor yields in this one shot: the three cards are the read) | click mark on the search button (`search_button_point_with_two_cameras`), then the three cards arrive and `3 Results` takes a signal outline; the shot then holds to the end of the scene | cut on the click / stays into S04c | settles once and stays |

## Scene S04c — The return
- idiom: Follow
- purpose: the follow step pays off: the delivery comes back, done
- reads: `17:01:40`; the grey hooded top and the blue cart, now empty; `+5 min`
- hold: 3.2 s of the return clip
- transition_in: continuous from S04b (still -30)
- sound: one click on row 3

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | "Five minutes on" | the same shot as S04b row 5. The third card (`cards_three_results[2]`, 17:01:40). Film label `+5 min` | the time 17:01:40 is picked out in signal; `3 Results` is still readable | — | no move |
| 2 | "the grey hoodie and the blue cart" | the third card's person crop, with the first sighting's crop (card 1 of the same still, 16:56:38) pinned beside it, set apart from the page so the two cannot be read as one product card | two pictures at once; the line from S04a carries on to this third sighting | second crop slides in pinned / stays | push to the third card |
| 3 | "the cart is empty" | the return clip `clips.the-return` (take -12, its `best` seconds: the empty cart near the camera). Film label `192 side street · 2026/11/20 17:01:40` | the thumbnail grows into the playing clip; plays through the hold | thumbnail grows into clip / hard cut | holds |

## Scene S04d — Or filter
- idiom: Follow (one flat screen)
- purpose: with no picture to start from, a description still narrows the search
- reads: the Attribute panel with red and Backpack chosen; a grid of people in red under `2 attributes`; a grid of white cars
- hold: 0.6 s
- transition_in: hard cut
- sound: a click per choice

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | "If all you have" | Deep search before any filter, still -31: the chip row (`People`, time, Sites, Cameras, `Attribute`, `Scene`) and the unfiltered grid; then the Attribute panel open with nothing chosen, still -32 | pointer travels to the `Attribute` chip, click mark, the panel opens | hard cut / cut on the click | on the chip row, then the panel |
| 2 | "filter instead" | the Attribute panel: still -32 (nothing chosen), then still -33 (the red swatch under "Upper body clothing color" and `Backpack` chosen; `people_red_swatch_point`, `backpack_point`) | click marks on red and on Backpack over -32, then one cut to -33 showing both chosen, then a click mark on Apply. Whole captured stills only: no state is assembled from parts of two stills | cut on the click / cut on the click | on the panel |
| 3 | "a red top" | the filtered grid, still -35 (`2 attributes`): people in red | arrives and holds through "a backpack" | cut on the click / hard cut | the grid |
| 4 | "a white car" | the vehicle grid, still -37 (Vehicle: `Car`, white), as it came: three white cars and one dark car in the first four | arrives; stays through the hold | hard cut / stays | the grid |

## Scene S05a — Add to a case
- idiom: Hand over
- purpose: what was found is kept, in one place
- reads: `Add to case`; `New case`; the name being typed
- hold: 2.0 s
- transition_in: hard cut
- sound: a click per click; key ticks on the name

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | "add the clips" | still -40: card 3's menu open, `Add to case` first | pointer on `Add to case` (`more_menu_add_to_case`), click mark | hard cut / cut on the click | close on the card and its menu |
| 2 | "to a case" | the dialog, still -42 (`New case` chosen, name empty) | the name `test-showcase` is typed in the Name field (`name_input`), ending as still -43 | cut on the click / — | on the dialog |
| 3 | end+0.8 | `Add` (`add_button`) | click mark | — / cut on the click | — |
| 4 | end+1.0 | Case Vault, still -44, close on the first card `test-showcase` (`still_steps.case-list.card`) | holds | cut on the click / hard cut | on the one card |

## Scene S05b — Case Vault
- idiom: Hand over (paper)
- purpose: the case is already a report, and the written summary is a draft the product marks as such
- reads: `test-showcase`; three best shots; one activity with its camera, time and comment; the summary's first two sentences; `(Generated with AI)`
- hold: 3.2 s on the summary, still enough to read
- transition_in: hard cut from the dark list to the white report
- sound: one click on row 3

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | "Case Vault" | the case report, still -47 (summary still empty): title, Profile | holds | hard cut / — | on the title and Profile |
| 2 | "the video and the best shots" | Best shots, then the first activity (`16:56:38 · .VIVOTEK HQ Office · 192 side street`, its clip thumbnail, its comment). Stills -49 and -50 are the same sheet scrolled (offsets in `still_steps.report`) | the camera travels down the sheet and stops on the activity | — | travel down, stop before the read |
| 3 | "drafts a written summary" | back at the top, still -47: pointer on `Summary with AI` (`summary_with_ai_button`) | click mark; the empty box | cut / cut on the click | on the Summary panel |
| 4 | "drafts a written summary"+0.9 | the summary filled, still -48 (the real wait was 3 s: take -13, 6.24 to 9.2 s; show it as an open cut labelled `3 s`, or let the real take run if it fits) | the text is there | cut / — | closer on the summary box |
| 5 | "marked as generated by AI" | the summary's last words `(Generated with AI)` | picked out in signal (an outline or underline that is not the signature line) | draws / stays | — |
| 6 | end | the summary box | nothing moves: the viewer reads | — / hard cut | still |

## Scene S05c — Export
- idiom: Hand over (paper)
- purpose: the result leaves the system as a document
- reads: `Export`; `PDF`; then three real pages
- hold: 2.4 s on the pages
- transition_in: cut
- sound: a click per click; a soft paper sound as the pages land is allowed

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | "Export the report" | still -48: pointer on `Export` (`export_button`), then the dialog, still -53, `PDF` chosen | click mark on Export; click mark on the dialog's Export (`export_dialog_export_point`) | cut on each click | on the button, then the dialog |
| 2 | "hand it over" | the exported PDF as pages on canvas: -56, -57, -58 (render the pages again from the PDF -55 at a higher resolution if you show them large) | the three pages arrive in reading order | hard cut to canvas; pages land one after another / stay | — |
| 3 | end+0.6 | the line (signature move, third of three) under the pages. Film label `VORTEX case vault_20261220_1.pdf · 3 pages` | draws left to right | draws / stays | — |

## Scene S06a — The limit
- idiom: What it changes
- purpose: say plainly what the product does not do: it ranks, a person judges
- reads: the portal's own sentence, in full; three cards with three verdicts
- hold: 0.7 s
- transition_in: hard cut
- sound: none

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | "the closest matches" | the header panel of still -17, close: "* When no exact match is found, the system prioritizes results with visual similarity." | the sentence is readable in full | hard cut / hard cut | still, close |
| 2 | "and you decide" | the three person crops of still -30's cards, large, side by side on canvas. Under each, in the label face only (never the display face, so nothing imitates the product's own time type): its time (`16:56:38`, `17:24:46`, `17:01:40`) and the film label `SOURCE` · `SOMEONE ELSE` · `THE RETURN` (card 2 is a different person) | the three labels appear in order | hard cut; labels by mask reveal / stay | on the three cards |

## Scene S06b — The time it takes
- idiom: What it changes (type on canvas, grain)
- purpose: the one number, from a named customer
- reads: `Port Macquarie Koala Hospital`; `8–10 hours`; `under 2 minutes`; the source line
- hold: 1.2 s
- transition_in: hard cut to canvas
- sound: none

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | start | film label `VIDEO SEARCH · CUSTOMER RESULT` | in place on the first frame of the scene | on the cut / stays | — |
| 2 | "the time it takes" | the name, body face at about twice the body size, on two lines (`Port Macquarie` / `Koala Hospital`) | appears, a moment before the voice says it | mask reveal / stays | — |
| 3 | "cut a video search" | `8–10 hours`, display face (the source's figure; the voice says its lower end) | appears | mask reveal / stays, then yields weight to row 4 | — |
| 4 | "under two minutes" | `under 2 minutes`, display face, signal colour, the largest thing in the film's type | appears. No counter, no ticking | mask reveal / stays | — |
| 5 | "under two minutes"+0.6 | source line, label face: `Source: 2027 VORTEX Sales Deck, customer case` | appears | mask reveal / hard cut | — |

## Scene S07 — Close
- idiom: Close
- purpose: three verbs the presenter can repeat, then the name and the line to remember
- reads: `Find` · `Follow` · `Hand over`, stacked as three rows with one recalled shot each (the owner chose this layout on 2026-12-20); then the closing words in the box shape
- hold: 2.6 s on the end card (the presenter takes over)
- transition_in: hard cut
- sound: one tick per verb; silence on the end card

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | start | row 1 of three stacked rows that together fill the frame. Left: the verb `Find`, display face. Right, starting at one shared left edge: recalled shot 1, the typed sentence in its box (still -16), a wide crop with the sentence readable (28 px or more) | the row is on screen from the first frame of the scene; the verb lands on "Find it" | hard cut; verb by mask reveal / stays | — |
| 2 | "follow it" | row 2, under row 1, same left edges: the verb `Follow`; recalled shot 2, cards 3 and 4 with the line and `+17 s` (S04a), the same width as shot 1 | second row | cut in / stays | — |
| 3 | "hand it over" | row 3, same left edges: the verb `Hand over`; recalled shot 3, the head of the exported report's first page (title `test-showcase` readable), a wide crop the same width as shots 1 and 2 | third row. The three verbs share one left edge and one size, the three shots one left edge and one width; nothing is cut by the frame | cut in / the rows leave on row 4 | — |
| 4 | "VORTEX" | canvas. The film's own outline of the search box from S01: a rounded outline at the size the box had in S01's last shot, with no icons or chips (an echo of the shape, not a copy of the interface). The VORTEX mark above it | the opening shot's shape returns, empty | hard cut / stays | — |
| 5 | "stop searching footage" | `Stop searching footage.` inside the box, where the prompt was | types or reveals from its baseline | — / stays | — |
| 6 | "start finding answers" | `Start finding answers.` in signal, same line or the next | same | — / stays | — |
| 7 | end+0.3 | `A Delta Group Company`, label face | appears; then nothing moves to the last frame | mask reveal / film ends on this frame | — |
