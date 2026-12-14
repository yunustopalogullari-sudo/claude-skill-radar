#!/usr/bin/env bash
# Claude Code SessionStart hook (startup only):
#  1) puts the newest report you have not seen yet into Claude's context, once;
#  2) once a day, starts a scan in the background. Never blocks the session.
[ -n "$SKILL_RADAR_RUNNING" ] && exit 0
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DATA="${SKILL_RADAR_HOME:-$HOME/.claude/skill-radar}"
REPORTS="$DATA/reports"; STATE="$DATA/state"
mkdir -p "$REPORTS" "$STATE"
TODAY=$(date +%F)
[ -e "$STATE/paused" ] && exit 0

LATEST=$(ls -1 "$REPORTS"/*.md 2>/dev/null | tail -1)
if [ -n "$LATEST" ] && [ ! -e "$STATE/shown-$(basename "$LATEST" .md)" ]; then
  touch "$STATE/shown-$(basename "$LATEST" .md)"
  echo "[SKILL RADAR] A new Skill Radar report is below. In your first reply, tell the user about it BRIEFLY (3-5 lines: pick names and which project each helps) in the user's language, and give the full path: $LATEST . If the user asks to install a pick, follow the skill-radar skill: audit the repo first, then install only with the user's approval."
  echo "-----"
  head -c 6000 "$LATEST"
fi

if [ ! -e "$REPORTS/$TODAY.md" ]; then
  LOCK="$STATE/running.pid"
  if [ -e "$LOCK" ] && kill -0 "$(cat "$LOCK")" 2>/dev/null; then exit 0; fi
  # after a failed scan, retry at most every 2 hours
  if [ -e "$STATE/tried-$TODAY" ] && [ -n "$(find "$STATE/tried-$TODAY" -mmin -120 2>/dev/null)" ]; then exit 0; fi
  touch "$STATE/tried-$TODAY"
  PY=$(command -v python3 || command -v python)
  [ -z "$PY" ] && exit 0
  nohup /bin/bash -c "echo \$\$ > '$LOCK'; '$PY' '$DIR/scan.py' >>'$STATE/last-run.log' 2>&1; rm -f '$LOCK'" >/dev/null 2>&1 &
  disown 2>/dev/null
fi
exit 0
