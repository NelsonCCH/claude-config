#!/bin/bash
# Set up Nelson's Claude config on a Mac the same way as on his PC: ~/.claude points INTO this repo (symlinks), so an
# edit made on the Mac is an edit to the repo; commit and push from here as on the PC. Idempotent: run again any time
# (e.g. after a new skill appears in the repo). Usage, from anywhere:  bash ~/Documents/GitHub/claude-config/mac-install.sh
# Needs: git and python3 (Xcode command line tools provide both). Existing non-link files in ~/.claude are moved to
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

python3 "$SRC/hooks/install_hooks.py" python3
echo "claude-config: linked CLAUDE.md, $(ls -d "$SRC"/skills/*/ | wc -l | tr -d ' ') skills, hooks and agents into $DEST"
echo "Not on the Mac: game-design (private repo), his vault, PC-only memory. Restart Claude to load the changes."
