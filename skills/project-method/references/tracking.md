# Keeping a multi-session project on track

Projects run for weeks across many sessions and context compactions. An agent picking one up must know within minutes
where the project stands, where it is heading, and how its task fits. Three files do this; history lives in git.

| File | Holds | How it is written |
|---|---|---|
| `STATUS.md` | Where we are on the tree, the next three steps, open questions for Nelson, known risks | One page. **Rewritten, never appended.** Old status is in git |
| `DECISIONS.md` | Every decision with its layer, date and reason, one or two lines each | Appended. A reversed decision is struck through with the new one below it |
| `AGENTS.md` | How to work in this project, the must-read list, project rules | Under about 100 lines. No changelog, no status |

A roadmap of phases, when the project has phases, is a short section of `STATUS.md` or its own stable file; it is not
a diary. Specs and research notes are separate files linked from these three.

## Rules

- **Each fact lives in one file.** Others link to it. No copies across repos, no translated twins (documents for Nelson
  are Chinese only; documents for agents English only), no generated files nobody reads.
- **Every document must justify existing:** who reads it, when. If nobody does, delete it.
- **Update `STATUS.md` at the end of each piece of work,** in the same commit as the work.
- **Picking up:** read `AGENTS.md`, `STATUS.md`, then the tail of `DECISIONS.md`; check `git log` since the status
  date; if they disagree, fix `STATUS.md` first.

## Enforcement

Prose reminders get forgotten. The `stop_check` hook (claude-config `hooks/`) reminds once when a session made commits
in a project that has a `STATUS.md` but did not touch it. Stop there: no generators or sync engines; they cost more
than the drift they prevent.
