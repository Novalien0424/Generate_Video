---
name: suno
description: Use when working with the user's Suno account from Claude Code through the official Suno MCP server - finding a song or take in their library, fetching its audio, stems, lyrics, word timings and beat map for a music video, checking credits, asking Suno to describe a take, or generating, extending, covering or editing a song from a brief. Also when the Suno tools are missing or ask for sign-in.
---

# Suno (official MCP server)

If `LOCAL.md` exists beside this file, or in `~/.claude/skills/suno/`, read it: it holds this
machine's hosts, accounts and standing decisions (here: where an earlier music-video project's files are).

Suno's MCP server is registered in Claude Code as `suno`
(`https://api.suno.com/mcp`, browser sign-in, no API key). Tool names below were read from the
connected server on 2026-11-30 (Pro plan). The tools are deferred: load a tool's schema with
ToolSearch (`select:mcp__suno__<name>`) before the first call and trust the schema over this page;
each description states its own cost and limits.

| Job | Tools (`mcp__suno__…`) | Cost |
|---|---|---|
| Plan, credits, allowed models | `account-usage`, `account-me` | free |
| Current credit cost of stems, MIDI and sounds | `audio-costs` | free |
| Find a song | `library-search` (title or style), `library-list`, `library-liked`, `workspaces-list`, `playlists-list` | free |
| One song's state, lyrics and settings | `audio-retrieve` (library lists leave the lyrics out) | free |
| Word timings | `audio-lyrics-alignment` | free |
| Beats, bar positions, tempo, key, sections | `audio-analysis` | free |
| A description of what a take sounds like | `audio-listen` then `audio-listen-wait` (200 questions a day, 5 open at once) | free |
| Audio file | `audio-download` (`mp3` or `wav`) | a download credit when it answers `requires_credit` |
| Stems | `audio-stems-create` (`two` or `twelve`), `audio-stems-retrieve` | 10 credits (`two`), 50 (`twelve`) when read 2026-11-30: two takes each |
| MIDI | `audio-midi` | 10 credits when read 2026-11-30; Premier only |
| New song | `audio-create`, then `audio-wait` | credits; two songs per call |
| From an existing song | `audio-covers-create`, `audio-extensions-create`, `audio-mashups-create`, `audio-full-song`, `audio-edit` | credits |
| Short sounds, speech, voices | `sounds-create`, `speech-create`, `voices-list`, `characters-list` | credits to create |
| Publish, organise | `audio-settings` (visibility, remixing), `playlists-*`, `workspaces-*`, `audio-like` | free; publish only when asked |
| Pictures and video | `image-create`, `video-create`, `video-assemble`, `visuals-*`, `sequence-*` | visuals credits (a separate balance) |

Without a Suno account the film goes on with free music: the pipeline's synthesized bed
(`opus-video-pipeline/references/audio.md`), course-kit's `sound.py`, or a song file from the user. Only a new song
with vocals of this quality has no free equivalent here.

## Spending

Reading is always fine. Before a call that spends credits or a download, say what it will use. Go
ahead when the user asked for that work in this job (a song to be fetched, a brief to be generated);
ask first when they did not. Sign-in alone is not a request to spend. Read `account-usage` before and
after and record both balances with the take ids in the project's log. Max Mode and making a song
public happen only when the user names them. `video-create`, `video-assemble` and `image-create` are
picture and video generation: AGENTS.md's rule for video-generation services applies (the user names
Suno video for this job, with a quoted batch and a cap), not the audio rule above.

## Fetch a finished song for a video

1. Find it by link, id or title. A generation makes two takes with the same title and different
   ids; when the user has not named one, list the candidates (title, id, duration, date) and let
   them choose.
2. `audio-download` with `format: wav` and no `confirm`. On `requires_credit`, tell the user it takes
   one of their monthly downloads (the answer gives the number left) and send `confirm: true` once
   they agree or have already asked for the file. Save the returned `url` with `curl`, then check
   that it decodes and that its duration matches the take's (`ffprobe`).
3. Lyrics from `audio-retrieve`, exactly as stored, section tags and `(backing)` lines included.
   They are what was prompted, which can differ from what was sung: the analysis flags the
   differences and the text is corrected only where the user says so.
4. `audio-lyrics-alignment` and `audio-analysis`, saved as JSON beside the audio. Both are free, never
   change the song, and may answer `processing` for a minute (alignment up to ten on an old song).
5. Stems when the user wants them split: `two` gives vocals and instrumental, `twelve` the twelve
   parts; each comes as two takes, and every stem is a clip that downloads like a song. The vocal
   stem makes lyric timing more accurate, a drum stem helps beat tracking.
6. Record id, link, model, style prompt, plan and download date in the project's brief or log.

In this repository the files go to `$P/input/` as in the `opus-video-pipeline` skill's
`references/suno-handoff.md` (an earlier music-video project had its own import command: `LOCAL.md`).

**How far to trust Suno's timing** (one 15 s take read on 2026-11-30, so treat as a first look):
alignment tokens are pieces of words with the preceding punctuation and line break attached
(`".\nSee"`, `"VIVO"`, `"TEK"`), so join them back to the lyric lines before use; a held last word's
end runs on into the tail; `success: false` marks a span inferred from its neighbour. Word starts
looked right. Beats carry `bar_position` (1 is the downbeat), with one bar miscounted in that take.
Use both as a second opinion beside the local analysis, and resolve disagreements by the local
vocal-stem alignment and the user's ear; lyric highlighting still must not run ahead of the voice.

## More

| File | Read when |
|---|---|
| `references/generate.md` | the user asks for a new song, a cover, an extension or an edit: parameters, models, what was measured on this account, ranking takes |
| `references/sign-in.md` | the `mcp__suno__*` tools are missing or ask for sign-in |

## Rights

Songs made on a paid plan and downloaded through Suno's own channels (this server is one) can be
used commercially, including in video; Free-plan songs are personal and non-commercial. Record the
plan with the take. Re-read Suno's terms before a commercial release.
