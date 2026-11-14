# Common brief for scene builders (cloud course, units 3 on)

Your message names your unit, group, frame count and scratch folder. This file is the rest.
Course folder: `/Users/novalien0424/Projects/Generate_Video/videos/cloud-course` (repo root two
levels up). Python: `/Users/novalien0424/Projects/Generate_Video/.venv-mv/bin/python`.

## What this is
A Traditional Chinese course on cloud architecture for product managers who do not code, in one
look (波波線: a transit map; a request is a ride, places are stations; the order slip 小單 is the
character). The main session wrote the script, recorded the narration (the clock) and wrote the
storyboard. You build the picture for one group.

The user cares most about two things. R&D terms are explained, not just shown: each term lands
on its spoken word, where the idea is being shown, in a fixed grammar (the `研發術語` tag,
bilingual station signs, text-only chips, official AWS tiles, the `Vortex 參考` plate). And the
film feels alive without overacting: the narration turns on its PEAK lines (SCRIPT.md) and the
picture answers each one (小單's face and body, a hit on the board, a reaction in the scene).

## Read
- `BRIEF.md`; `TREATMENT.md` in full; `COURSE.md` `## Focus`.
- `shared/README.md` in full (conventions, components, brand, rules, sound events, the measured
  engine notes, the terms kit and the props kit). Kit sheets: `shared/kit2/` (terms),
  `shared/kit3/` (props). Use the kits; do not redraw what they hold.
- Your unit's `STORYBOARD.md` (your scenes are the requirement; skim the neighbours), `SCRIPT.md`,
  `work/timeline.json`, `work/cues.json` (`frame_group` is the frame inside your render).
- For a recurring card or stage, open the one earlier group that has it (read only): `ch04/hf/A`
  (cold open, title card), `ch03/hf/B` (demonstration stage, `示意` badge, control desk),
  `ch04/hf/C` (a second demonstration; takeaway, question, teaser and next-episode cards).

## Start from
Your project is scaffolded (`<unit>/hf/<group>`, a template `build.py`). In `build.py`:
`terms.use(G, layout="course2")` and `props.use(G)`. Commands:
`scripts/hfgroup.py build|check|review|stills|render <unit> <group>` (engine `hyperframes@0.9.41`).

## Course rules (on top of your standing rules, the treatment and the README)
- On-screen words are exactly the `code` text in the beat tables.
- The `研發術語` tag is up only where the tables say (`S.termTag().in(f).out(f)`). AWS tiles,
  chips, bilingual signs and the `Vortex 參考` plate or mark come only from the terms kit;
  official icons are never altered; a technology without an AWS tile is text only.
- AWS tiles and the `Vortex 參考` mark belong to the real product: dock them on a real-product
  or generic example, never on the tea shop's own objects.
- A demonstration shows only what the tool does: nothing restarts or recovers by itself.
  Demonstration scenes carry the `示意` badge and the control desk.
- 小單 is at least 10 % of frame height in story shots, reacts on every PEAK line, stays serious
  in serious scenes, and stays off the corner logo on ink cards.
- Keep clear: the top-left 300 × 124 px while the tag is up; the bottom-right 290 × 120 px always.
- Arrivals come from an edge, by flip, by unfolding, by line or from oversize; never a fade from
  nothing or a scale from zero; never three pushes in a row.
- Title, takeaway, question and next-episode cards follow the earlier units (logo positions per
  `## Brand`).
- Sound events: write `<unit>/work/sfx-events-<group>.json` as the README describes; effects only
  where something visibly happens; at most about 6 in any 2 s window. Re-export it whenever the
  timeline changes.

## Boundaries
Write only your own `<unit>/hf/<group>`, your sfx-events file and your scratch folder. Do not edit
`shared/`, the scripts, STORYBOARD / SCRIPT or another group, and never run `build` or `sync` on
another group. No commits.

## Report (in addition to your standing report)
Stills that show every sign, chip, AWS tile and prop state; the sfx event count and the busiest
2 s window; anything in the kits you had to work around.
