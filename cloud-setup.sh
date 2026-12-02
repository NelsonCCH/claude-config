#!/bin/bash
# Setup script for Claude Code cloud environments (claude.ai/code -> environment settings -> setup script).
# Pulls Nelson's personal Claude config (global CLAUDE.md + skills) into ~/.claude at the start of every cloud session,
# so cloud sessions get the same instructions and skills as his PC. Never fails the session: on any error it skips.

REPO="NelsonCCH/claude-config"
DEST="/tmp/claude-config"

rm -rf "$DEST"
if [ -n "$CLAUDE_CONFIG_TOKEN" ]; then
  URL="https://x-access-token:${CLAUDE_CONFIG_TOKEN}@github.com/${REPO}.git"
else
  URL="https://github.com/${REPO}.git"
fi

if git clone --quiet --depth 1 "$URL" "$DEST" 2>/dev/null; then
  mkdir -p "$HOME/.claude/skills"
  cp "$DEST/CLAUDE.md" "$HOME/.claude/CLAUDE.md"
  cp -r "$DEST/skills/." "$HOME/.claude/skills/"
  echo "claude-config: installed CLAUDE.md and $(ls "$DEST/skills" | wc -l) skills"
else
  echo "claude-config: clone failed, skipped (set CLAUDE_CONFIG_TOKEN if the repo is not reachable)"
fi
exit 0
