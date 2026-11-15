# Opus 5.5 video playbook — what the community converged on (checked 2026-10-02, updated 2026-10-15, 2026-10-23 and 2026-11-13)

Background, not a per-session read: SKILL.md and the other references already carry the rules
that came out of this. Read it when starting a new kind of film or auditing the toolchain.

Opus 5.5 does not emit pixels or audio. It writes programs that draw frames, scripts and
storyboards, and it directs tools. Every rule below comes from public write-ups of the first three
weeks after launch; sources at the end.

1. **Work in Claude Code, not the chat app.** Long agentic runs, files on disk, sub-agents, skills.
2. **Words before pixels.** Script → fact check → user approval (once) → design treatment →
   timestamped storyboard (narration, on-screen text, visual, motion, transition per scene) → build.
   Give the approved narration to the build step; never let the build invent narration.
3. **Narration is the clock in explainers.** Generate and measure the voice first; build each scene
   to the duration the voice actually took (`narrate.py` → `scenes.json`). Music videos invert this:
   the song is the clock.
4. **A frame is a pure function of time.** Seekable `seek(t)` / `useCurrentFrame()`; no wall clock,
   no animation-frame loops, no unseeded randomness. Headless browser screenshots each frame, FFmpeg
   encodes. This is what makes re-renders identical and fixes surgical.
5. **Preview cheaply, then render.** Stills / snapshot sheets / draft-quality renders first; full
   delivery render once. Each full render of a long video spends real subscription usage.
   On HyperFrames ≥0.8.185, `snapshot --review` writes the scene, cut-strip and phone-width
   sheets in one run. After every edit, snapshot what changed before replying: HyperFrames'
   maintainers measured Opus 5.5 skipping this in 22 of 38 eval runs (#5651, 2026-10-21).
   On ≥0.8.222, `render --start/--end` renders just the changed span.
6. **Independent critic.** Self-review misses what fresh eyes see. A new reviewer sub-agent per
   round scores a stills-only pack against a rubric; cap the rounds (review.md). Fix the scene, not
   the whole video.
7. **Narration style.** Ask for flowing, explanatory sentences — "narrate like a university
   professor" — and ban "Claude-isms": strings of short punchy sentences, number stacking, hype. For
   Traditional Chinese, run the script through the user's `speak-human-tw` skill if installed.
8. **Accuracy is a gate, not a hope.** Educational videos need separate review of facts, formulas
   and pronunciation (names, terms, numbers). Keep `FACTS.md`: each claim with its source or
   derivation; the user signs off before narration is generated.
9. **One concept per video, spoken to "you".** Short explainers that teach one idea well beat
   surveys; second-person narration holds attention.
10. **Effort is a budget, and it is set per role.** The main session directs at high effort; the
    build runs in `video-implementer` sub-agents on Opus at high (user rule 2026-11-13, effort
    lowered from xhigh on 2026-11-15,
    delegation.md); `tester` runs on Sonnet. A sub-agent on a different model takes its effort from
    its agent file, else from that model's saved level, not from the session (Claude Code 2.1.317).
    On a subscription this is usage, not money — but limits are real.
11. **Separate what Opus made from what other tools made.** Viral demos often hide a TTS voice or a
    video model (e.g. one viral MV used fal/Seedance base clips). Here the visuals are code. Audio is
    local for demos and paid only for approved finals (cost-policy.md).
12. **The song is the lever (MVs).** No shared "secret songwriting skill" exists: creators rework
    lyrics with LLMs and by hand, then generate in Suno, and only then animate (songwriting.md).
13. **Decide the look once.** A per-film style bible: palette tokens, one signal colour, one rare
    accent, type roles, one motif, and per-section idioms within a shared language. Pick it with
    ~20 s look tests of the hook (design-spec.md). Per-scene improvisation is what looks
    AI-generated.
    Ban the generated-film defaults by name in TREATMENT.md (HyperFrames spec.md): dark void
    with floating elements; glow/particles; purple-blue or mesh gradients, glass cards; the
    cream-paper serif-and-mono look; everything centred or fading-and-sliding up; text that
    moves while read; three cards in a row; a title over a dimmed screenshot. Ease by role
    (arrive `expo.out`, camera `power2.inOut`, exit `power3.in`), exits 40–50% shorter than
    entrances, 3–5 transition kinds per film, each caused by something on screen.
    "Avoid a generic AI look" only swaps one default for another (Opus 5.5 prompting guide): name
    the patterns, and add to the Don't list whatever each review round catches.
14. **Lyrics follow the voice.** Highlighting never runs ahead of the singer. Hooks slam, verses run
    as karaoke, and the chorus escalates on each repeat; mexicat's P(doom) used CTC forced alignment
    plus hand anchors for this.
15. **Long films are several films.** Past ~6 scenes, build in chapters: each chapter is its own
    HyperFrames project with a beat sheet, `check` and review, rendered separately and joined
    frame-exactly. Upstream measured ~9 min for five scenes in one context vs ~21 min split
    across sub-agents, and a second wave nearly doubles the time (film.md).
16. **Timestamps, not estimates.** Narrated text lands on the word that says it. ElevenLabs
    `/with-timestamps` returns per-character `alignment`; audio tags appear inside it, so map
    captions and cues from the clean script and snap every time to a frame. The `elevenlabs-v4`
    skill does the mapping (`clean_timing`) and stitches segments with request ids.

Typical educational stacks seen in reviewed cases: Manim + edge-tts (calculus lesson); Remotion +
React/SVG + local CosyVoice (six-minute language lesson); diagrams + Qwen3-TTS (VAE explainer).

2026-11-13 additions: Fable 5.2 and Opus 5.5 prompting guides (platform.claude.com), Claude Code
2.1.317 sub-agent effort change, HyperFrames 0.8.187–0.9.41 release notes; see the delta table in
tool-selection.md. No public Fable-directs / Opus-builds video write-up was found; delegation.md is
this repo's own method.

2026-10-23 additions: HyperFrames skill references at main d1aeb31 (motion.md, review.md,
spec.md, story.md, captions.md, sound.md, film.md) and commit 688229314 (#5651, Opus 5.5 eval
notes, 2026-10-21); ElevenLabs convert-with-timestamps and v4 prompting docs; dsebastien.net
(2026-10-14). Code2Video Bench claims are second-hand only (unverified).

Sources: @deedydas workflow thread (2026-09-29); magiccreator.ai "How to use Claude Opus 5.5 to make
videos with code" (2026-09-28); @stretchcloud on seek(t) determinism (2026-09-28); @KevinK1v2 on
explainer pipelines (2026-09-28); @aj_dev_smith (/effort max, ~700k tokens per MV); athemeroy/
awesome-opus-5-5-videos (1,242 posts, 160 reviewed cases, snapshot 2026-09-25);
zhuyansen/awesome-claude-video-skills (180 repos, security-graded, updated 2026-09-30);
notpritam/forge ("one concept, second-person narration").
2026-10-15 additions (all MIT unless noted; methods ported, no code copied): talsiach/take-one
(director → independent critic → animators, gates; "Just Circling Back"); Leonxlnx/cinetic (P0–P2
critics, rubric thresholds); mexicat/pdoom-video (TREATMENT.md, karaoke rules, adaptive blur);
JohnHeibel/ClaudeAnimationBase (p5.brush, storyboard by reads); alchaincyf/huashu-art-motion (shot
table, camera as punctuation, delivery gates); Tejashmakwana/motionmaxxing (Apache-2.0, measured
motion rules); yihui-dev/awesome-opus5-5-videos (703 entries, 2026-10-13).
