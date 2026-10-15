#!/usr/bin/env bash
# Start Claude Code with every paid-API credential removed from ITS environment only, so it can
# only use your Claude subscription and skills cannot silently reach paid media providers.
# Your shell, OpenClaw, and other tools keep their variables.   Usage: bash safe-claude.sh [claude args]
exec env -u ANTHROPIC_API_KEY -u ANTHROPIC_AUTH_TOKEN -u ANTHROPIC_BASE_URL \
  -u CLAUDE_CODE_USE_BEDROCK -u CLAUDE_CODE_USE_VERTEX -u CLAUDE_CODE_USE_FOUNDRY \
  -u OPENAI_API_KEY -u OPENROUTER_API_KEY -u FAL_KEY -u FAL_API_KEY -u HEYGEN_API_KEY \
  -u ELEVENLABS_API_KEY -u GEMINI_API_KEY -u GOOGLE_API_KEY -u REPLICATE_API_TOKEN \
  -u RUNWAYML_API_SECRET -u KIE_API_KEY -u SUNO_API_KEY -u AWS_ACCESS_KEY_ID -u AWS_SECRET_ACCESS_KEY \
  claude "$@"
