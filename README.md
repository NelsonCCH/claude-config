# claude-config

Nelson's personal Claude Code configuration: the global `CLAUDE.md` and his own skills. This repo is the single source
of truth, with git history as the record of changes.

- **On his PC:** `~/.claude/CLAUDE.md` and `~/.claude/skills/<name>` point here (links), so edits made on the PC are
  edits to this repo. Commit and push after each change.
- **In cloud sessions (claude.ai/code):** the environment's setup script (`cloud-setup.sh`) clones this repo at the
  start of every session and copies `CLAUDE.md` and `skills/` into `~/.claude`.

Status (2026-12-01): sync test in progress; only `claude-cli-automation` is here so far.
