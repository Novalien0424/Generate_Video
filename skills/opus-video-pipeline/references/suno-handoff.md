# Suno → pipeline handoff

Suno has no public self-serve API (2026-10: partner programme invite-only), so the song enters the
pipeline as files the user exports. Writing the song first: songwriting.md (M0).
Ask for these and put them in `<project>/input/`:

| File | Required | How to get it in Suno | Why |
|---|---|---|---|
| `song.wav` | yes (mp3 accepted) | Download → WAV (paid plans). MP3 works but is lossy. | Audio of record; the delivered audio is this file, loudness-normalised. |
| `stems/` | strongly recommended | Auto Split / Split from mix (Pro) or Advanced split (Premier). At minimum the vocal stem; a drum stem helps beat tracking. Stems count inside the song's single download. | Clean vocal = accurate lyric timing; drums = cleaner beats. |
| `lyrics.txt` | for lyric videos | Copy the lyrics box verbatim, including `[Verse]`, `[Chorus]` tags and `(backing)` lines. | The only text ever shown on screen. |
| `$P/BRIEF.md` | yes | The canonical brief (not in input/). | Suno model (v6), style prompt (incl. BPM), take id, plan, mood, aspect ratio(s), on-screen lyrics yes/no, references, personal vs company use. |

Rules
- Stems must come from the **same take** as `song.wav` (prep_audio.py warns on length mismatch).
- If the Suno style prompt states a BPM, pass it as `--bpm-hint` to analyze_music.py.
- Never edit `lyrics.txt` to match what the ASR heard; fix timing, not words.
- Commercial use: songs made on a paid plan while subscribed carry commercial rights; free-tier songs do not. Downloads are capped per month (Pro 20, Premier 60; since 2026-09-03), so export once from the chosen take. Record the plan in `BRIEF.md`.

Naming that prep_audio.py recognises in `stems/`: any file whose name contains `vocal`
(lead preferred over `backing`/`harmony`), and `drum`/`percussion`/`beat`. Other stems are ignored.
