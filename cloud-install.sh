#!/bin/bash
# Run by cloud-setup.sh after it clones this repo. Lives in the repo so changes here need no re-paste into the cloud
# environment settings. Installs CLAUDE.md, skills, agents and hooks into ~/.claude.
set -e
SRC="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$HOME/.claude/skills" "$HOME/.claude/hooks" "$HOME/.claude/agents"
cp "$SRC/CLAUDE.md" "$HOME/.claude/CLAUDE.md"
cp -r "$SRC/skills/." "$HOME/.claude/skills/"
cp "$SRC"/hooks/*.py "$HOME/.claude/hooks/"
cp "$SRC"/agents/*.md "$HOME/.claude/agents/"
echo "claude-config: installed CLAUDE.md and $(ls "$SRC/skills" | wc -l) skills"
python3 "$SRC/hooks/install_hooks.py" python3
