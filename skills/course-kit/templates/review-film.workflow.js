export const meta = {
  name: 'review-finished-film',
  description: 'Independent review of one finished film: a scoring reviewer and a narrow never-wrong sweep side by side, then a refuter; the director rules on every finding',
  phases: [
    { title: 'Review', detail: 'one reviewer does the whole brief and scores; a second checks the never-wrong list over the whole film' },
    { title: 'Refute', detail: 'one refuter tries to disprove every finding from the film and the binding texts' },
  ],
}

// Template: independent review of one finished film (references/method.md, section 11).
// Run with the Workflow tool: {scriptPath: "<this file>", args: {...}}. args is a JSON object, not a string:
//   course     absolute path of the course folder
//   unit       "u01"; the film is <unit>/renders/<unit>-final.mp4
//   round      review round, a number from 1; the agents write under <unit>/renders/qa/review<round>/
//   brief      absolute path of the course's review brief (what the films are, the axes and pass line, severities)
//   absolutes  the course's never-wrong list, one string: what may never be on screen, which label or qualifier must
//              stand with what, who may not be shown how. Write each one so that a frame can answer it.
//   model      optional: the model of every agent (default "opus"); never left to inherit the session's
//
// What the director does with the result: rules on EVERY finding in writing, in RULINGS.md beside the review (fix, with
// the exact change; stays, with the reason; or refused). The refuter's verdict is evidence and not the ruling: a refuted
// finding can still be upheld when the storyboard itself is at fault, and a finding that both texts allow can be ruled
// to stay. An unverified finding is open, not refuted. The rulings to fix go, word for word, to fix-film.workflow.js.
//
// A launch with placeholder args really runs and starts its agents: there is no dry launch. To save the script for a
// session, make its first launch a real one.

const need = ['course', 'unit', 'round', 'brief', 'absolutes']
const missing = need.filter((k) => !args || !args[k])
if (missing.length) throw new Error(`args needs ${need.join(', ')}; missing: ${missing.join(', ')}`)
const MODEL = args.model || 'opus'
const { course, unit, round } = args
const FILM = `${course}/${unit}/renders/${unit}-final.mp4`
const QA = `${course}/${unit}/renders/qa/review${round}`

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

const FULL = {
  type: 'object',
  properties: {
    scores: {
      type: 'array',
      items: {
        type: 'object',
        properties: { axis: { type: 'string' }, score: { type: 'number' }, why: { type: 'string' } },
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

const SWEEP = {
  type: 'object',
  properties: {
    verdict: { type: 'string' },
    findings: FINDING_LIST,
    coverage: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          check: { type: 'string', enum: ['strings', 'absolutes', 'corner-zones', 'small-text', 'captions'] },
          covered: { type: 'string', enum: ['whole film', 'sampled', 'not done'] },
          note: { type: 'string' },
        },
        required: ['check', 'covered', 'note'],
      },
    },
    report_path: { type: 'string' },
  },
  required: ['verdict', 'findings', 'coverage', 'report_path'],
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
    missed: { type: 'string' },
  },
  required: ['verdicts', 'missed'],
}

const common = (folder, report) => `Course folder: ${course} (paths below are relative to it). The subject is the finished film of unit ${unit}, review round ${round}: ${FILM}, a narrated zh-TW teaching film whose picture is drawn by code. You did not make it. Read the course's review brief first, ${args.brief}, and follow it: it says what the film is, what to look for, how findings are graded and what you may not open. Where it does not define the severities: P0 = wrong or misleading, or something that may never be shown; P1 = a fault a viewer would notice; P2 = small.

The binding texts: ${unit}/STORYBOARD.md (its opening conventions and the beat table of each scene) and ${unit}/work/STORYBOARD-RULINGS.md when present (a ruling wins over the storyboard, a later ruling over an earlier one). ${unit}/work/cues.json and ${unit}/work/timeline.json give the beats their times.

Limits: change no project file, render nothing, run no git command, use no web search and no paid service, read no .env or credential file. Write only inside your own folder, ${folder}/ (make it; other agents work beside you), and put your report there as ${report}. Take frames from the finished film with ffmpeg, for example \`ffmpeg -v error -ss <seconds> -i "${FILM}" -frames:v 1 <out.png>\`, and open them with the Read tool. You cannot listen to the film: say so where a point depends on hearing it.`

const fullPrompt = `${common(QA, 'REVIEW.md')}

You are the full reviewer. Do the whole brief: one pass of tiled sheets over the whole film (for example -vf "fps=1/2,scale=640:-1,tile=4x4"), then full-size frames wherever a sheet raises a doubt, and a still every 0.2 s where timing is the point. Score every axis the brief names, with the reason for each score; for an axis under the brief's pass line, name what would bring it over. Report only what you saw in a frame you can name, and do not pad. Give the findings the ids F1, F2, … and return the scores, a one-line verdict, the findings and what you found clean.`

const sweepPrompt = `${common(`${QA}/abs`, 'ABSOLUTES.md')}

You are the second reviewer, with a narrower job than the brief's: the things that must never be wrong in this film. Do not score. Go through the WHOLE film at one frame a second, in tiled sheets of at most 12 frames so that the text can be read, with full-size frames wherever text is small. Five checks:
1. strings: every string on screen against the storyboard's exact words, character by character: a wrong character, a figure that differs, a sum that does not close, one thing worded two ways in two places, wording that is not Taiwan usage.
2. absolutes: the course's list below, each item by name, on every frame. Look hardest where a scene changes subject: a label, mark or name of the scene before that is still up over a picture it does not belong to, or one that leaves before its statement does.
3. corner-zones: the corners and bands the treatment and the brief keep for tags, logo and captions hold nothing else, also at the end of a camera push, and the tag that stands there is the right one for the picture under it.
4. small-text: every source line, qualifier and label arrives with its statement, stays until the statement leaves, is up long enough to be read and is at or above the size floor the brief or the treatment gives (when neither gives one: 40 px at 1920 wide for text a viewer must read).
5. captions: ${unit}/work/captions.srt: a wrong character, a name split over two captions, a caption under 0.8 s.

The course's absolutes:
${args.absolutes}

Give the findings the ids A1, A2, …. In coverage say for each of the five checks whether you did it over the whole film, only sampled it (say where) or did not do it. A check you sampled is never reported as complete.`

phase('Review')
const [full, sweep] = await parallel([
  () => agent(fullPrompt, { label: `review ${unit} full`, phase: 'Review', schema: FULL, model: MODEL, agentType: 'general-purpose' }),
  () => agent(sweepPrompt, { label: `review ${unit} never-wrong`, phase: 'Review', schema: SWEEP, model: MODEL, agentType: 'general-purpose' }),
])

const errors = []
if (!full) errors.push('the full reviewer did not return')
if (!sweep) errors.push('the never-wrong reviewer did not return')
const all = [...((full && full.findings) || []), ...((sweep && sweep.findings) || [])]
log(`${unit}: ${all.length} findings (${all.filter((f) => f.severity === 'P0').length} P0, ${all.filter((f) => f.severity === 'P1').length} P1)${errors.length ? `; ${errors.join('; ')}` : ''}`)

let refuted = null
if (all.length) {
  phase('Refute')
  const refutePrompt = `${common(`${QA}/refute`, 'REFUTE.md')}

You are the refuter. Two reviewers reported the findings below. You did not write them and owe them nothing: try to DISPROVE each one from the film itself (the frames around the stated time at full size, and a still every 0.2 s where timing is the claim) and from the binding texts, the brief and the course's absolutes.
- refuted = the frame does not show what is claimed, or a ruling or the storyboard asks for exactly what is on screen, or the measure is inside the rule. When you refute because the storyboard asks for it, say so in those words: the director may still change the storyboard.
- stands = you see the fault yourself in a frame you name.
- unverified = you could not settle it.
Return one verdict for every finding id, with the severity you would give it (say why when it differs from the reviewer's). In missed, name anything serious that neither reviewer reported, with its time and frame, or "none".

The course's absolutes:
${args.absolutes}

Findings:
${JSON.stringify(all, null, 1)}`
  try {
    refuted = await agent(refutePrompt, { label: `refute ${unit}`, phase: 'Refute', schema: VERDICTS, model: MODEL, agentType: 'general-purpose' })
  } catch (e) {
    errors.push(String((e && e.message) || e))
  }
  if (!refuted) errors.push('the refuter did not return: every finding is unverified')
}

const by = new Map(((refuted && refuted.verdicts) || []).map((v) => [v.id, v]))
// a finding without a verdict is unverified, never refuted
const findings = all.map((f) => {
  const v = by.get(f.id)
  return { ...f, verdict: v ? v.verdict : 'unverified', refuter_severity: v ? v.severity : '', why: v ? v.why : '' }
})
return {
  unit,
  round,
  folder: QA,
  scores: full && full.scores,
  verdict: full && full.verdict,
  clean: full && full.clean,
  never_wrong: sweep && { verdict: sweep.verdict, coverage: sweep.coverage },
  findings,
  missed: refuted ? refuted.missed : '',
  ...(errors.length ? { errors } : {}),
}
