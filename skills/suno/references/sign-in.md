# Suno: connecting and signing in

`claude mcp get suno` shows the state.

- **Needs authentication:** `mcp__suno__authenticate` returns a sign-in link. The approval is the
  user's. On the Mac that runs the session, `open '<link>'` puts the page in its browser and the
  redirect to `localhost` lands by itself once they approve (worked 2026-11-30). From another device
  the redirect page fails to load: they paste its address back for
  `mcp__suno__complete_authentication`. `/mcp` → `suno` does the same from the terminal.
- **Not listed:** `claude mcp add --transport http --scope user suno https://api.suno.com/mcp`.
- **Until it works:** the user exports by hand on suno.com (Download → WAV, the stems, the lyrics
  box copied as is). Say that this is the fallback; do not invent a result.
