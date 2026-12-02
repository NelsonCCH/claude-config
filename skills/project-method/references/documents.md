# The project's documents and how they stay current

Projects run for weeks across many sessions and compactions. Anthropic's guidance for long-running agents: a progress
file, a feature list with pass status, one feature at a time, a commit per step, and git as the history. Our files map
onto that. History lives in git, never in a document.

## The set

All at the repo root except research and spikes. Each starts with one line: purpose, reader, when to read.

| File | Holds | Rules |
|---|---|---|
| `AGENTS.md` | How we work (method, rigour, review), project rules, the must-read index | Under about 100 lines. No status, no changelog. Loaded by the harness every session |
| `BRIEF.md` | Problem, user, success, non-goals, constraints, riskiest assumptions | Short, Chinese, full plain sentences with no unexplained terms (Nelson reads it). Marked "direction, not spec" |
| `SPEC.md` | One line per behaviour the user sees, each with one or two concrete examples and a status (`todo` / `passes`); the not-building list | Chinese (Nelson keeps or drops lines). The examples become acceptance tests. Only the current version in detail |
| `ARCHITECTURE.md` | Components, data, main tools, and why | 1-2 pages, English |
| `DECISIONS.md` | Date, layer, decision, reason; one or two lines each | Append only. A reversed decision is struck through with the new one below |
| `STATUS.md` | Where we are on the tree, next three steps, open questions for Nelson, parked items, risks; later phases one line each | One page. Rewritten, never appended. Injected at every session start and after compaction |
| `docs/research/`, `docs/spikes/` | Research notes, prototype reports | Frozen once written; cited from `DECISIONS.md` |

Anything else must justify itself: who reads it, and when. Agent-facing files are English; files Nelson reads are
Chinese; never both.

## The must-read index

Two tiers, in `AGENTS.md`:
1. **Always:** `AGENTS.md` itself and `STATUS.md`. Both arrive automatically; keep them small, since every session
   pays for them.
2. **Read when:** one line per other document saying when it is needed, for example
   `ARCHITECTURE.md` - before changing data, structure or tools. A folder may have one line
   (`docs/research/` - when a decision cites it).

Keep it current:
- A new document gets its index line in the same commit (the Stop hook reminds when a new file under `docs/` or a
  new root `.md` is not mentioned in `AGENTS.md`).
- Each time `STATUS.md` is rewritten, glance at the index: remove lines for documents nobody needs any more and
  delete or archive those documents.
- When an agent finds a document wrong, fix it at once or note it in `STATUS.md` open questions.

## Hooks that enforce this (claude-config `hooks/`)

- `session_status.py` (SessionStart, also after compaction): injects `STATUS.md` when the repo has one.
- `stop_check.py` (Stop): reminds once when this session committed but did not update `STATUS.md`, and when a new
  document is missing from the `AGENTS.md` index.

Stop there: no generators, sync engines or read tracking; they cost more than the drift they prevent.

## Templates

`STATUS.md`:
```
Purpose: where the project stands; read first every session (injected). Rewritten, never appended.
Updated: <date>
Layer: <0-6>, <what we are deciding or building>
Next: 1. ... 2. ... 3. ...
Open questions for Nelson: ...
Parked (belongs to a later layer): ...
Risks: ...
Later phases: one line each.
```

`SPEC.md` line:
```
- [todo] Teacher exports a paper to Word. Example: 10 chosen questions -> one .docx with the answers on a separate page.
```

`DECISIONS.md` line:
```
- 2026-12-02 L2: build the thinnest end-to-end version first, because the teacher's needs are unclear until he uses it.
```
