# Connect Higgsfield in Codex

Discover Higgsfield tools in the active session first. Use their live schemas to check
model IDs, reference roles, limits and cost. If the user requests connection, inspect
`codex mcp list` and add the official streamable HTTP endpoint when missing:

```sh
codex mcp add higgsfield --url https://mcp.higgsfield.ai/mcp --oauth-client-registration cimd
codex mcp login higgsfield --oauth-client-registration cimd
```

Use the second command if registration did not complete OAuth. The user approves OAuth
in their browser. Reopen the Codex session if needed, then verify via the balance tool.
CLI arguments come from the installed Codex help. If the host cannot load or authenticate
the server, continue local shot planning, prompts, previs and inspection of supplied takes.
The website MCP draws on the website plan. A separate prepaid developer API and the
fal-only harness do not share that balance or authorization.

[Official Higgsfield connection guide](https://higgsfield.ai/mcp) ·
[OAuth migration](https://higgsfield.ai/blog/higgsfield-mcp-moves-to-cimd)
