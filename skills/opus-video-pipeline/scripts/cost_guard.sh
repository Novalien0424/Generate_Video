#!/usr/bin/env bash
# Zero-extra-cost preflight. Run before every video session:  bash <skill>/scripts/cost_guard.sh
# FAIL = something would bill outside your Claude subscription. Never prints secret values.
set -uo pipefail
fail=0; warn=0
F() { printf '  \033[31mFAIL\033[0m %s\n' "$*"; fail=1; }
W() { printf '  \033[33mWARN\033[0m %s\n' "$*"; warn=1; }
P() { printf '  \033[32m ok \033[0m %s\n' "$*"; }

echo "== Claude Code billing (must be your Pro/Max subscription)"
for v in ANTHROPIC_API_KEY ANTHROPIC_AUTH_TOKEN; do
  if [[ -n "${!v:-}" ]]; then F "$v is set → Claude Code bills per-token API instead of the subscription. Unset it or start with scripts/safe-claude.sh"; else P "$v not set"; fi
done
for v in ANTHROPIC_BASE_URL CLAUDE_CODE_USE_BEDROCK CLAUDE_CODE_USE_VERTEX CLAUDE_CODE_USE_FOUNDRY; do
  [[ -n "${!v:-}" ]] && F "$v is set → requests are routed away from your subscription"
done
for f in ~/.zshrc ~/.zprofile ~/.zshenv ~/.bashrc ~/.bash_profile ~/.profile ~/.config/fish/config.fish ./.env ./.env.local ../.env; do
  [[ -f "$f" ]] && grep -Eq '^[[:space:]]*(export[[:space:]]+)?ANTHROPIC_API_KEY=' "$f" 2>/dev/null && \
    W "$f defines ANTHROPIC_API_KEY (new shells will inherit it; tools like OpenClaw often need it — keep it out of the shell you launch claude from)"
done

echo "== paid media providers visible to tools (auto-detected by some skills)"
for v in OPENAI_API_KEY OPENROUTER_API_KEY FAL_KEY FAL_API_KEY HEYGEN_API_KEY ELEVENLABS_API_KEY GEMINI_API_KEY GOOGLE_API_KEY REPLICATE_API_TOKEN RUNWAYML_API_SECRET KIE_API_KEY SUNO_API_KEY AWS_ACCESS_KEY_ID; do
  [[ -n "${!v:-}" ]] && W "$v is set — e.g. a Gemini key makes HyperFrames generate BGM via Lyria; AWS keys enable Lambda rendering. safe-claude.sh hides these."
done
[[ -d ~/.heygen ]] && W "~/.heygen credentials exist — HyperFrames prefers HeyGen providers when signed in; this pipeline does not need them (choose offline/local)."
[[ $warn -eq 0 && $fail -eq 0 ]] && P "no paid provider keys in this environment"

echo "== local toolchain (free)"
command -v ffmpeg >/dev/null && P "ffmpeg" || F "ffmpeg missing"
command -v node >/dev/null && P "node $(node -v)" || W "node missing (needed for HyperFrames/Remotion)"

echo
echo "In Claude Code, confirm once per session:  /status → shows your Claude subscription, not an API key."
echo "Keep 'usage credits' / extra usage OFF in claude.ai settings so hitting a limit pauses work instead of billing."
echo "Use interactive Claude Code; avoid wrapping this pipeline in 'claude -p' loops (its plan treatment may change)."
[[ $fail -eq 1 ]] && { echo "RESULT: FAIL — fix the items above before starting."; exit 1; }
echo "RESULT: OK$([[ $warn -eq 1 ]] && echo " (with warnings)")"
