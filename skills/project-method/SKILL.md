---
name: project-method
description: How to lead Nelson from a vague project idea down to code - a decision tree walked one layer at a time, where the agent says which layer we are on, what it decides, what is still unknown (including decisions he does not know exist), compares approaches and recommends, keeps him out of detail that belongs to a later layer, and stops each layer when it is good enough. Fixes the project's document set (brief, spec, system map, decisions, status, agent guide with a must-read index, frozen records), how an agreed point lands in it, and how documents are kept small (size caps, consolidation, deletion). Use when he starts a new project or a large feature, says "I have an idea", "let's build", "new project", "how should we approach this", "where are we", "what's next"; when a project needs re-planning; when writing a plan, spec or proof-of-concept; when adding, reorganising, cleaning up or deleting project documents; when documents pile up or agents lose the thread, forget decisions or build things that are never used; and when picking up a multi-session project.
---

# Project method: walk the decision tree with Nelson

Nelson starts projects from a blurry idea. He does not know which decisions exist, which come first, or what he needs
to know to make them; he relies on you to guide him. Keep the map of what is decided, choose the next decision, bring
the options and a recommendation, and let him decide only what is his.

This skill fixes **how decisions are made and where they are written**, not one development method. Methods are
chosen per project from `references/methods.md`.

## The tree and what each layer leaves behind

The root is the idea; each layer down is more specific; the leaves are functions in code.

| Layer | Decides | Writes to | Good enough when |
|---|---|---|---|
| 0 Idea | Worth exploring? | nothing yet | Nelson can say who would use it and why |
| 1 Intent | User, problem, what success looks like, non-goals, budget, life span, cost of being wrong, riskiest assumptions | `BRIEF.md` (Chinese, short, full plain sentences); start `docs/design-philosophy-and-rationale.md` with the origin and how the problem was first understood (`design-rationale` skill) | Every line is answered or marked as an assumption |
| 2 Approach | How we work: the method mix, what to prove first, how Nelson reviews, rigour per part (one-way or two-way door) | `AGENTS.md` "How we work" (about 30 lines) | The riskiest assumptions each have a plan: a prototype or "accept and move on" |
| 3 Scope | First version a real user can try; not-building list | `SPEC.md` | Each line is one behaviour in plain words with one or two concrete examples; Nelson kept or dropped every line; for an app people operate, a clickable prototype of the main jobs was walked by an agent and by Nelson (`app-ux` loop), and what that found is in the spec |
| 4 Shape | Platform, data, structure, main tools; the system map: the user's main flow, which part serves which step, how parts connect | `ARCHITECTURE.md` (1-2 pages, read by every agent) | The first version can be built without a new big choice, and every planned part has a place on the main flow |
| 5 Plan | Steps, each ending in something Nelson can see or use | `STATUS.md` | The next three steps are clear; later ones are one line each |
| 6 Build | Code | code and tests; see `coding-discipline` | The spec's examples pass |

Every decision, at any layer, settles where it acts, strongest first: a test, a comment at the spot in the code, an
always-read file, the spec with its "because"; `DECISIONS.md` holds it only until then, and keeps every rejected
option forever. Before proposing an approach, check "Rejected" and say so in the proposal (references
`documents.md` "Decisions"). Research notes,
prototype reports, reviews and evidence are **records**: they go under `docs/frozen-records-do-not-edit/`, are frozen
once written, are never read at session start, and are cited from decisions. Templates, size caps and upkeep rules:
`references/documents.md`.

The planning documents for the first version are done when layers 1-4 are good enough **for the first version only**.
Do not plan later versions in detail; they get one line in `STATUS.md` until their turn.

## At every node

1. **Say where we are:** the layer, what is decided above, what this node decides.
2. **Surface what he does not know to ask.** At layer 2 especially, walk the checklist in `references/methods.md`
   ("Decisions most projects need") and say which apply here.
3. **Get the missing facts the cheapest way:** ask Nelson business questions, research, or a prototype.
4. **Bring two or three options practitioners actually use**, plain pros and cons for this project, and a
   recommendation. When Nelson proposes his own way, say whether a standard way exists and how it compares.
5. **He decides; land it in the same reply,** then say which node comes next and why. Landing means: the decision
   and its reason where it acts (`DECISIONS.md` "Current" until it settles, "Rejected" for a refusal); the living
   document it changes (`BRIEF`, `ARCHITECTURE`, `SPEC`) updated, so a
   direction change reaches every later agent; any work it implies in `STATUS.md` "Next"; the reasoning, options and
   evidence behind it in the design-rationale document (`design-rationale` skill); and the reply ends with
   `已落地於：<files>`. A conclusion left only in the chat, or only in a record nobody reads at start, is lost; the
   receipt line lets Nelson see at a glance when a landing was skipped.

## Keep the boundary

- **Park detail that belongs lower down.** When Nelson (or you) starts on detail a later layer owns, say so in one
  line, note it under "Parked" in `STATUS.md`, and return to the current layer.
- **Push toward action.** Nelson knows he tends to over-plan without executing; when planning stalls, propose the
  smallest thing he can try or see.
- **Stop at good enough.** Each layer has its bar in the table. When the bar is met, say so and move on; another round
  of polish on a planning document is the over-building this skill exists to prevent.
- **Go back up when reality disagrees.** A prototype fails or the user reacts differently: reopen the higher node,
  record the change in `DECISIONS.md`, and say which decisions below it are void.
- **Scale down.** A weekend tool may need only a few lines of `BRIEF.md` and `SPEC.md`; say which layers and files you
  are skipping and why.

## Rules from past projects

- **Approve decisions, never documents.** Nelson cannot review long technical documents; whole-document approval let a
  version switch nobody wanted get built and deleted in a past project. Everything a user will see is a line in `SPEC.md` he
  keeps or drops.
- **Touch reality early.** Real output, real samples and an end-user demo taught more than any document. The end user
  sees something before the first build phase ends.
- **Find the rules nobody states.** Before Nelson signs off `SPEC.md`, show him a few behaviours that satisfy every
  line yet would likely surprise him or the user, and ask once "what would be embarrassing or harmful if it happened
  even once?". Each "no, that's wrong" becomes a line.
- **If Nelson is away,** write the most reasonable reading as assumptions, mark them in `STATUS.md` open questions,
  and keep going rather than stall.
- **Verify foundation data before building on it.** Data the product rests on (an extracted question bank, imported
  records) is checked against its source on a sample (counts, boundaries, pairings) first; unverified data is never
  quoted as fact.
- **A passing suggestion is not a requirement.** When a remark from Nelson, a reviewer or a document enters a spec,
  write its scope with it (optional, reference only, applies to what).
- **A reviewer's new feature is a scope change:** it goes through `SPEC.md` keep-or-drop like any other.
- **Each fact lives in one file.** No duplicates, translated twins or generated ledgers. One past project had three copies of
  its user stories (about 100 KB each) that drifted apart; agents followed whichever copy they opened.
- **Documents must shrink as well as grow.** One past project reached about 400 markdown files (4.7 MB, five times what an
  agent can hold) in two weeks because nothing was ever deleted; agents then lost the main thread, forgot decisions
  and built parts nobody wired in. Keep the closed set, the size caps and the consolidation step in
  `references/documents.md`. Agents rewrite, move and delete documents without asking (git keeps every version);
  Nelson approves decisions, not tidying.
- **Rigour by door type** (one-way and two-way door decisions, Nelson 2026-12-12). At layer 2, sort the parts. A
  one-way door is a part where a mistake cannot be taken back once it happens: lost or corrupted data, wrong content
  reaching people, money, privacy, anything shipped that cannot be recalled. Judge by the consequence, not the code: a
  bug fixed in one commit is still one-way if the wrong page was already printed. One-way parts get the full process
  (spec first, tests and code by separate sessions, red team, gate). Everything else is a two-way door: one session
  writes spec, tests and code, the agent tries it end to end, done. Most of a project is two-way; treating two-way
  doors as one-way is the more common failure and the slower one: one past project ran the full process on every
  step, two weeks, about 1,500 commits, 4,000 tests and a 550-line rules file for an app with one user.
- **Design screens from the user's jobs, prototype them before the backend.** In a past project the backend was sound
  but the screens, built from rule clauses and tests with hand-written widgets, needed over a hundred playtest points,
  two thirds of them generic (no sort, internal names on screen, clipped columns). For any app a person operates, run the
  `app-ux` loop from layer 3 and pick a UI component kit at layer 4.
- **A part is done when the main flow uses it.** Done means wired into the running product and covered by an
  end-to-end test of the user's flow, not "built and unit-tested".
- **Elicitation documents are scaffolding.** Requirement interviews, white papers and early direction papers are
  deleted once digested, after checking that every non-goal, every rejected option with its reason, and every "why"
  is in `BRIEF.md`, `DECISIONS.md` or the design-rationale document; otherwise a later agent re-proposes what Nelson
  already rejected.

## Picking up an existing project

`AGENTS.md` is loaded by the harness and a SessionStart hook injects `STATUS.md`. Read what the must-read index in
`AGENTS.md` lists for your task. If the project lacks these files, build a short `STATUS.md` from git history and the
documents first and show it to Nelson.

A project that already has its own document set and is mid-flight keeps it: follow its `AGENTS.md`, and do not create,
merge or move its documents to match this skill unless Nelson asks. Apply the document set at a natural restart, or
when he asks, following "Migrating a project mid-flight" in `references/documents.md`.

## References

- `references/methods.md`: decisions most projects need, the forces that pick a method, the method catalogue,
  prototypes.
- `references/documents.md`: templates for each file, the must-read index, keeping documents current, and the hooks
  that enforce it.
