# claude-config

Nelson's personal Claude Code configuration: the global `CLAUDE.md` and his own skills. This repo is the single source
of truth, with git history as the record of changes.

**This repo is public.** Never put passwords, keys, tokens or private personal data in it. Commits use the GitHub
noreply address.

- **On his PC:** `~/.claude/CLAUDE.md` contains one line importing this repo's `CLAUDE.md`, and each
  `~/.claude/skills/<name>` is a junction to `skills/<name>` here, so edits made on the PC are edits to this repo.
  Commit and push after each change (Nelson's standing permission, 2026-12-01).
- **In cloud sessions (claude.ai/code):** the environment's setup script (`cloud-setup.sh`, pasted into the cloud
  environment settings) clones this repo at the start of every session and copies `CLAUDE.md` and `skills/` into
  `~/.claude`. If the clone fails, it writes a warning `CLAUDE.md` so the session reports it. Verified 2026-12-01.
- **Not here:** `game-design` stays in the private repo `Game Design Library` (built from design books; kept out of a
  public repo), so cloud sessions do not have it.
- Spend logs (`spend_log.jsonl`) written by `ask-chatgpt` and `image-gen` are git-ignored and stay on the PC.
