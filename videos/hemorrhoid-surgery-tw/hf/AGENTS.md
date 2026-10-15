# HyperFrames composition

Start composition work with the installed `hyperframes` skill; use `hyperframes-core`
for the timing contract and the relevant animation/media skill for the requested change.
The parent clinic instructions identify the builders; edit those sources and regenerate.

- Use the pinned `package.json` CLI: `npm run check` after composition changes, then
  `npm run render -- <render flags>` for local output. Inspect snapshots and actual frames;
  resolve errors and assess warnings. Documentation-only edits do not require rendering.
- For Studio handoff, invoke the pinned CLI with `preview --background`, confirm with
  `preview --status`, and stop with `preview --stop` after review. Foreground `npm run dev`
  does not create a persistent agent-managed preview. Publishing requires a user request.
- Every timed element needs `data-start` and duration; timed visuals use `class="clip"`.
  Sub-compositions use `data-composition-src`.
- Register a paused root GSAP timeline in `window.__timelines[compositionId]`.
  Children added to that root must not be paused. Keep animation deterministic and seekable;
  no wall-clock time, unseeded randomness or render-time network fetches.
- Keep source sound on `<video data-has-audio="true">` when intended; mute silent B-roll.
  Separate audio elements carry music/voice/replacement sound. Final delivery uses the
  project's `compose.py` audio of record.

Use the pinned CLI's `docs <topic>` for API details. Upgrade pins only as part of an
intentional toolchain change; do not replace them just to match a global CLI.
