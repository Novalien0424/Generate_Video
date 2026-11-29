# Suno → pipeline handoff

Suno's official MCP server (2026-10-28) reaches the user's library from Claude Code: the `suno` skill
finds the take and downloads its audio, stems and lyrics. Without it (not signed in), the user
exports the same files by hand on suno.com. Writing the song first: songwriting.md (M0).
These go in `<project>/input/`:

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
- Commercial use: songs made on a paid plan while subscribed carry commercial rights; free-tier songs do not. Downloads are capped per month (Pro 20, Premier 60, Platinum 120; since 2026-09-03; one per song whatever the format, stems included), so export from the chosen take only. Record the plan in `BRIEF.md`.

Naming that prep_audio.py recognises in `stems/`: any file whose name contains `vocal`
(lead preferred over `backing`/`harmony`), and `drum`/`percussion`/`beat`. Other stems are ignored.
