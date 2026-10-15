# Generate_Video

Workspace for videos made with Claude Code or Codex and shared local pipeline scripts:
narrated explainers and Suno music/lyric videos, rendered locally at zero extra cost.

- **[CHEATSHEET.md](CHEATSHEET.md)** — what you can ask for, example requests, how audio is handled.
- Each video lives in `videos/<slug>/` (`input/`, `work/`, `renders/`); media and renders are git-ignored.
- **New Mac (Claude Code):** after cloning, run `zsh skills/sync.sh install`, restart `claude`, then
  `/video-doctor` (builds `.venv-mv`; HyperFrames/Remotion skills come from their own installers).
  Claude Code does not read `skills/` directly, so the commands are missing until this is done.
- **Codex:** [AGENTS.md](AGENTS.md) + five repo-local skills in [.agents/skills](.agents/skills/).
  Use `$video-pipeline` for production; model selection stays in Codex (these instructions are tuned for GPT-6 Astra).
- **[Harness audit](docs/codex-harness-audit.md)** — migration decisions, current official guidance and checks.
