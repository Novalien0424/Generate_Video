# Higgsfield sign-in

- Registered per user: `claude mcp add --transport http --scope user higgsfield https://mcp.higgsfield.ai/mcp`
  (in the MV studio repo, `./studio services --install` does this).
- Sign in: the user runs `/mcp` in Claude Code, picks `higgsfield` and approves in the browser.
  Claude cannot do this step.
- Check: `mcp__higgsfield__balance` answers with credits and the plan.
- The MCP spends the website plan's credits. The API key id and secret in
  `~/Projects/Generate_Video/.env` (`HF_API_KEY`, `HF_API_SECRET`) are a separate prepaid balance
  for scripts and are not used by these tools.
- Tools listed but every call asking for authorisation: the token expired; `/mcp` again.
