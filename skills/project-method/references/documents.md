# The project's documents and how they stay current

Projects run for weeks across many sessions and compactions, and every session starts with no memory. Practitioners
converge on the same few kinds of document (Anthropic's long-running agent harness: progress file, feature list with
pass status, git as history; Cline's Memory Bank; Kiro's steering files; ADRs for decisions). Our set is that common
core. It fails in two ways if left alone: new document types get invented, and nothing is ever deleted, until the
documents outgrow what an agent can hold (one past project: about 400 files, 4.7 MB, in two weeks). Long context windows do
not fix this: agents degrade well before the window is full ("context rot"). So the set is closed, documents have
size caps, and deletion is part of the work.

## Two classes, with opposite rules

| Class | What | Rules |
|---|---|---|
| **Living** | The files in "The set" below | Read at session start or when the index says. Size-capped. When out of date, **rewritten**, not appended to. Exactly one copy of each fact |
| **Record** | Research notes, prototype reports, reviews, gate evidence, run logs, the lessons log | Live under `docs/frozen-records-do-not-edit/`. Frozen once written; never read at session start; read only when a decision cites them or their own header says when. Never pruned, edited or acted on outside the trigger their header names |

The class is carried by the **path**, not only by prose: an agent with a crowded context still sees the folder name
in every listing, search hit and link. Folder and file names say what is inside and what to do with it, in a few
plain words (`frozen-records-do-not-edit/prototype-reports/`, `lessons-log-for-end-of-project-review.md`), not a
one-word label (`docs/misc/`) and not a sentence (long paths break on Windows and get retyped in every link).

Every document, either class, starts with one line: purpose, reader, when to read, and when it may be deleted.

## The set (living)

All at the repo root. Each cap is the point to split or cut, not a target. Caps count characters, not lines:
a line cap only taught agents to squeeze several facts into 600-character lines (a past project's `DECISIONS.md`, 2026-12-07).
When a file passes its cap, cut or move content; never compress it.
**Never drop open work to fit.** An item that is unbuilt, undecided or waiting for Nelson leaves a document only
when it is done or he drops it. Cut finished detail first; if that is not enough, go over the cap and say so. (A
project's `STATUS.md`, rewritten twice to fit its cap, lost a designed but unbuilt part; the pipeline was then tested
without it and failed, 2026-12-15.)
**`SPEC.md` is the register of what is built.** Update each line's status when the part lands, and read the `todo`
lines before any evaluation: a verdict on a system with unbuilt parts says which parts were missing.

| File | Holds | Rules | Cap |
|---|---|---|---|
| `AGENTS.md` | How we work (method, rigour, review), project rules, the must-read index | No status, no changelog. Loaded by the harness every session. Holds the proposal rule (see "Decisions") | ~12,000 chars |
| `BRIEF.md` | Problem, user, success, non-goals, constraints, riskiest assumptions | Chinese, full plain sentences with no unexplained terms (Nelson reads it). Marked "direction, not spec" | ~6,000 chars |
| `ARCHITECTURE.md` | The system map: the user's main flow step by step, which part serves each step, how parts connect, data, main tools, and why | English. Read by every agent, so each knows how its piece serves the whole. Rewritten when the direction changes | ~22,000 chars |
| `SPEC.md` | One line per behaviour the user sees, each with one or two concrete examples, a status (`todo` / `passes`) and a short "because" when the reason is not obvious; the not-building list | Chinese (Nelson keeps or drops lines). The examples become end-to-end acceptance tests. Only the current version in detail; split by area past the cap | ~30,000 chars |
| `DECISIONS.md` | "Current": decisions not yet settled where they act (see "Decisions"). "Rejected, do not retry": option, why it failed or was refused, one line each | "Current" shrinks as decisions settle; "Rejected" is never pruned | ~15,000 chars |
| `STATUS.md` | Where we are on the tree, next steps (the work list), open questions for Nelson, parked items, risks; later phases one line each | One page. Rewritten, never appended. Injected at every session start and after compaction | ~10,000 chars |
| `docs/design-philosophy-and-rationale.md` | Why the product is built this way: the problem as first stated and as understood later, principles and their conflicts, options weighed and rejected, experiments and what they overturned, the case behind each AI rule, how success is measured, open questions (Nelson, 2026-12-16) | Chinese. Never read whole and never at session start: list its headings, read the matching sections before a design change. Integrated by question, never appended as session notes; keeps superseded reasoning. Explains and links the other files, never restates their facts. Upkeep and template: `design-rationale` skill | none; kept navigable instead |

**No other document types.** Something to track goes into one of these or into a record. Roadmaps go to `STATUS.md`
(later phases one line each); open items and to-dos to `STATUS.md` "Next" and "Parked" (or GitHub Issues if they
outgrow a page); handoffs are a rewrite of `STATUS.md`; white papers and direction papers become `BRIEF.md`,
`ARCHITECTURE.md` and `DECISIONS.md`. A kind of information that truly fits nowhere needs Nelson's yes and a change
to this file first.

Agent-facing files are English; files Nelson reads are Chinese; never both.

## Allowed records

- `prototype-reports/`, `research-notes/`, `review-reports/`, `gate-evidence/`: written once at the end of the work
  they report; cited from `DECISIONS.md`.
- `lessons-log-for-end-of-project-review.md`: Nelson's choice (2026-12-01). Agents append process mistakes
  (what happened, cost, evidence); nobody acts on entries during the project. At the end Nelson and Claude review it
  and move what holds beyond the project into his global `CLAUDE.md`, skills or hooks. Optional per project.
- Requirement-interview transcripts and early direction papers, only until digested (see "Consolidation").

## The must-read index

Two tiers, in `AGENTS.md`:
1. **Always:** `AGENTS.md`, `STATUS.md` (both arrive automatically) and `ARCHITECTURE.md`. Keep them small, since
   every session pays for them.
2. **Read when:** one line per other living document saying when it is needed, and one line for the records folder
   (`docs/frozen-records-do-not-edit/` - only when a decision cites a record or a record's header says so).

A new document gets its index line in the same commit (the Stop hook reminds when a new file under `docs/` or a new
root `.md` is not mentioned in `AGENTS.md`).

## Landing an agreed point

When Nelson agrees to a conclusion, the same reply lands it: in the place it acts (see "Decisions"; `DECISIONS.md`
"Current" only until it settles there, "Rejected" for a refusal), work it implies in `STATUS.md` "Next", the
reasoning behind it in the design-rationale document when it passes that skill's test, and a final line
`已落地於：<files>`. The decision files hold the verdict in one line; the rationale holds the story. A direction that can only live as text still
lands, in `BRIEF.md` or `ARCHITECTURE.md`, which every agent reads; text in a record or the chat does not act.

## Decisions: where they live so nobody has to remember them

A decision only works if it is met at the moment it matters. Text that someone must choose to open is forgotten by
Nelson and by agents alike, so a decision log that only grows protects nothing. Each decision settles in the
strongest place that fits, in this order:
1. **A test or automated check** that fails when someone breaks it: agreed behaviour (SPEC examples become tests)
   and anything ruled out that a machine can detect (the not-building list where checkable). Practitioners call
   this a fitness function.
2. **A comment at the spot in the code** where someone would undo it ("no keyword matching here: the prototype
   missed most paraphrased answers"), for rejected technical approaches.
3. **An always-read file** (`AGENTS.md`, `ARCHITECTURE.md`) for the few directions that shape everything.
4. **`SPEC.md` with its "because"**, for behaviour and scope.
A decision in "Current" leaves `DECISIONS.md` once it has settled in one of these places with its reason (git keeps
the history); the consolidation pass does this. "Rejected, do not retry" stays forever, one line each, because a
rejection has no other place to act.

**The proposal rule** (in every project's `AGENTS.md`): before proposing a new approach, option or scope change to
Nelson, search "Rejected" and `SPEC.md` for it, and say in the proposal "checked Rejected: nothing related" or quote
the related line. The line is visible to Nelson, so a skipped check shows.

Agreed work that is not yet done does not live here: it lands in the work list (below) and, for behaviour, as a
`todo` line in `SPEC.md` that the gate checks.

## The work list

`STATUS.md` "Next" is the project's only ordered work list; no other file holds to-dos (no open-items file, no
notes or remarks sections). Anyone starting a session takes the first item not blocked and needs no other judgement.
- Each item has a stable ID and one line; its details live in the spec or record it points to. The order is the
  arrangement of IDs: inserting moves items, never renumbers them.
- The current phase is itemised; later phases are one line each, broken down when they start.
- New work lands in the same reply that agrees it, at its place in the order (by dependency and the approved plan),
  not at the bottom. Ask Nelson only when the insertion delays something he expects or changes what he gets.
- Work that waits on a trigger (material arriving, a decision) goes to "Parked" with the trigger named; work that
  must happen before a milestone is an item placed before that milestone.

## Consolidation: how documents shrink

Agents rewrite, move and delete documents without asking; git keeps every version, so nothing is lost. Nelson
approves decisions, not tidying. Run a consolidation pass at every phase end or gate, and whenever a living document
passes its cap (the Stop hook names it):
1. Rewrite each living document over its cap: cut what is done, stale or said elsewhere.
2. Merge duplicates into the one file that owns the fact; delete the other copies.
3. Move finished reports and evidence into `docs/frozen-records-do-not-edit/`.
4. Delete documents about features that no longer exist, and ones whose content is better stated elsewhere.
5. **Digest before deleting** elicitation material (interviews, white papers, direction papers): every non-goal,
   every rejected option with its reason, and every "why" behind a requirement must be in `BRIEF.md` or
   `DECISIONS.md` first, and the reasoning and examples worth keeping in the design-rationale document; add what is
   missing, then delete.
6. Settle `DECISIONS.md` "Current": move each decision to its strongest place (see "Decisions") with its reason,
   then delete it from "Current". Never prune "Rejected".
7. Check the index lines still point at real files.

Keep only what someone will read at a named moment. "Might be useful one day" is what git history is for.

## Migrating a project mid-flight

When Nelson asks to adopt this set in a running project:
1. Inventory every document: class, owner fact, keep / merge into / move to records / delete. Show Nelson only the
   decisions that change what he gets or what he wrote with his own hands.
2. Do not disturb live work: first commit or let finish what other sessions are doing; never move a file another
   running session is editing; work on a branch or in small commits, each leaving the project usable.
3. Build `ARCHITECTURE.md` (system map) and `STATUS.md` from the current truth (code, tests, latest decisions), not
   from old plans.
4. Migrate, update every link and the `AGENTS.md` index in the same commit, then run the project's tests.
   **Never add a copy.** Much is usually already written down somewhere (in one past project, every requirement was in
   `RULES.md`, a routing page in `docs/MAP.md`). Prefer reshaping or renaming an existing document into a set file
   over writing a new one. A new living file is created only in the same commit that deletes or freezes every
   document it replaces. Digesting means comparing an old document with the living files and adding only the missing
   lines into the existing file that owns them; never a summary document.
   One project has one home for living documents, in the folder agents start in; other repos keep code or records.
5. Check with a fresh agent given only the always-read files: can it say where we are, what comes next, and how the
   part it would work on serves the main flow? If not, fix the map before deleting more.

## Hooks that enforce this (claude-config `hooks/`)

- `session_status.py` (SessionStart, also after compaction): injects `STATUS.md` when the repo has one.
- `stop_check.py` (Stop): reminds once when this session committed but did not update `STATUS.md`, when a new
  document is missing from the `AGENTS.md` index, when a living document this session touched is over its cap, and
  when this turn changed decision, spec, architecture, steering or trial files but not the design-rationale document.
- `session_status.py` also says, after a compaction, to record any unrecorded design reasoning from the summary,
  and at startup notes when a project has no design-rationale document.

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

`ARCHITECTURE.md` main flow:
```
Main flow (teacher):
1. Picks topics and difficulty  -> ui/paper-builder  -> calls assembly
2. Gets a draft paper           -> assembly (reads question bank, figure engine)
3. Exports to Word              -> export
Parts not on this flow: none (a part with no step here is unused; wire it in or delete it).
```

`SPEC.md` line:
```
- [todo] Teacher exports a paper to Word. Example: 10 chosen questions -> one .docx with the answers on a separate page.
```

`DECISIONS.md` lines:
```
## Current
- 2026-12-02 L2: build the thinnest end-to-end version first, because the teacher's needs are unclear until he uses it.
## Rejected, do not retry
- 2026-12-03 Keyword matching to mark free-text answers: the prototype missed most paraphrased answers; AI marking instead.
```
