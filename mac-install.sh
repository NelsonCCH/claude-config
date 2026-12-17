#!/bin/bash
# Set up Nelson's Claude config on a Mac the same way as on his PC: ~/.claude points INTO this repo (symlinks), so an
# edit made on the Mac is an edit to the repo; commit and push from here as on the PC. Idempotent: run again any time
# (e.g. after a new skill appears in the repo). Usage, from anywhere:  bash ~/Documents/GitHub/claude-config/mac-install.sh
# Needs: git and Python 3.11+ for the hooks (brew install python@3.12; the script finds it). Existing non-link files in ~/.claude are moved to
# ~/.claude/backup-<time>/ instead of being overwritten.
set -e
SRC="$(cd "$(dirname "$0")" && pwd)"
DEST="$HOME/.claude"
BACKUP="$DEST/backup-$(date +%Y%m%d-%H%M%S)"
mkdir -p "$DEST/skills"

link() {  # link <target> <link path>: replace an old link; move a real file/folder aside first
  local target="$1" path="$2"
  if [ -L "$path" ]; then rm "$path"
  elif [ -e "$path" ]; then mkdir -p "$BACKUP"; mv "$path" "$BACKUP/"; echo "moved old $(basename "$path") to $BACKUP"
  fi
  ln -s "$target" "$path"
}

# Global instructions: one import line, as on the PC.
if [ -e "$DEST/CLAUDE.md" ] && ! grep -qx "@$SRC/CLAUDE.md" "$DEST/CLAUDE.md"; then
  mkdir -p "$BACKUP"; mv "$DEST/CLAUDE.md" "$BACKUP/"; echo "moved old CLAUDE.md to $BACKUP"
fi
echo "@$SRC/CLAUDE.md" > "$DEST/CLAUDE.md"

# Skills: one link per skill folder (account-managed folders such as skills/synced are left alone).
for d in "$SRC"/skills/*/; do
  name="$(basename "$d")"
  link "$SRC/skills/$name" "$DEST/skills/$name"
done
link "$SRC/hooks" "$DEST/hooks"
link "$SRC/agents" "$DEST/agents"

# Hooks need Python 3.11+ (edit_check.py reads pyproject.toml with tomllib; on 3.10 it silently skips the strict
# check). `python3` on a Mac is often older (Xcode's 3.9, a python.org 3.10) and Homebrew's python@3.12 links only
# `python3.12`, so pick the first 3.11+ interpreter and write its absolute path into the hook commands.
PY=""
for c in python3.13 python3.12 python3.11 python3 /opt/homebrew/bin/python3.13 /opt/homebrew/bin/python3.12 /opt/homebrew/bin/python3.11; do
  p="$(command -v "$c" 2>/dev/null)" || continue
  if "$p" -c 'import sys; sys.exit(sys.version_info < (3, 11))' 2>/dev/null; then PY="$p"; break; fi
done
if [ -z "$PY" ]; then echo "claude-config: need Python 3.11+ for the hooks: brew install python@3.12, then run this again" >&2; exit 1; fi
"$PY" "$SRC/hooks/install_hooks.py" "$PY"
echo "claude-config: linked CLAUDE.md, $(ls -d "$SRC"/skills/*/ | wc -l | tr -d ' ') skills, hooks and agents into $DEST"
echo "Not on the Mac: game-design (private repo), his vault, PC-only memory. Restart Claude to load the changes."
