# Generate_Video

Read [AGENTS.md](AGENTS.md) for this repository's shared working agreements and workflow
contract. Apply the relevant nested `AGENTS.md` as well as project-specific Claude context;
the current approved brief and later user decisions take precedence over historical notes.
For skills maintained under `skills/`, read that repo's `SKILL.md` and execute its scripts
instead of older installed copies. Global skills remain available for engine/domain guidance.

Claude Code does not discover `skills/` itself; slash commands such as `/video-doctor` exist only
after installation. On a fresh clone or new Mac, if `~/.claude/skills/opus-video-pipeline` is
missing, run `zsh skills/sync.sh install` from the repo root, ask the user to restart Claude
Code, then run `/video-doctor` to build `.venv-mv` and check the engine skills.
