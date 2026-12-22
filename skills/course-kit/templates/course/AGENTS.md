# Working agreements for this course folder

Read BRIEF.md, TREATMENT.md and COURSE.md before writing, building or revising a film. A later decision of the
course owner outranks this file and older notes; record it with its date in BRIEF.md.

## Tools
The course kit (skill `course-kit`): its `SKILL.md` gives the order of work and every command; its
`references/` hold the formats, the method, the builder brief, the picture library and revisions. Run the kit's
scripts from anywhere inside this folder (they find the course by its `course.json`).

## Who does what
- **Director** (the main session): script, facts, voice direction, storyboard, verdicts at every gate.
- **Fact checker**: independent, from files alone (`fact_check.sh`), or a fresh agent for checks that need tools.
- **Builders**: one group each, from the storyboard and the kit's `references/builder-brief.md`; they write only
  their own `<unit>/hf/<G>/` and `<unit>/work/sfx-events-<G>.json`.
- **Owner**: approves the plan, the paid steps and the finished film.

## Gates (details: the kit's references/method.md)
1. Script + FACTS.md → `lint_script.py` clean → independent fact check → one revision with a ruling on every
   finding → second check → the director's read → record the result in the unit's FACTS.md.
2. Voice: `voice.sh` with the owner's spend ceiling and words; then the voice check; retakes by scene.
3. Storyboard → lint again (cues) → picture groups built and checked (`hfgroup.py check` clean, review sheets read).
4. Sound, captions, chapters → `deliver.py all` → review of the encoded film → the owner's verdict.

## Never
- Spend (paid voice, API calls) without the owner's authorization for this job and its ceiling.
- Put credentials, account names or personal details into a file of this folder, a commit or a delegated prompt.
- Send a file course.json marks as local-only to an outside service.
- Edit generated HTML in `hf/`: change the group's `build.py` and rebuild.
