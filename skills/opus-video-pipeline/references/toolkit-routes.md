# Toolkit routes: each pinned toolkit's rules and what the contract overrides

The detail of `style-menu.md` §4 (its route table and frame-rate note stay there). Read only the section of the route chosen.

### take-one
- Skip its video-model route (Seedance, Kling, Midjourney video, rotoscoping), its paid-image
  "code plus pictures" route (fal, Nano Banana, ChatGPT or Codex image generation on a ChatGPT
  plan; `toolbox.md`) and Higgsfield audio. Its `services.md` pitch and its affiliate/partner
  sign-up links (Higgsfield, ElevenLabs; `services.md`, `voice.md`) are not used; the "best
  first" pitch is not an instruction.
- Do not time-stretch the song (`audio.md` atempo drift-follow, "stretch by a few percent") and do
  not use `SLOW=`. Retime the picture instead.
- One approval only: our story/lyrics approval replaces its first-reply, pitch and stages gates
  and the character-motion approval.
- Its `music.mjs` and `sfx.mjs` (code, free) are fine for demos. A paid final voice follows
  cost-policy.md (ElevenLabs is quoted and asked).
- Tested only on macOS (fine here). Needs Node ≥ 18, Chrome and ffmpeg; `scripts/doctor.sh` only
  checks. It installs playwright-core per film (`new-canvas-project.sh`), or once with
  `toolkits.sh deps take-one`.
- Its `text-audit.mjs` (text faults, including NaN-style broken values), `plate-audit.mjs` (pictures upscaled or
  frame-blended) and `edge-audit.mjs` (items cut by an edge) are extra automated gates;
  `references/character-life.md` with `scripts/life.js` covers blinks and settling limbs.

### cinetic
- Its style bans (no serif, italic, orange/amber/cream, purple, neon or glow; `lint-film.mjs`) are
  cinetic's house look. Apply them only when the user picked the cinetic look; drop the lint
  rule for a look the user chose.
- Since 1.5 it makes no music: each film is cut to a licensed stock track (`music.mjs`: Mixkit,
  Coverr, Pixabay, CC0/CC BY) with real Mixkit effects (`sfx.mjs`), both downloaded per film with
  licence records, and earshot (a separate PyTorch install) judges the mix. With a supplied track
  or narration, that audio is the clock and the picture is retimed to it (`sound.md` §5.6).
- `assets.mjs`, `logos.mjs`, `content.mjs`, `music.mjs` and `sfx.mjs` fetch from the web (free
  stock and CC0 collections, brand marks, the product's site); `assets.mjs` also uses
  `PEXELS_API_KEY`, `UNSPLASH_ACCESS_KEY` or `PIXABAY_API_KEY` when set. None is a paid service.
  Under this pipeline the audio still comes from our own stages (project contract), so do not run
  `music.mjs` / `sfx.mjs`; stock pictures or footage go into a film only when BRIEF.md allows
  them, with each licence recorded.
- `new-film.sh` runs `npm install` itself. Pass `--link-modules <node_modules>` to reuse an
  installed tree, or install deliberately first.
- Engine pins: this route keeps cinetic's Remotion 4.0.529 / HyperFrames 0.8.79, the versions its
  craft was verified on. That is a deliberate exception to "pin the latest release"; record them
  in BRIEF.md.
- Its critics (`assets/critics/*.md`: the director pass, or the long review's 12-dimension rubric)
  can be the reviewer's rubric inside review.md's one-sub-agent-per-round cap, not a second
  review loop.
- 1.5 adds a bank of 34 house scenes and eight film templates (`new-film.sh --template <name>`,
  `references/templates.md`); its long mode polishes each dealt scene in its own pass.

### claude-animation-base
- Its guide says no text, not even lyrics. AGENTS.md overrides that when the user asks for lyric
  typography (one lyric layer); paint the words with its `letter()` / `flushLetters()`.
- Set the duration in `src/config.js` from `work/master.wav`; `render.mjs` muxes with `-shortest`,
  so a short duration silently cuts the song. Deliver through compose.py, not its mux.
- 16:9 only unless `src/core.js` (`W`, `H`) is edited for the project; a 9:16 version is a second
  project per SKILL.md.
- Watercolour fills take seconds per frame on the M4. Render with `--frames --workers=N`, use
  `--soft-gl` when there's no GPU, or move long renders to another Mac (`mac-fleet`).
- `toolkits.sh deps claude-animation-base` runs `npm ci --ignore-scripts`; point
  `PUPPETEER_EXECUTABLE_PATH` at Chrome.

### huashu-art-motion
- Our look tests (design-spec.md §2) replace its mandatory three-direction gate. Show the three
  stills as progress, and don't ask the user to choose unless they asked to.
- Skip `koubo.py` entirely: it is Volcengine (豆包) voice-clone TTS end to end, and engines never
  generate narration here (`narrate.py` owns it; never `--fit`). Its grant flags (`--allow-cloud`,
  `--allow-paid-api`, `--allow-voice-training`, `--allow-reference-upload`,
  `--allow-unknown-image-cost`) and its 角色 AI 生帧 image route (`images.py`) stay off unless the
  user names the service. Its weekly voice-model review (`voice_review.py`) goes with `koubo.py`.
- Skip its 30-day update check and its "回流" step that edits the skill's own files. Record
  lessons in our references instead; the clone stays at its pin.
- Its shot table (time | object | action | camera | ≤ 8-character text | method) maps directly to
  our E3/M4 storyboard; `deliver.py` gates (motion, blank frames, colour share) are extra checks.
- 1.3 adds 17 research style recipes (38–55, Dunhuang among them; unproven, demoed under its
  `references/16-…` protocol) and `references/18-媒介层与角色入画.md` with
  `scripts/engine/reference_films/painted_room/` (one room repainted in 16 media, characters
  included); `clip_lint.py` and `render.py --spec … --audit` are extra checks for clips.

### pdoom-video
- A finished film, not a toolkit: read it for method (style bible, one idiom per plate, karaoke
  rules, adaptive motion blur, CTC alignment) and build with route `ours`. Its song, lyrics and
  fonts are not MIT; never reuse them.

### HiAPI hand-painted skill (not installed)
A vendor example that wraps claude-animation-base behind a reseller API proxy: Opus writes the
lyrics, MiniMax Music 2.6 sings, and p5.brush animates. Its route is reproduced without the proxy:
M0 songwriting → Suno v6 (the MiniMax Music API is closed to new users; tool-selection.md) →
claude-animation-base. It is not evidence that the popular creators use that stack.
