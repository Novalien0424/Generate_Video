export const meta = {
  name: 'review-picture-groups',
  description: 'Independent review of built picture groups against their storyboard, then a refutation pass; the director rules on what survives',
  phases: [
    { title: 'Review', detail: 'one reviewer per group reads the storyboard and looks at every cue frame' },
    { title: 'Refute', detail: 'one refuter per group tries to disprove each finding from the stills' },
  ],
}

// Template: independent review of built picture groups (references/method.md, "Reviewing many groups").
// Run with the Workflow tool: {scriptPath: "<this file>", args: {...}}. args is a JSON object, not a string:
//   course   absolute path of the course folder
//   kit      absolute path of the course-kit skill
//   python   the interpreter hfgroup.py runs with
//   scratch  absolute path of a scratch folder; every agent gets its own subfolder in it
//   groups   [{unit: "u01", group: "A", scenes: "S01-S03"}, ...]
//   rules    optional: the course's own picture rules (standing tags, what may stand beside what), one string
//   model    optional: the model of every agent (default "opus"); never left to inherit the session's

const need = ['course', 'kit', 'python', 'scratch', 'groups']
const missing = need.filter((k) => !args || !args[k])
if (missing.length || !Array.isArray(args.groups)) throw new Error(`args needs ${need.join(', ')} (groups a list); missing: ${missing.join(', ') || 'none'}`)
const MODEL = args.model || 'opus'

const FINDINGS = {
  type: 'object',
  properties: {
    accept_as_built: { type: 'boolean' },
    summary: { type: 'string' },
    findings: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          severity: { type: 'string', enum: ['must-fix', 'should-fix', 'note'] },
          kind: { type: 'string', enum: ['wrong-string', 'extra-content', 'missing-content', 'composition', 'legibility', 'occlusion', 'tag-rule', 'figure', 'picture-vs-voice', 'seam', 'other'] },
          scene_beat: { type: 'string' },
          frames: { type: 'string' },
          what: { type: 'string' },
          evidence: { type: 'string' },
          fix: { type: 'string' },
        },
        required: ['severity', 'kind', 'scene_beat', 'frames', 'what', 'evidence', 'fix'],
      },
    },
  },
  required: ['accept_as_built', 'summary', 'findings'],
}

const VERDICTS = {
  type: 'object',
  properties: {
    verdicts: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          index: { type: 'integer' },
          verdict: { type: 'string', enum: ['confirmed', 'refuted', 'cannot-tell'] },
          why: { type: 'string' },
        },
        required: ['index', 'verdict', 'why'],
      },
    },
  },
  required: ['verdicts'],
}

const common = (g, role) => `Course folder: ${args.course} (paths below are relative to it). The subject is the picture of group ${g.group} (scenes ${g.scenes}) of unit ${g.unit}, a narrated zh-TW teaching film whose picture is drawn by code at 1920x1080, 30 fps. Change no project file, run no git command, call no paid service, read no .env or credential file. Shell commands are read-only, with two exceptions:
- a frame that is on no sheet, at most six times: \`"${args.python}" "${args.kit}/scripts/hfgroup.py" --course "${args.course}" stills ${g.unit} ${g.group} <frame>\` (writes ${g.unit}/hf/${g.group}/stills/${g.group}-f<frame, 4 digits>.png);
- crops, montages and any other scratch image go only into your own folder, ${args.scratch}/${role}-${g.unit}-${g.group}/ (make it; other agents work beside you).

What exists: ${g.unit}/SCRIPT.md (NARRATION is spoken, VISUAL gives the on-screen strings in backticks), ${g.unit}/STORYBOARD.md (a beat table per scene), ${g.unit}/work/STORYBOARD-NOTES.md and STORYBOARD-RULINGS.md when present (a ruling wins over the storyboard), ${g.unit}/work/cues.json (each cue's id, group and frame_group), and in ${g.unit}/hf/${g.group}/review/: review-cues*.jpg (one 480 px tile per cue frame, labelled with cue and frame; the -420 versions test legibility at phone width), review-beats.jpg, review-seam-*.jpg, review-phone.jpg. Open images with the Read tool. The builder's code is ${g.unit}/hf/${g.group}/build.py: read it only to settle what a frame cannot.${args.rules ? `\n\nThis course's picture rules: ${args.rules}` : ''}`

const reviewPrompt = (g) => `${common(g, 'review')}

Review the group as a strict director would before accepting it. First check that the cue sheets are newer than build.py; if not, return one must-fix finding of kind other, "stale sheets", and stop. Read the group's scenes in SCRIPT.md and STORYBOARD.md, then look at EVERY tile of the full-size cue sheets, the 420 px sheets and the seam sheets. Beat by beat:
1. Strings: every string on screen is one the storyboard gives for that beat or for an earlier one still standing, character for character. Nothing extra: no figure, label, name or example the storyboard does not give. Judge what you see, not what the builder reports.
2. Figures: every digit equals the storyboard's; the source tag is up whenever measured figures are.
3. Picture against voice: at each cue the thing the narration names is on screen and is the most prominent thing; nothing appears before the voice reaches it; each PEAK beat is visibly the peak.
4. Composition: the layout uses the frame from about y 150 to y 900 (below 900 is kept clear on purpose, the tags sit along the top edge). Flag a stretch of 4 seconds or more (frame_group in cues.json, 30 fps) where the lower 40 percent of that area is bare, the subject is small or the frame is nearly empty; flag text or objects cut by the frame edge at rest, and objects covering text at rest.
5. Legibility: text a viewer must read is readable on the 420 px sheets; name each string that is not.
6. The course's picture rules, when given above.
7. Seams: the first and last frames meet their neighbours as the storyboard says.
A frame caught in the middle of a move is not a finding. Severity: must-fix = wrong or misleading content, a broken rule, unreadable must-read text, or a bare or top-heavy stretch of 6 seconds or more; should-fix = a real weakness a viewer would notice; note = small. Report only what you saw in a frame you can name. If the group is good, say so with an empty list: do not pad.`

const refutePrompt = (g, findings) => `${common(g, 'refute')}

An independent reviewer listed the findings below. Try to REFUTE each one: look at the frame it names (the cue-sheet tile, a still, or a still you make) and at the storyboard and script. Confirmed = you see it yourself in a named frame AND the storyboard or a rule makes it a fault. Refuted = the frame shows otherwise, the storyboard asks for exactly what was built, or the frame is mid-move. When you refute because the storyboard asks for it, say so in those words: the director may still change the storyboard. Cannot-tell = the frame you need does not exist and could not be made. One verdict per finding, by its index, with one or two sentences of evidence (file and tile or frame).

Findings:
${JSON.stringify(findings.map((f, i) => ({ index: i, ...f })), null, 1)}`

const results = await pipeline(
  args.groups,
  (g) => agent(reviewPrompt(g), { label: `review ${g.unit} ${g.group}`, phase: 'Review', schema: FINDINGS, model: MODEL }),
  async (r, g) => {
    const group = `${g.unit} ${g.group}`
    if (!r) return null
    const notes = r.findings.filter((f) => f.severity === 'note')
    const serious = r.findings.filter((f) => f.severity !== 'note')
    const out = { group, accept_as_built: r.accept_as_built, summary: r.summary, notes }
    if (!serious.length) return { ...out, findings: [] }
    let v = null
    let error
    try {
      v = await agent(refutePrompt(g, serious), { label: `refute ${group}`, phase: 'Refute', schema: VERDICTS, model: MODEL })
    } catch (e) {
      error = String((e && e.message) || e)
    }
    const by = new Map(((v && v.verdicts) || []).map((x) => [x.index, x]))
    // a finding without a verdict is unverified, never refuted
    const findings = serious.map((f, i) => ({ ...f, verdict: by.has(i) ? by.get(i).verdict : 'unverified', why: by.has(i) ? by.get(i).why : '' }))
    return { ...out, findings, ...(error ? { error } : {}) }
  },
)
return results.map((x, i) => x || { group: `${args.groups[i].unit} ${args.groups[i].group}`, error: 'the review did not return' })
