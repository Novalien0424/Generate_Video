# Project skills (Claude Code)

The skills built for this workspace, backed up from `~/.claude/skills/`. Run `skills/sync.sh pull` before a
commit to refresh them, or `skills/sync.sh install` to put them on a new Mac.

| skill | what it does |
|---|---|
| `opus-video-pipeline` | entry point: explainers and music/lyric videos with HyperFrames, Remotion and Manim, zero extra cost |
| `video-doctor` | health check and installer for the local video toolchain |
| `render-to-real` | paid fal.ai 3D-to-video restyle (quote, approval, one POST, recover); only with a capped approval |
| `h3-local-restyle` | free local MiniMax H3 restyle on Apple Silicon (ComfyUI on MPS, Blender depth control, anime/photo refs); `comfyui/` holds the custom node, launcher and requirements |
| `mac-fleet` | split work across the Mac minis over Tailscale (`scripts/fleet.py`: check, jobs, H3 shot hand-off, remote upscale, cleanup) |

Third-party packs (gstack, HyperFrames, Remotion, media skills) come from their own installers and are not kept here.
Secrets never live in skills: keys stay in the git-ignored `.env`.
