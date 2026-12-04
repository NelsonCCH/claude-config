---
name: claude-config
description: How Nelson's Claude setup is organised and changed - where a rule, lesson or preference belongs (global CLAUDE.md, a skill, a project's AGENTS.md, memory, a hook, his vault), the principles every skill of his follows, and the workflow to add, edit, retire or test a skill so it reaches both his PC and cloud sessions. Use when creating, editing, splitting, merging or deleting one of his skills or his global CLAUDE.md; when he says "always do X", "from now on", "remember this for every project" or "add a rule"; when a lesson learned in one project might apply to others; or when reviewing his skills for overlap or staleness.
---

# Nelson's Claude config: where things go and how to change them

The single source is the **public** GitHub repo `NelsonCCH/claude-config`, cloned at
`C:\Users\Nelson\Documents\GitHub\claude-config` (see its `README.md`). It holds the global `CLAUDE.md` and his own
skills. Nothing private goes in: no passwords, keys, tokens, personal data, or material copied from paid books.

- **PC:** `~/.claude/CLAUDE.md` is one `@import` line; each `~/.claude/skills/<name>` is a junction into the repo.
- **Cloud:** the environment setup script clones the repo into `~/.claude` at every session start.
- **Exceptions:** `game-design` lives in the private repo `Game Design Library` (built from books), so cloud sessions
  lack it. `~/.claude/skills/synced` and account plugins are managed by claude.ai; do not edit them here.

## Where a rule goes

| It is... | Put it in |
|---|---|
| How to behave with Nelson in every session (language, challenge, proportion) | global `CLAUDE.md` |
| Know-how for one kind of task (coding, design, games, a tool) | a skill |
| A rule or decision for one project | that project's `AGENTS.md` / `CLAUDE.md` |
| A fact only useful in one project folder on this PC | memory (per folder; never reaches other projects or the cloud) |
| A rule a machine can check (blocked command, format, leftovers) | a hook in the repo's `hooks/` (see its `README.md`); a checkable rule kept only as prose counts as not done |
| A custom subagent type (`agents/<name>.md`) | the project's `.claude/agents/` if it serves one project; the repo's `agents/` (junction `~/.claude/agents`) only if any project could use it, since global ones are listed in every session |
| Who Nelson is, or knowledge he studied | his vault (never auto-loaded: only for lookups, not for steering) |

Not every lesson earns a place. Add one only if it would change what an agent does next time and the mistake is likely
to recur. When adding to `CLAUDE.md`, merge or remove another rule first; it is loaded in every session.

## Principles for every skill

1. **One skill per moment the agent can recognise** ("starting a game", "writing kept code"). The description names
   those moments in the words Nelson uses; the description is the only part always loaded, so it does the triggering.
2. **Short body, depth in `references/`.** The body routes ("for X read `references/x.md`"); keep it under ~150 lines.
3. **Each rule lives in one place.** Other skills point to it ("also load `coding-discipline`"); never copy it.
4. **Say how to scale down.** State when the skill's heavier steps are not worth it, so small jobs stay small.
5. **Skills hold task know-how only.** Behaviour rules belong in `CLAUDE.md`, project rules in the project.

Skills are written in English. For the mechanics of writing one (anatomy, progressive disclosure, description wording)
follow Anthropic's `skill-creator` skill, but skip its eval, benchmark and viewer loop unless a skill keeps failing to
trigger or misbehaving: that loop costs far more than a skill of his is worth.

## Workflow

1. Edit inside the repo (on the PC the junction means editing `~/.claude/skills/<name>` is the same thing).
2. **New skill on the PC:** create the junction, or the PC will not see it:
   `New-Item -ItemType Junction -Path "$HOME\.claude\skills\<name>" -Target "C:\Users\Nelson\Documents\GitHub\claude-config\skills\<name>"`
3. **Retire a skill:** delete its folder and its junction; git history keeps it. Remove pointers to it from other
   skills and `CLAUDE.md` (grep the repo for its name).
4. **Hooks:** add the script to `hooks/` and its entry to `hooks/hooks.json`, then run
   `python hooks/install_hooks.py python` on the PC (the cloud installs at session start). Before trusting a hook,
   break its rule on purpose once and see it fire, and check it stays quiet on a normal case. Hooks must never trap
   the agent: block once, then let it answer.
5. Commit and push without asking (Nelson's standing permission for this repo), so the cloud gets it next session.
6. **Check it triggers** when you wrote or changed a description: in a fresh session (the current one keeps the
   descriptions it started with), give one prompt Nelson would plausibly type and see whether the skill loads. One
   should-trigger and one near-miss should-not-trigger prompt is enough.
7. Tell Nelson in one or two lines what changed and why.
