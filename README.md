# claude-config

Nelson's personal Claude Code configuration: the global `CLAUDE.md` and his own skills. This repo is the single source
of truth, with git history as the record of changes.

**This repo is public.** Never put passwords, keys, tokens or private personal data in it. Commits use the GitHub
noreply address.

- **On his PC:** `~/.claude/CLAUDE.md` contains one line importing this repo's `CLAUDE.md`, and each
  `~/.claude/skills/<name>` is a junction to `skills/<name>` here, so edits made on the PC are edits to this repo.
  Commit and push after each change (Nelson's standing permission, 2026-12-01).
- **On his MacBook:** same model as the PC, with symlinks instead of junctions: clone this repo to
  `~/Documents/GitHub/claude-config` and run `bash mac-install.sh` (idempotent; re-run after a new skill appears). It
  writes the absolute path of a Python 3.11+ (e.g. Homebrew `python3.12`) into the hook commands, since `python3` on
  a Mac may be older and the hooks need `tomllib`.
  Edits on the Mac are edits to this repo; commit and push from there. Added 2026-12-17 for piano play.
- **In cloud sessions (claude.ai/code):** the environment's setup script (`cloud-setup.sh`, pasted into the cloud
  environment settings) clones this repo at the start of every session and runs `cloud-install.sh`, which copies
  `CLAUDE.md`, `skills/` and `hooks/` into `~/.claude` and installs the hooks. Only `cloud-setup.sh` is pasted, so
  changes to anything else need no re-paste. If the clone fails, it writes a warning `CLAUDE.md` so the session reports it. Verified 2026-12-01.
- **Hooks** (`hooks/`): rules enforced by machine rather than by memory. `hooks.json` lists them; `install_hooks.py`
  merges that list into `~/.claude/settings.json` (on the PC `~/.claude/hooks` is a junction to `hooks/`; re-run
  `python hooks/install_hooks.py python` after changing `hooks.json`). `cloud-install.sh` does the same in the cloud.
  - `no_heredoc_scripts.py`: blocks code fed to an interpreter through a heredoc, and a Python started with no program
    (it spins for ever and fills the kernel memory). `install_hooks.py` also sets `PYTHON_BASIC_REPL=1`, which ends one
    that slips through.
  - `browser_guard.py`: refuses automated Chrome or Edge with a fresh profile (each is a failed Windows logon, ten in
    ten minutes lock his account), any automated browser while failed logons are being counted, and sends back code that
    would open one as soon as an agent writes it.
  - `edit_check.py`: after each edit, type-checks (projects set to strict) and lints (projects with ruff or eslint
    config) the edited file; templates in `skills/coding-discipline/templates/`.
  - `commit_check.py`: sends back a commit that weakens tests or checks without a `Test-change:` line.
  - `stop_check.py`: before a turn ends, reminds once about leftover processes, stray new files, untested edits, a
    `STATUS.md` not updated after commits, new documents missing from the `AGENTS.md` index, and a turn that changed
    decision, spec, steering or trial files without touching the design-rationale document.
  - `session_status.py`: at session start and after compaction, injects the project's `STATUS.md` if it has one, and
    points to the design-rationale document (after a compaction: save unrecorded reasoning now).
- **Agents** (`agents/`): global custom subagent types; on the PC `~/.claude/agents` is a junction to it.
  `files-worker` (files and shell only) is the cheap default for repeated subagent jobs. Agents for one project live
  in that project's `.claude/agents/`.
- **Backlog:** deferred work on this setup is in `BACKLOG.md`.
- **Not here:** `game-design` stays in the private repo `Game Design Library` (built from design books; kept out of a
  public repo), so cloud sessions do not have it.
- Spend logs (`spend_log.jsonl`) written by `ask-chatgpt` and `image-gen` are git-ignored and stay on the PC.
- **Remote Control before sign-in** (`remote-control/`): `service.ps1` keeps `claude remote-control` running and
  `install.ps1` (once, as administrator) makes it a boot task on the PC, so it can be reached from the phone after a
  restart with nobody at it. Tried by hand on 2026-12-24 beside the desktop app; installed that night: after a real restart
  it came up in Windows session 0 by itself, 74 s after boot. Not yet seen: use of it before anyone signs in. Logs: `~/.claude/remote-control/`.
