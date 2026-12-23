#!/usr/bin/env bash
# Print ONE API key for a command substitution, e.g.  -H "xi-api-key: $(bash secret.sh ELEVENLABS_API_KEY)"
# Never run it bare (that would print the key into a transcript). Lookup order, as render-to-real does for fal:
#   1. the exported variable   2. the project's .env (parsed as text, never sourced; must be owner-only)
#      ($VIDEO_ENV, else .env in the repository env.sh finds, else ~/Projects/Generate_Video/.env)
#   3. the macOS Keychain, service = the variable name   (security add-generic-password -s NAME -a "$USER" -w)
# The key never has to live in Claude Code's environment, so skills cannot auto-detect it.
set -uo pipefail
name=${1:-}
[[ $name =~ ^[A-Z][A-Z0-9_]*$ ]] || { echo "usage: secret.sh VAR_NAME" >&2; exit 2; }
[[ -n "${!name:-}" ]] && { printf '%s' "${!name}"; exit 0; }
. "$(dirname "${BASH_SOURCE[0]}")/env.sh"
env_file=${VIDEO_ENV:-$VIDEO_HOME/.env}
[[ -z "${VIDEO_ENV:-}" && ! -f $env_file ]] && env_file="$HOME/Projects/Generate_Video/.env"
if [[ -f $env_file ]]; then
  perms=$(stat -c %a "$env_file" 2>/dev/null || stat -f %Lp "$env_file")   # GNU, else macOS
  [[ $perms == 600 || $perms == 400 ]] || { echo "secret.sh: $env_file must be owner-only (chmod 600)" >&2; exit 1; }
  v=$(grep -E "^(export[[:space:]]+)?$name=" "$env_file" | tail -1 | cut -d= -f2- | sed -E 's/^["'\'']//; s/["'\'']$//')
  [[ -n $v ]] && { printf '%s' "$v"; exit 0; }
fi
security find-generic-password -s "$name" -w 2>/dev/null | tr -d '\n' && exit 0
echo "secret.sh: $name not found (environment, $env_file, Keychain service $name)" >&2
exit 1
