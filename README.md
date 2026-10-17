# Generate_Video

Workspace for videos made with Claude Code or Codex and shared local pipeline scripts:
narrated explainers and Suno music/lyric videos, with visuals rendered locally from code (local
audio for demos; paid voices/music only for approved finals).

- **[Skill README](skills/opus-video-pipeline/README.md)** — how the pipeline works, the video types and styles, with an example film for each.
- **[CHEATSHEET.md](CHEATSHEET.md)** — what you can ask for, example requests, how audio is handled.
- Each video lives in `videos/<slug>/` (`input/`, `work/`, `renders/`); media and renders are git-ignored.
- **Codex:** [AGENTS.md](AGENTS.md) + four repo-local skills in [.agents/skills](.agents/skills/).
  Use `$video-pipeline` for production; model selection stays in Codex (these instructions are tuned for GPT-6 Astra).
- **[Harness audit](docs/codex-harness-audit.md)** — migration decisions, current official guidance and checks.
