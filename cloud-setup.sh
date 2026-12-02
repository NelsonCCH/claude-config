#!/bin/bash
# Setup script for Claude Code cloud environments (claude.ai/code -> environment settings -> setup script).
# Pulls Nelson's personal Claude config (global CLAUDE.md + skills) into ~/.claude at the start of every cloud session.
# Cloud sessions can only reach the session's own repo, so the private config repo needs CLAUDE_CONFIG_TOKEN
# (a fine-grained, read-only token for NelsonCCH/claude-config) in the environment's variables.
# On failure it does not block the session; it writes a warning CLAUDE.md so the agent tells Nelson at once.

REPO="NelsonCCH/claude-config"
DEST="/tmp/claude-config"
mkdir -p "$HOME/.claude/skills"
rm -rf "$DEST"

if [ -n "$CLAUDE_CONFIG_TOKEN" ]; then
  URL="https://x-access-token:${CLAUDE_CONFIG_TOKEN}@github.com/${REPO}.git"
else
  URL="https://github.com/${REPO}.git"
fi

if ERR=$(git clone --quiet --depth 1 "$URL" "$DEST" 2>&1); then
  cp "$DEST/CLAUDE.md" "$HOME/.claude/CLAUDE.md"
  cp -r "$DEST/skills/." "$HOME/.claude/skills/"
  echo "claude-config: installed CLAUDE.md and $(ls "$DEST/skills" | wc -l) skills"
else
  ERR="${ERR//$CLAUDE_CONFIG_TOKEN/***}"
  echo "claude-config: clone FAILED: $ERR"
  cat > "$HOME/.claude/CLAUDE.md" <<EOF
# WARNING: Nelson's personal config did not load
The cloud setup script could not clone ${REPO} (error: ${ERR}).
At the start of your first reply, tell Nelson in Traditional Chinese that his global CLAUDE.md and skills did not load
in this cloud session, and quote the error. Then carry on with his request.
EOF
fi
exit 0
