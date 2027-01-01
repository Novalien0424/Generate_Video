export const meta = {
  name: 'confirm-fixed-film',
  description: 'Confirmation round of one film after its fix round: a confirmer checks every ruled fix in the new final file, a fresh reviewer scores the film as it stands, then a refuter; the director rules on every new finding',
  phases: [
    { title: 'Confirm', detail: 'one agent checks every ruled fix and hunts for damage; beside it a reviewer who has not seen the film scores it' },
    { title: 'Refute', detail: 'one refuter tries to disprove every new finding from the film and the binding texts' },
  ],
}

// Template: the confirmation round after fix-film.workflow.js (references/method.md, section 11).
// Run it when the fixed groups are rendered and the film is assembled again.
// Run with the Workflow tool: {scriptPath: "<this file>", args: {...}}. args is a JSON object, not a string:
//   course     absolute path of the course folder
//   unit       "u01"; the film is <unit>/renders/<unit>-final.mp4
//   round      the review round the fixes answer, a number from 1 (the same one fix-film.workflow.js was given). Its
//              papers, RULINGS.md among them, are read from <unit>/renders/qa/review<round>/; this run writes under
//              the next one, <unit>/renders/qa/review<round+1>/
//   groups     the picture groups that were rendered again, a list: ["A", "C"]
//   brief      absolute path of the course's review brief (what the films are, the axes and pass line, severities, the
//              required labels, clear zones and limits)
//   axes       the names of the axes the brief scores, a list: ["readability", "motion", ...]; each must get a score
//   limits     optional: the course's hard limits for the agents, one string (folders and files no agent may open)
//   model      optional: the model of every agent (default "opus"); never left to inherit the session's
//   confirmerModel, scorerModel, refuterModel   optional: the model of one role, when they differ
//
// What the director does with the result: deals with every entry of open_fixes, and rules on EVERY new finding in
// writing, in RULINGS.md in this round's folder. The refuter's verdict is evidence and not the ruling. An unverified
// finding is open, not refuted. A second fix pass is fix-film.workflow.js again, with round = the round this run returns.
//
// A launch with placeholder args really runs and starts its agents: there is no dry launch.

const need = ['course', 'unit', 'round', 'groups', 'brief', 'axes']
const missing = need.filter((k) => !args || !args[k])
if (missing.length) throw new Error(`args needs ${need.join(', ')}; missing: ${missing.join(', ')}`)
const { course, unit, round, groups, axes } = args
// a round given as "1" would make the next one "11"
if (!Number.isInteger(round) || round < 1) throw new Error(`round must be a whole number from 1, not ${JSON.stringify(round)}`)
const names = (list) => Array.isArray(list) && list.length > 0 && list.every((x) => typeof x === 'string' && x) && new Set(list).size === list.length
if (!names(groups) || !names(axes)) throw new Error('groups and axes must each be a list of different names, not empty')
const CONFIRMER = { model: args.confirmerModel || args.model || 'opus', agentType: 'general-purpose' }
const SCORER = { model: args.scorerModel || args.model || 'opus', agentType: 'general-purpose' }
const REFUTER = { model: args.refuterModel || args.model || 'opus', agentType: 'general-purpose' }
const FILM = `${course}/${unit}/renders/${unit}-final.mp4`
const BEFORE = `${course}/${unit}/renders/qa/review${round}`
const QA = `${course}/${unit}/renders/qa/review${round + 1}`

const FINDING_LIST = {
  type: 'array',
  items: {
    type: 'object',
    properties: {
      id: { type: 'string' },
      severity: { type: 'string', enum: ['P0', 'P1', 'P2'] },
      time: { type: 'string' },
      scene_beat: { type: 'string' },
      on_screen: { type: 'string' },
      should_be: { type: 'string' },
      frame: { type: 'string' },
    },
    required: ['id', 'severity', 'time', 'scene_beat', 'on_screen', 'should_be', 'frame'],
  },
}

const CONFIRM = {
  type: 'object',
  properties: {
    fixes: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          id: { type: 'string' },
          state: { type: 'string', enum: ['fixed', 'partly', 'not fixed', 'not checked'] },
          note: { type: 'string' },
          frame: { type: 'string' },
        },
        required: ['id', 'state', 'note', 'frame'],
      },
    },
    left_as_was: { type: 'array', items: { type: 'string' } },
    joins: {
      type: 'array',
      items: {
        type: 'object',
        properties: { join: { type: 'string' }, time: { type: 'string' }, clean: { type: 'boolean' }, note: { type: 'string' } },
        required: ['join', 'time', 'clean', 'note'],
      },
    },
    findings: FINDING_LIST,
    only_sampled: { type: 'string' },
    verdict: { type: 'string' },
    report_path: { type: 'string' },
  },
  required: ['fixes', 'left_as_was', 'joins', 'findings', 'only_sampled', 'verdict', 'report_path'],
}

const SCORED = {
  type: 'object',
  properties: {
    scores: {
      type: 'array',
      minItems: axes.length,
      maxItems: axes.length,
      items: {
        type: 'object',
        properties: { axis: { type: 'string', enum: axes }, score: { type: 'number' }, why: { type: 'string' } },
        required: ['axis', 'score', 'why'],
      },
    },
    verdict: { type: 'string' },
    findings: FINDING_LIST,
    clean: { type: 'string' },
    report_path: { type: 'string' },
  },
  required: ['scores', 'verdict', 'findings', 'clean', 'report_path'],
}

const VERDICTS = {
  type: 'object',
  properties: {
    verdicts: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          id: { type: 'string' },
          verdict: { type: 'string', enum: ['stands', 'refuted', 'unverified'] },
          severity: { type: 'string', enum: ['P0', 'P1', 'P2'] },
          why: { type: 'string' },
          frame: { type: 'string' },
        },
        required: ['id', 'verdict', 'severity', 'why'],
      },
    },
  },
  required: ['verdicts'],
}

const common = (folder, report) => `Course folder: ${course} (paths below are relative to it). The subject is the finished film of unit ${unit} as it is now: ${FILM}, a narrated zh-TW teaching film whose picture is drawn by code. You did not make it. This is review round ${round + 1}, a confirmation round: the film was reviewed, the director ruled on every finding in ${BEFORE}/RULINGS.md, fixes were made and the film was assembled again. Those rulings bind you: what they say stays, stays, and is not reported again. Read the course's review brief first, ${args.brief}, and follow it: it says what the film is, what to look for, how findings are graded and what you may not open. Where it does not define the severities: P0 = wrong or misleading, or something that may never be shown; P1 = a fault a viewer would notice; P2 = small.

The binding texts: TREATMENT.md (the look and what it forbids), ${unit}/STORYBOARD.md (its opening conventions and the beat table of each scene) and ${unit}/work/STORYBOARD-RULINGS.md when present (a ruling wins over the storyboard, a later ruling over an earlier one). ${unit}/work/cues.json and ${unit}/work/timeline.json give the beats their times and the groups their place in the film.

Limits: change no project file, render nothing, run no git command, use no web search and no paid service, read no .env or credential file. Write only inside your own folder, ${folder}/ (make it), and put your report there as ${report}. Other agents work beside you: do not read their papers. Take frames from the finished film with ffmpeg, for example \`ffmpeg -v error -ss <seconds> -i "${FILM}" -frames:v 1 <out.png>\`, and open them with the Read tool. You cannot listen to the film: say so where a point depends on hearing it.${args.limits ? `\nThe course's own hard limits: ${args.limits}` : ''}`

const confirmPrompt = `${common(`${QA}/confirm`, 'CONFIRM.md')}

You are the confirmer. You did not make the fixes and you trust no report: a note that says "done" is a claim, not evidence. The groups rendered again: ${groups.join(', ')}.
1. The fixes. Read ${BEFORE}/RULINGS.md, ${BEFORE}/REVIEW.md, ${BEFORE}/abs/ABSOLUTES.md when present, and the section "Review round ${round} fixes" of ${unit}/work/checks/group-<group>-fixes.md for each of those groups. For EVERY finding the rulings say is to be fixed, go to its time in the new film and look yourself: full-size frames every 0.1 to 0.2 s across the moment and for one second each side. Return one line per finding id: fixed, partly, not fixed or not checked, with what you saw and a frame. A ruling with two parts is fixed only when both are. Where a fix note says that something was left as it was or not done, or names a side effect, look at that too, and say in left_as_was whether a viewer would accept it (an empty list when there is no such note).
2. Damage. Go through the whole of each group rendered again at two frames a second, in tiled sheets of at most 12 frames (for example -vf "fps=2,scale=640:-1,tile=4x3"), with full-size frames where in doubt. Look for: anything covered, cut by the frame edge or standing in a zone the brief or the treatment keeps clear; a statement without a label, qualifier or source line the brief requires for it; an element that jumps, pops or is left behind; text a viewer must read under the size floor; a colour or an effect the treatment does not allow; a stretch of 2.5 s or more in which nothing moves; anything the storyboard and its rulings do not allow.
3. Joins. At EVERY group boundary of the film (timeline.json), each single frame for half a second on both sides: a black or blank frame, a jump of the same object, a tag or strip that flickers. Return one entry per boundary.
Give new findings the ids N1, N2, …; a fault in a ruled fix belongs in its line under fixes and is not repeated as a new finding. In only_sampled name every part of this you sampled or left out, or "none". End with a one-line verdict: deliverable as it is, or what must change first.`

const scorePrompt = `${common(QA, 'REVIEW.md')}

You are a fresh reviewer: you have not seen this film before, and you score it as it stands now. Of the earlier round read only the rulings, ${BEFORE}/RULINGS.md, so that you do not report again what the director ruled stays. Do NOT read the earlier review, its scores or its frames, or the fix notes (${unit}/work/checks/group-*-fixes.md), and do not let the rulings tell you how good the film is.

Do the brief's whole review: one pass of tiled sheets over the whole film, a frame every 2 s at most (for example -vf "fps=1/2,scale=640:-1,tile=4x4"), then full-size frames wherever a sheet raises a doubt, and a still every 0.2 s where timing is the point. Take particular care over composition (a frame that is thin, crowded or unbalanced; the zones kept clear), over every text a viewer must read, and over motion (anything that pops, jumps or freezes).

Score every one of these axes once, under exactly these names, on the brief's scale and with the reason for each: ${axes.join('; ')}. Score honestly: a score just under the pass line is more use than a kind one on it. For an axis under the brief's pass line, name what would bring it over. Report only what you saw in a frame you can name, and do not pad. Give the findings the ids G1, G2, … and return the scores, a one-line verdict, the findings and what you found clean.`

phase('Confirm')
const [confirm, scored] = await parallel([
  () => agent(confirmPrompt, { label: `confirm ${unit}`, phase: 'Confirm', schema: CONFIRM, ...CONFIRMER }),
  () => agent(scorePrompt, { label: `score ${unit}`, phase: 'Confirm', schema: SCORED, ...SCORER }),
])

const errors = []
if (!confirm) errors.push('the confirmer did not return: no fix is confirmed')
else if (!confirm.fixes.length) errors.push('the confirmer returned no fix line: no fix is confirmed')
if (!scored) errors.push('the scoring reviewer did not return')
else {
  const unscored = axes.filter((a) => !scored.scores.some((s) => s.axis === a))
  if (unscored.length) errors.push(`not scored: ${unscored.join(', ')}`)
}
const openFixes = ((confirm && confirm.fixes) || []).filter((f) => f.state !== 'fixed')
const all = [...((confirm && confirm.findings) || []), ...((scored && scored.findings) || [])]
log(`${unit}: ${openFixes.length} fixes not confirmed, ${all.length} new findings (${all.filter((f) => f.severity !== 'P2').length} above P2)${errors.length ? `; ${errors.join('; ')}` : ''}`)

let refuted = null
if (all.length) {
  phase('Refute')
  const refutePrompt = `${common(`${QA}/refute`, 'REFUTE.md')}

You are the refuter. Two reviewers reported the findings below on the film as it is now. You did not write them and owe them nothing: try to DISPROVE each one from the film itself (the frames around the stated time at full size, and a still every 0.1 to 0.2 s where timing is the claim) and from the binding texts, the brief and ${BEFORE}/RULINGS.md.
- refuted = the frame does not show what is claimed, or a ruling or the storyboard asks for exactly what is on screen, or the measure is inside the rule. When you refute because a ruling or the storyboard asks for it, say so in those words: the director may still change it.
- stands = you see the fault yourself in a frame you name.
- unverified = you could not settle it.
Return one verdict for every finding id, with the severity you would give it (say why when it differs from the reviewer's).

Findings:
${JSON.stringify(all, null, 1)}`
  try {
    refuted = await agent(refutePrompt, { label: `refute ${unit}`, phase: 'Refute', schema: VERDICTS, ...REFUTER })
  } catch (e) {
    errors.push(String((e && e.message) || e))
  }
  if (!refuted) errors.push('the refuter did not return: every new finding is unverified')
}

const by = new Map(((refuted && refuted.verdicts) || []).map((v) => [v.id, v]))
// a finding without a verdict is unverified, never refuted
const findings = all.map((f) => {
  const v = by.get(f.id)
  return { ...f, verdict: v ? v.verdict : 'unverified', refuter_severity: v ? v.severity : '', why: v ? v.why : '' }
})
return {
  unit,
  round: round + 1,
  folder: QA,
  scores: scored && scored.scores,
  open_fixes: openFixes,
  findings,
  confirm,
  scored,
  verdicts: refuted && refuted.verdicts,
  ...(errors.length ? { errors } : {}),
}
