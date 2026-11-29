---
name: suno
description: Use when working with the user's Suno account from Claude Code through the official Suno MCP server - finding a song or take in their library, fetching its audio, stems and lyrics for a music video, checking credits, or generating, extending or covering a song from a brief. Also when the Suno tools are missing or ask for sign-in.
---

# Suno (official MCP server)

Suno's MCP server (beta since 2026-10-28, all plans) is registered in Claude Code as `suno`
(`https://api.suno.com/mcp`, browser sign-in, no API key). Its tools appear as `mcp__suno__*`.
Suno publishes what the server can do (create from a description, upload audio, cover, extend, mash
up, apply a saved Voice, playlists, credit balance, library search, downloads) but not the tool
names or parameters, so read both from the connected server (ToolSearch `suno`) before the first
call instead of recalling them. Nothing published offers word or line timestamps for lyrics: timing
comes from the local analysis of the downloaded audio.

## When the tools are not there

`claude mcp get suno` shows the state.

- **Needs authentication:** ask the user to run `/mcp`, choose `suno` and sign in (or
  `claude mcp login suno` in a terminal). The sign-in is theirs; a session cannot complete it.
- **Not listed:** `claude mcp add --transport http --scope user suno https://api.suno.com/mcp`.
- **Until it works:** the user exports by hand on suno.com (Download → WAV, the stems, the lyrics
  box copied as is). Say that this is the fallback; do not invent a result.

## What costs what (checked 2026-11-29)

| Action | Cost |
|---|---|
| Library search, song details, credit balance | free |
| One generation (two takes) | 10 credits; Max Mode costs more |
| Stems | Auto Split 50 credits (up to 12 stems), Split from Mix or Advanced Split 10 per stem |
| Download | one of the plan's monthly downloads per song, whatever the format; the same song again and its stems do not count again. Pro 20, Premier 60, Platinum 120 a month; Free has none |
| WAV | Pro and above |

Reading is always fine. Before a call that spends credits or a download, say what it will use. Go
ahead when the user asked for that work in this job (a song to be fetched, a brief to be generated);
ask first when they did not. Sign-in alone is not a request to spend. Read the balance before and
after, and record both with the take ids in the project's log.

## Fetch a finished song for a video

1. Find it by link, id or title. Generations come as two takes with different ids; when the user
   has not named one, list the candidates (title, id, duration, date) and let them choose.
2. Download the WAV once. Check that it decodes and that its duration matches the take's
   (`ffprobe`).
3. Stems from the same take when they exist or the user wants them split: the vocal stem makes
   lyric timing more accurate, a drum stem helps beat tracking.
4. Lyrics exactly as stored, section tags and `(backing)` lines included. They are what was
   prompted, which can differ from what was sung: the analysis flags the differences and the text is
   corrected only where the user says so.
5. Record id, link, model, style prompt, plan and download date in the project's brief or log.

In the MV studio (`pdoom-video`) the files go to `./studio new <slug> --audio … --lyrics … --stems …`;
in Generate_Video to `$P/input/` as in the `opus-video-pipeline` skill's `references/suno-handoff.md`.

## Generate a song (only when the user asks for one)

Writing the lyrics and the style prompt: the `opus-video-pipeline` skill's
`references/songwriting.md`. Models: `v6` (reliable, the default), `v6-wild` (exploration), `v6-mini`
(fast, the only model on Free). Earlier productions on this account sent title, model, lyrics, style,
negative style, and a duration with a strict flag; confirm the names against the tool's schema.

Measured on this account (five generations, 2026-11-28/29):

- **Tempo is a request, not a setting.** A style prompt asking for 124 BPM came back at 88–90 BPM
  four times. Measure every take's tempo and plan cuts on the measured beats.
- **Strict duration holds:** 60 s asked gave 60.0 and 60.8 s; 15 s gave 14.8 s.
- **Endings:** name the ending in the lyrics (`[Complete final chord and short decay]`) and put
  `fadeout, long outro, incomplete ending` in the negative style; still check the tail of each take.
- **A song in several parts:** repeat the key, tempo and signature sounds in every part's style
  prompt, then match tempo locally with pitch preserved (Rubber Band) and crossfade ~160 ms on a
  phrase boundary.
- Each generation spends credits whether or not a take is usable, so change one thing at a time.

Claude cannot hear. Rank takes by measurement (local ASR against the lyrics, tempo, duration, the
tail) and say that they were measured, not heard; the user picks by ear.

## Rights

Songs made on a paid plan and downloaded through Suno's own channels (this server is one) can be
used commercially, including in video; Free-plan songs are personal and non-commercial. Record the
plan with the take.
