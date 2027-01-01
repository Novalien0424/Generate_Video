export const meta = {
  name: 'fix-reviewed-film',
  description: 'Fix round after a film review: one fixer per picture group with the director\'s rulings, then an independent check of every fix, and one more pass where the check fails',
  phases: [
    { title: 'Fix', detail: 'one fixer per group makes exactly the ruled changes, builds, checks and looks at stills' },
    { title: 'Check', detail: 'an independent checker per group judges each fix on its own stills and looks for damage' },
    { title: 'Refix', detail: 'only where the check fails: one more fixer pass and a second check' },
  ],
}

// Template: the fix round after review-film.workflow.js (references/method.md, section 11).
// Run with the Workflow tool: {scriptPath: "<this file>", args: {...}}. args is a JSON object, not a string:
//   course      absolute path of the course folder
//   kit         absolute path of the course-kit skill
//   python      the interpreter hfgroup.py runs with
//   unit        "u01"
//   round       the review round these rulings come from; its papers are under <unit>/renders/qa/review<round>/
//   items       [{group: "A", start: 0, findings: "F2 (P1) S01 b3, 0:14: …the director's ruling, word for word…"}, ...]
//               start = the second of the film at which the group begins; one item per group
//   brief       optional: absolute path of the course's own fix brief
//   model       optional: the model of every agent (default "opus"); never left to inherit the session's
//   fixerModel, checkerModel   optional: the model of one role, when they differ
//   fixerType   optional: the fixers' agent type (default "video-implementer"; "general-purpose" where the project
//               does not define that type)
//
// Give a ruling that names a shared file to ONE group: the groups are fixed at the same time. Nothing is rendered here.
// The director renders the groups whose ok_to_render is true, and first deals with every entry in other_users: a changed
// shared part is rebuilt and looked at in each film that uses it. A launch with placeholder args really runs.

const need = ['course', 'kit', 'python', 'unit', 'round', 'items']
const missing = need.filter((k) => !args || !args[k])
if (missing.length || !Array.isArray(args.items)) throw new Error(`args needs ${need.join(', ')} (items a list); missing: ${missing.join(', ') || 'none'}`)
const { course, unit, round, items } = args
const bad = items.filter((it) => !it.group || typeof it.start !== 'number' || !it.findings)
if (bad.length) throw new Error(`every item needs group, start (seconds, a number) and findings: ${JSON.stringify(bad)}`)
if (new Set(items.map((it) => it.group)).size !== items.length) throw new Error('one item per group: two fixers must not work in one project')
const FIXER = { model: args.fixerModel || args.model || 'opus', agentType: args.fixerType || 'video-implementer' }
const CHECKER = { model: args.checkerModel || args.model || 'opus', agentType: 'general-purpose' }
const HF = `"${args.python}" "${args.kit}/scripts/hfgroup.py" --course "${course}"`

const FIX = {
  type: 'object',
  properties: {
    results: {
      type: 'array',
      items: {
        type: 'object',
        properties: { id: { type: 'string' }, state: { type: 'string', enum: ['done', 'partly', 'not done'] }, note: { type: 'string' } },
        required: ['id', 'state', 'note'],
      },
    },
    check: { type: 'string' },
    frames: { type: 'integer' },
    stills: { type: 'array', items: { type: 'string' } },
    shared_changed: { type: 'array', items: { type: 'string' } },
  },
  required: ['results', 'check', 'frames', 'stills', 'shared_changed'],
}

const CHECK = {
  type: 'object',
  properties: {
    verdicts: {
      type: 'array',
      items: {
        type: 'object',
        properties: { id: { type: 'string' }, fixed: { type: 'string', enum: ['fixed', 'not fixed', 'partly', 'cannot tell'] }, note: { type: 'string' } },
        required: ['id', 'fixed', 'note'],
      },
    },
    regressions: { type: 'array', items: { type: 'string' } },
    other_users: { type: 'array', items: { type: 'string' } },
    ok_to_render: { type: 'boolean' },
  },
  required: ['verdicts', 'regressions', 'other_users', 'ok_to_render'],
}

const common = (it) => `Course folder: ${course} (paths below are relative to it). The subject is picture group ${it.group} of unit ${unit}, a finished, narrated zh-TW teaching film whose picture is drawn by code; the group's project is ${unit}/hf/${it.group}/. Group ${it.group} starts at ${it.start} s of the film: the times in the review are film time, so take that off for group time, and multiply by the timeline's frame rate for a frame.

Read first: TREATMENT.md (the look, and what it forbids); the storyboard rows of the beats named below in ${unit}/STORYBOARD.md; ${unit}/work/STORYBOARD-RULINGS.md when present (a ruling wins over the storyboard, a later one over an earlier one); ${unit}/work/checks/group-${it.group}-fixes.md when present (what earlier rounds did). The review's notes and frames are under ${unit}/renders/qa/review${round}/.

Stills: \`${HF} stills ${unit} ${it.group} <frame,frame,…>\` writes ${unit}/hf/${it.group}/stills/${it.group}-f<frame, 4 digits>.png from the built project. The delivered render is ${unit}/renders/groups/${it.group}.mp4 (when it is gone, the same moment of ${unit}/renders/${unit}-final.mp4); take its frames with ffmpeg at the same width before comparing. A still can draw a 3D turn flat or a few pixels off where the render does not: do not call that a fault or a regression, say that the turn is to be judged on the render.

Limits: no delivery render (the director starts it), no git command, no web search, no paid service, no .env or credential file.`

const fixPrompt = (it, extra) => `${common(it)}

You fix this group after the film's independent review.${args.brief ? ` The course's fix brief binds you: read ${args.brief} first.` : ''} The director's rulings, word for word; make exactly these changes and nothing else:
${it.findings}
${extra || ''}
Rules that matter most here:
- The group's frame count does not change and no cue moves.
- No new string on screen unless a ruling above gives it word for word.
- A comment in the scene code goes on its own line: a // in the middle of a line removes the code after it.
- Change no shared file (the kit, the course's shared parts, the unit's hf/filmkit.py, another group's project) unless a ruling above names that file. When a fix cannot be made in the group's own code, leave it, and report it as not done with the reason.
- A fix uses only what the treatment allows: no fill, edge, shadow or effect it rules out, even where one would solve the point more easily.
- The zones the treatment keeps clear stay clear, and text a viewer must read stays at or above its floor (${args.kit}/references/builder-brief.md, "Composition").

Steps:
1. Edit, then \`${HF} build ${unit} ${it.group}\` and \`${HF} check ${unit} ${it.group}\`: it must end ok; name every warning and whether it was there before.
2. Take stills of every changed moment (before the cue, on it, and after the move has settled) and look at them. Then take one untouched moment of every scene of the group and compare it with the same frame of the delivered render.
3. Copy the stills that prove each fix to ${unit}/hf/${it.group}/stills/review${round}/.
4. Append a section "Review round ${round} fixes" to ${unit}/work/checks/group-${it.group}-fixes.md: per finding what changed (file and lines), the stills that show it, and what could not be done and why.
Return for every finding id done, partly or not done with one line; the check's result; the group's frame count; the paths of the proving stills; every shared file you changed (an empty list when none).`

const checkPrompt = (it, fix, name) => `${common(it)}

You check a fix round you did not make. Change no project file and do not build: the only thing you write in the project is stills, and crops and copies go into your own folder, ${unit}/renders/qa/fix${round}/${name}-${it.group}/ (make it). The rulings that were to be carried out:
${it.findings}

The fixer's report, which is a claim and not evidence:
${JSON.stringify(fix, null, 1)}

First, for every finding id: is the fault gone ON SCREEN, on stills you took yourself, judged against the ruling, the storyboard row and the rulings file? A ruling with two parts is fixed only when both are; otherwise partly. Then look for damage:
1. The group's frame count equals the one ${unit}/work/timeline.json gives it.
2. \`${HF} check ${unit} ${it.group}\` ends ok.
3. In each scene of the group, three moments the fixes did not aim at match the same frames of the delivered render; name every difference.
4. Around each changed moment, a still every 0.2 s for 2 s: something covered, cut by the frame edge or standing in a zone kept clear, a string no ruling gave, a jump, a fill, edge or effect the treatment does not allow.
5. When a shared file was changed, by the report or by its date: search the whole course for every other group and film that uses the changed part, also those that override it, and list each in other_users with what to look at there.
Return a verdict for every finding id, the regressions (an empty list when none), other_users (an empty list when no shared file changed) and ok_to_render: false when a finding is not fixed or only partly, when you cannot tell, or when there is a regression a viewer would see.`

// A failed agent is reported, never read as a pass.
const run = async (prompt, opts) => {
  try {
    return (await agent(prompt, opts)) || { error: `${opts.label} did not return` }
  } catch (e) {
    return { error: `${opts.label}: ${String((e && e.message) || e)}` }
  }
}

const results = await pipeline(
  items,
  (it) => run(fixPrompt(it), { label: `fix ${unit} ${it.group}`, phase: 'Fix', schema: FIX, ...FIXER }),
  async (fix, it) => ({
    fix,
    check: fix.error ? null : await run(checkPrompt(it, fix, 'check'), { label: `check ${unit} ${it.group}`, phase: 'Check', schema: CHECK, ...CHECKER }),
  }),
  async (r, it) => {
    const out = { group: it.group, ...r, ok_to_render: !!(r.check && r.check.ok_to_render) }
    if (!r.check || r.check.error || r.check.ok_to_render) return out
    const extra = `
A first fix round was made, and an independent check found it short. Its result:
${JSON.stringify(r.check, null, 1)}
Put right what it names (a finding not fixed or only partly, a regression) and change nothing else.
`
    const refix = await run(fixPrompt(it, extra), { label: `refix ${unit} ${it.group}`, phase: 'Refix', schema: FIX, ...FIXER })
    if (refix.error) return { ...out, refix }
    // the second check also hears of shared files the first pass changed
    const both = { ...refix, shared_changed: [...new Set([...r.fix.shared_changed, ...refix.shared_changed])] }
    const recheck = await run(checkPrompt(it, both, 'recheck'), { label: `recheck ${unit} ${it.group}`, phase: 'Refix', schema: CHECK, ...CHECKER })
    return { ...out, refix, recheck, ok_to_render: !!recheck.ok_to_render }
  },
)
const groups = results.map((x, i) => x || { group: items[i].group, ok_to_render: false, error: 'the fix round did not return' })
log(`${unit}: ${groups.filter((g) => g.ok_to_render).length} of ${groups.length} groups may be rendered`)
return { unit, round, groups }
