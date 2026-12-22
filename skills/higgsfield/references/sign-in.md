# Higgsfield sign-in

- Registered per user: `claude mcp add --transport http --scope user higgsfield https://mcp.higgsfield.ai/mcp`
  (an earlier music-video project's installer did this; `LOCAL.md`).
- Sign in: the user runs `/mcp` in Claude Code, picks `higgsfield` and approves in the browser.
  Claude cannot do this step.
- Check: `mcp__higgsfield__balance` answers with credits and the plan.
- The MCP spends the website plan's credits. Higgsfield's REST API (a key id and secret from its
  API console) is a separate prepaid balance for scripts; no script here uses it, so `.env.example`
  does not list it.
- Tools listed but every call asking for authorisation: the token expired; `/mcp` again.
- Tools absent in Generate_Video: the server is switched off for this project so its roughly 190
  tool names stay out of context. The user turns it on with `/mcp` for a Higgsfield job and off
  again afterwards.
