# M0 — Song stage (original songs)

Contents: §1 write, critique, approve · §2 Suno prompt · §3 demo audio before Suno · §4 gate
before visuals

Use when an MV needs an original song, or an explainer needs a theme song. Skip it when the user
supplies a finished song. The song is the biggest quality lever in an MV. The strongest public
code-rendered MVs iterated lyrics hard before any audio existed, then generated the song in Suno. Visuals come
after the song is final.

Methods adapted from Take One (talsiach/take-one, MIT) and public Suno v6 documentation; no
code is copied.

Files (all in `$P/song/`):

| File | What |
|---|---|
| `CONCEPT.md` | one-line idea, the hook phrase, the story arc per section, audience, mood, references |
| `lyrics.txt` | display lyrics with `[Section]` tags. This is the only text shown on screen and the input to `align_lyrics.py` |
| `sung_lyrics.txt` | what Suno is given: same lines, with pronunciation-safe substitutions (below). Line-for-line with `lyrics.txt` |
| `STYLE.md` | Suno style prompt, model, BPM, take log (take id, what changed, verdict) |

Contents: 1. Write · 2. Suno prompt · 3. Demo audio before Suno · 4. Gate before visuals.

## 1. Write (main session) → critique (fresh sub-agent) → approve (user)

1. **Concept first.** One idea a listener can repeat. The hook phrase is the title, or contains it.
2. **Structure.** `[Intro] [Verse 1] [Pre-Chorus] [Chorus] [Verse 2] [Pre-Chorus] [Chorus] [Bridge]
   [Final Chorus] [Outro]`, 2:30–3:30.
   - The hook appears in the chorus 2–4 times.
   - Chorus lines are shorter than verse lines.
   - Verses carry specific images; the chorus carries the claim.
   - The bridge changes perspective or time.
3. **Line lengths** (heuristic, not a Suno spec). Rushed lines are the most common failure: split
   them rather than cram.
   - Mandarin: 7–12 characters per line, with paired lines within ±1 character, and one rhyme sound
     (韻腳) per section.
   - English: 6–10 syllables per line.
4. **Critique pass** by a fresh sub-agent that sees only `CONCEPT.md` and `lyrics.txt`. It scores the
   lyrics 0–10 on five axes:
   - Hook memorability.
   - Singability: stress and tone against the line's natural rhythm.
   - Concrete imagery against cliché.
   - Arc across the sections.
   - Pronunciation risk.

   It returns line-numbered fixes. Revise until every axis is ≥ 8, or after 3 rounds report what is
   still weak.

   Before the first critique, run the de-AI check (`speak-human-tw` for Traditional Chinese,
   `humanizer` for English) on `lyrics.txt` as a flag list only. Act on stock AI phrasing (empty
   contrasts, slogan closers, inflated or sales words, chatbot residue). Keep what makes it a song:
   hook repetition, parallel lines, rhyme, line length and section tags.
5. **User approval of the lyrics is the MV's story approval** (AGENTS.md: approve once).

## 2. Suno prompt (v6, 2026-09)

- **Model.** v6 on a paid plan, so you have commercial rights. v4–v5.5 are retired. Record the
  model and plan in `STYLE.md` and BRIEF.md.
- **Style field.** 4–8 ranked, non-conflicting descriptors in this order: genre/era → vocal (e.g.
  `female Mandarin vocal, Taiwanese Mandopop`) → 2–3 instruments → mood → BPM. For Chinese, write
  "Mandarin" explicitly.
- **Metatags.**
  - Use section labels, plus at most one bounded cue per section (`[Chorus: fuller drums, wider
    harmony]`). In v6 tags are hints, not commands.
  - Put backing vocals in `( )`.
  - Put `[Instrumental]` or `[Break]` where the video needs breathing room.
  - `[Break] [one beat of total silence]` before a chorus gives the visuals a slam point.
- **Mandarin pronunciation.** Suno takes no pinyin or bopomofo, so all fixes go into
  `sung_lyrics.txt`; never touch `lyrics.txt`.
  - For a polyphonic character (行, 長, 重, 還, 樂 …), embed it in an unambiguous word or swap in a
    homophone that has only the reading you want.
  - Write numbers and Latin acronyms out the way they are sung.
- **Takes.**
  - Plan 6–10 generations. Change one variable at a time on a fixed model.
  - Rank the takes by `align_lyrics.py` `mean_confidence` against `lyrics.txt`. Low-confidence
    `<-- check` lines are a pronunciation signal: swallowed or misread words.
  - **Song gate:** the user listens to the best ≥ 3 and picks one, with a note on hook, Mandarin
    pronunciation and mix. Record the take id and note in `STYLE.md` and BRIEF.md.
- **Fix order.** Lyric text → Remaster → section edit / Replace Section on the smallest region →
  full regenerate. After 3 failed repairs of the same spot, change strategy.
- **Export once, at the end.** WAV + stems from the chosen take: that counts as one of the plan's
  monthly downloads (Pro: 20, Premier: 60, Platinum: 120). Then hand off per [suno-handoff.md](suno-handoff.md).

Generating and exporting: the `suno` skill (Suno's official MCP server) when the user asked for the
song to be generated; otherwise they generate on suno.com and name the take. Tempo in the style
prompt is a request (124 BPM asked came back near 90): measure each take.

## 3. Demo audio before Suno (optional, local)

When the user wants to hear a direction before spending Suno downloads:

- **Vocal demo.** ACE-Step 1.5 (MIT), installed at `~/.local/share/ACE-Step-1.5` with its own uv env,
  2B turbo DiT and the 0.6B LM on MLX (`install-extras.sh` sets it up).
  - Start: `cd ~/.local/share/ACE-Step-1.5 && ACESTEP_LM_BACKEND=mlx uv run acestep-api --host 127.0.0.1 --port 8001 --lm-model-path acestep-5Hz-lm-0.6B`.
  - Submit: `POST /release_task` with `{"prompt": "<style>", "lyrics": "[Verse]\n…", "audio_duration": 90,
    "vocal_language": "zh", "audio_format": "wav", "thinking": true}`.
  - Poll: `POST /query_result {"task_id_list": [id]}` until `status` is 1. The WAVs land in `.cache/acestep/tmp/api_audio/`.
  - Stop the server afterwards to free memory.
  - Measured 2026-10-15 on the M4 (16 GB): two 20 s takes per request in 74 s, i.e. ~37 s per take.
  - Mandarin lyric match was 0.59 / 0.42 mean confidence. Line 1 was clear on one take and missed on
    the other. A 20 s duration cut off the chorus.
  - Set `audio_duration` to cover the lyrics plus the intro (≥ 60–90 s). Treat the output as a sketch of
    melody, pacing and mood; the final is Suno.
- **Instrumental demo or bed.** Tone.js rendered offline in headless Chrome. It is code, deterministic
  and free.
- MusicGen output (HyperFrames BGM) is CC-BY-NC: demo only, never in a delivered video.

## 4. Gate before visuals

The song is final when all of these hold:

- The user picked the take (song gate above).
- Its tempo has been measured: `analyze_music.py` prints `steady` or `drifting` with the grid
  residual. If it is drifting, note that in BRIEF.md, because cuts will be placed on measured
  `beats_sec`, not on a computed period.
- The lyrics align (no `<-- check` lines left unexplained).
