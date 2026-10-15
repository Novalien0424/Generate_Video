# Suno → pipeline handoff

Suno has no public self-serve API, so the song enters the pipeline as files the user exports.
Ask for these and put them in `<project>/input/`:

| File | Required | How to get it in Suno | Why |
|---|---|---|---|
| `song.wav` | yes (mp3 accepted) | Download → WAV (paid plans). MP3 works but is lossy. | Audio of record; the delivered audio is this file, loudness-normalised. |
| `stems/` | strongly recommended | "Get Stems" / Suno Studio stem export. At minimum the vocal stem; a drum stem helps beat tracking. | Clean vocal = accurate lyric timing; drums = cleaner beats. |
| `lyrics.txt` | for lyric videos | Copy the lyrics box verbatim, including `[Verse]`, `[Chorus]` tags and `(backing)` lines. | The only text ever shown on screen. |
| `brief.md` | yes | Write by hand / from the intake questions. | Style prompt (incl. BPM if stated), mood, aspect ratio(s), on-screen lyrics yes/no, references, personal vs company use. |

Rules
- Stems must come from the **same take** as `song.wav` (prep_audio.py warns on length mismatch).
- If the Suno style prompt states a BPM, pass it as `--bpm-hint` to analyze_music.py.
- Never edit `lyrics.txt` to match what the ASR heard; fix timing, not words.
- Commercial use: check the current Suno plan terms (free-tier songs are generally non-commercial). For company deliverables, record the Suno plan in `brief.md`.

Naming that prep_audio.py recognises in `stems/`: any file whose name contains `vocal`
(lead preferred over `backing`/`harmony`), and `drum`/`percussion`/`beat`. Other stems are ignored.
