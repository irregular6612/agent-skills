#!/bin/bash
# Recover Herdr App placement for resumed Codex threads run by the app-server.
set -euo pipefail
if [[ -z ${HC_TERMINAL_ID:-} && ${HERDR_ENV:-} != 1 ]]; then
  : "${CODEX_THREAD_ID:?No Codex thread or inherited Herdr terminal}"
  candidates=$(hc ls --json | jq -r '.terminals[] | select(.state == "live") | .address')
  matches=()
  for terminal in $candidates; do
    if hc get "$terminal" --json | jq -e --arg thread "$CODEX_THREAD_ID" '
      .state == "live" and .foreground.name == "codex" and
      (.foreground.argv | index("resume") != null and index($thread) != null) and
      (.labels["herdr.space"] | type == "string")' >/dev/null; then
      matches+=("$terminal")
    fi
  done
  if [[ ${#matches[@]} != 1 ]]; then
    echo "Expected exactly one live Herdr Codex terminal resuming this thread; found ${#matches[@]}." >&2
    exit 1
  fi
  export HC_TERMINAL_ID="${matches[0]}"
fi
skill_home=$(dirname "$(dirname "$(dirname "$0")")")
spawn="$skill_home/herdr-spawn/scripts/spawn.sh"
if [[ ! -x "$spawn" ]]; then
  for root in "${CLAUDE_CONFIG_DIR:-$HOME/.claude}" "${CODEX_HOME:-$HOME/.codex}"; do
    if [[ -x "$root/skills/herdr-spawn/scripts/spawn.sh" ]]; then
      spawn="$root/skills/herdr-spawn/scripts/spawn.sh"
      break
    fi
  done
fi
if [[ ! -x "$spawn" ]]; then
  echo "Run the installed fable-review launcher alongside the herdr-spawn skill." >&2
  exit 1
fi
placement=()
if [[ ${1:-} == --tab ]]; then
  placement=(--tab "$PWD")
  shift
fi
if [[ $# != 2 || ! -r $2 ]]; then
  echo "Usage: review.sh [--tab] name prompt-file" >&2
  exit 2
fi
exec "$spawn" ${placement[@]+"${placement[@]}"} --model fable claude "$1" "$2"
