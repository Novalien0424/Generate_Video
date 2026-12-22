# lib — the picture library ("the duty desk")

JavaScript and CSS that every group project loads. `hfgroup.py build|sync` copies the `.js` and `.css` files here to
the project's `assets/desk/`; `py/hfkit.py` writes the `<script>` tags. Never edit a copy inside a project: change
the file here and rebuild (and run `hfgroup.py kit` to see every component again). The manual is
`references/library.md`.

| File | Loaded | What it draws |
|---|---|---|
| `gsap.min.js` | always (first) | GSAP 3.14.2, third party (below) |
| `desk-core.js` | always | palette, text metrics, the scene clock in frames, the camera, the handle every component returns |
| `desk-table.js` | always | slips, the reading rail and its slot, the candidate board, number tiles, the wheel |
| `desk-paper.js` | always | sentence slips, tags, stamps, chips, notes, sheets, bubbles, the cards (guess, term, split, title, take-away, map, next) |
| `desk-hardware.js` | always | the tablet, plates, fields, the model box, cabinet, drawer, cutter, pins, dial, rulers, meters, loop |
| `desk-photo.js` | always | photo prints, the contact sheet, detector boxes, the threshold ruler, ranked columns, the monitor for footage, the phone |
| `desk.css` | always | the skeleton and the paper / hardware styles |
| `desk-funnel.js` | opt-in | the sorting funnel and the case card |
| `desk-room.js` | opt-in | the model's desk (blotter), the hatch, the duty room, the two-line model box, its drawer |
| `desk-slip.js` | opt-in (after desk-room.js when both) | multi-line slips and cards, run cells and run strips |
| `desk-exam.js` | opt-in (after desk-room.js) | the sorting tray, the 沒有 stamp, the dial card, the picture magnifier |
| `desk-extra.js` | opt-in (after desk-slip.js and desk-exam.js) | code card, terminal, ledger, case set, replay strip, page plate, bars to scale, stage table, timelines and more |

Opt-in files are loaded by a build with `G.add_script("assets/desk/<file>")` before `G.write_index()`.

## Third party

`gsap.min.js` is GSAP 3.14.2 by GreenSock (https://gsap.com), copied unchanged with its licence header; it is used
under the terms at https://gsap.com/standard-license. It is served from the project (never a CDN) so that renders
are reproducible offline. To update it, take the minified file of a GSAP 3 release from its official npm package
(`gsap/dist/gsap.min.js`), keep the header, and rebuild the kit sheet to compare.

## Where this came from

The library was written for a first course (a course about how AI models work, drawn as a duty desk) and
generalised for the kit on 2026-12-22: product names and course paths were taken out of the code and its comments.
Doc comments still use that course's sample wording in places (slips such as 接龍, a store manager's phone); the
components themselves take any text. Left out: one film's printed spec page and one film's set of room stations
(they drew that course's own content); see `references/library.md`, "What the kit leaves out".
