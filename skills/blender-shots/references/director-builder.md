# Director and builders

One model directs and reviews; other agents write the Blender code and render. Tags: **D** documented
by Anthropic or a tool's own repo; **R** a named user's report; **M** measured on this Mac
(2026-12-03, film `~/Projects/pdoom-video/films/vortex-heroes`). Full survey with URLs:
`~/Projects/pdoom-video/films/vortex-heroes/sources/research-claude-blender-video.md`.

## Who does what

| Role | Model | Does | Leaves alone |
|---|---|---|---|
| Director | the main session (Fable) | story, shot list with seconds, the look as rules, the kit's contract, review of frames, the cut | a shot file while a builder owns it (send numbered notes; two writers on one file collide) |
| Builder | sub-agent with `model: "opus"`, type `implementer` | one script that it owns, stills, sheets, an honest report; the full render too, except in Generate_Video (below) | another builder's file; the verdict that its own shot is final |

- With Fable as the main session the split is made with sub-agents whose model is `opus`; the
  advisor tool only works the other way round (Opus main, `/advisor fable`) (D, 2026-12-03).
- A sub-agent starts from its brief alone: restate every rule it must follow (D).
- **Two builders at most, one render at a time each.** Seven builders rendering froze a Mac (R); two
  Opus builders plus the director's own render ran here, slowly (M).
- **In Generate_Video** a builder stops at stills and sheets and hands back: the full render is the
  main session's one background shell job, one behind another (AGENTS.md). In the MV studio repo the
  builder renders, as above.

## The brief (a contract, not a wish)

1. One paragraph of story: what the shot must tell, how long it is on screen, what comes before and after.
2. The kit: the file to import, the functions to use, the file the builder owns, files it must not touch.
3. Each shot: name, length, what happens at which tenth of a second, the frame where it must read best.
4. The look as rules plus a banned list (no PBR, no depth of field, no motion blur, no compositor, no text).
5. Hard limits: the visible crop, real units, pure functions of time, seeds, local tools only.
6. The loop it must run: stills at 5–6 times → contact sheet → Read it → write what is wrong → fix;
   at least two rounds; then the full render, the encode and a frame count (in Generate_Video: then
   hand back, and the main session renders).
7. What to report: files, the best in-point of each shot, one sheet per shot at a fixed path, every
   weakness it still sees. "Do not call a shot good unless you have looked at its frames."

A finish line the builder can check itself stops endless polishing (R).

## Review

- The director reads **frames, not code**: the builder's sheet first, then its own sheet of the middle
  frames the cut will use.
- Notes are numbered, short, and say why ("2. the lens leaves the crop after 0.8 s: the head tilts
  16° while the camera does not follow"). Reasons let the builder find causes (R).
- Order of fixes: framing and light, then shapes, then motion, then detail (R).
- One fix pass per round; stop when the shot reads in the time it has and no numbered note is open.
  Films made this way report one critique and one fix pass per shot, three or four at most (R).
- A builder's "looks fine" is not evidence (R). Run the checks in `blender-5x.md` as well.
- After the shots are cut in, a fresh sub-agent that has read nothing **tells the story back** from the
  rendered film and says, shot by shot, whether the 3D shots fit the footage around them (M: it found
  two that did not, and one with no stated meaning).
- The user approves the story and sees the sheets or the cut: every strong public result had a person
  doing this (R).
