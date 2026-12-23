#!/usr/bin/env bash
# Start Claude Code with paid-API credentials removed from ITS environment only, so it uses your
# Claude subscription and skills cannot silently reach paid media providers.
# Your shell and other tools keep their variables. It also hands Claude Code this repository's tools (env.sh):
# HYPERFRAMES_PYTHON, VIDEO_HOME and .tools/bin on PATH. ./start.sh at the repository root runs this script.
#
#   bash safe-claude.sh [--with-audio-keys] [claude args]
#
#   --with-audio-keys  keep ELEVENLABS_API_KEY / AZURE_SPEECH_KEY for a session that makes FINAL
#                      audio (references/cost-policy.md). Demo sessions omit it.
# Anthropic billing/routing, video-generation and unofficial Suno keys are always removed.
. "$(dirname "${BASH_SOURCE[0]}")/env.sh"
command -v claude >/dev/null || { echo "Claude Code is not installed: https://code.claude.com/docs/en/setup" >&2; exit 127; }
AUDIO_KEYS=(-u ELEVENLABS_API_KEY -u AZURE_SPEECH_KEY)
if [[ "${1:-}" == "--with-audio-keys" ]]; then AUDIO_KEYS=(); shift; fi
exec env -u ANTHROPIC_API_KEY -u ANTHROPIC_AUTH_TOKEN -u ANTHROPIC_BASE_URL \
  -u CLAUDE_CODE_USE_BEDROCK -u CLAUDE_CODE_USE_VERTEX -u CLAUDE_CODE_USE_FOUNDRY \
  -u OPENAI_API_KEY -u OPENROUTER_API_KEY -u FAL_KEY -u FAL_API_KEY -u HEYGEN_API_KEY \
  -u HF_KEY -u HF_API_KEY -u HF_API_SECRET -u HF_CREDENTIALS \
  -u GEMINI_API_KEY -u GOOGLE_API_KEY -u REPLICATE_API_TOKEN \
  -u RUNWAYML_API_SECRET -u KIE_API_KEY -u SUNO_API_KEY -u AWS_ACCESS_KEY_ID -u AWS_SECRET_ACCESS_KEY \
  ${AUDIO_KEYS[@]+"${AUDIO_KEYS[@]}"} claude "$@"
