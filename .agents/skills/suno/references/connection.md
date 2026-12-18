# Connect Suno in Codex

Discover Suno tools in the active session first and use the tool schemas actually returned.
A registration in Claude Code does not connect Codex. If the user requests connection,
inspect `codex mcp list` and add the official streamable HTTP endpoint when missing:

```sh
codex mcp add suno --url https://api.suno.com/mcp
codex mcp login suno
```

If registration already started OAuth, finish that sign-in first. The user approves OAuth
in their browser. Reopen the Codex session if needed, then verify the connection with the
account/usage tool. CLI arguments come from the installed Codex help. If the host cannot
load or authenticate this server, use an existing authorized browser session or work
from the user's exported WAV/MP3, same-take stems and lyrics. Use the browser for manual
exports when available. Keep provider access and export status explicit. Avoid unofficial
API wrappers and browser-cookie extraction.

[Official Suno setup](https://help.suno.com/en/articles/14551425)
