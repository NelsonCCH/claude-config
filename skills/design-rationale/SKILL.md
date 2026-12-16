---
name: design-rationale
description: How to keep a project's Design Philosophy & Rationale document (default `docs/design-philosophy-and-rationale.md`, Chinese, for Nelson and future agents) - the living narrative of why the product is built the way it is - the problem as first stated and as later understood, principles and their conflicts, options weighed and rejected, experiments and what they overturned, AI steering and the cases behind each rule, how success is measured, limits and open questions - and how to consult it before changing a design. Use after a substantive design discussion, brainstorm, challenge or steer from Nelson; when a decision is adopted, rejected, reversed or deferred; when an experiment, benchmark or prototype finishes or overturns an assumption; at a milestone, handoff or before context runs out with unrecorded reasoning; when starting the document in a new project or reconstructing it for an existing one; and before proposing a design change, re-proposing a rejected option, removing a constraint that looks redundant, changing prompts, thresholds, guardrails or evaluation criteria, or explaining the project to users or management. Also when Nelson asks "why did we do X", "write down this discussion", "記錄低", "設計理念", "rationale".
---

# Design Philosophy & Rationale: keep the thinking, not only the verdict

Specs, architecture and decision logs keep **what** was decided. The thinking that produced it (the question Nelson
asked, the example that made it click, the option that looked right and failed, the evidence that changed our mind)
lives in the chat and is lost at the next compaction or session. This document is where it goes. If the whole
implementation were rewritten, this is the intellectual capital that survives.

## The test for what goes in

> Six months from now, would knowing this discussion, example or reason help Nelson or another agent make a better
> judgement, or avoid repeating a mistake?

Yes: it goes in, even if no code changed. No: leave it out. Routine bug fixes, formatting, and steps that only
repeat a known pattern do not qualify. A discussion that ended undecided still qualifies; record it as undecided.

## Its place among the project's documents

| Document | Holds | Relation to the rationale document |
|---|---|---|
| `SPEC.md`, `ARCHITECTURE.md` | What the product does and how it is built, now | Authoritative. The rationale explains why and links to them; it never restates a spec line as its own fact |
| `DECISIONS.md` | One line per decision and per rejected option | The verdict. The rationale holds the story behind the line; the line may link to the section |
| Trial and test records | Criteria, inputs, verdicts | The evidence. The rationale cites them and says what they did and did not prove |
| Lessons log | Process mistakes, for the end-of-project review | Separate: how we worked. The rationale is about the product and its design |
| Steering, prompts | Instructions the model reads | The rationale keeps the case that prompted each important rule |
| Chat | Everything, briefly | The source that is lost; the rationale is where it is saved |

When the rationale and an authoritative document disagree, the authoritative one wins and the rationale is fixed.
The rationale never becomes a second source of truth for status, scope or results.

## When to write (do it while the conclusion is fresh, not at session end)

Assess, unasked, after any of these:
- a brainstorm or design discussion that reached a view, or Nelson states a new principle or preference;
- Nelson challenges a design, a test or a conclusion with substance, or the agent's challenge changes his view;
- a decision is adopted, rejected, changed, reversed or deferred (the same moment it lands in `DECISIONS.md`);
- an experiment, benchmark, prototype or exploration finishes, especially one that overturns an assumption;
- a major failure mode or root cause is found, or a problem is solved after several failed attempts;
- direction, success definition or evaluation criteria change; a milestone or work package ends;
- before a handoff, or when a long session nears compaction with reasoning not yet recorded.

Write it in the same turn the point settles. Auto-compaction can fire mid-turn and no hook can stop it to write, so
"at the end of the session" is too late. The session that held the discussion writes it; build subagents report
evidence and the main session folds it in. No approval gate: agents edit the document directly (git keeps history).
After writing, mention it in one line of the reply (`已記入設計理念：§<n> <title>`), so Nelson sees it happened and can
correct it.

## When to consult it

Read the relevant section before: proposing a design or architecture change; re-proposing an option (also check
`DECISIONS.md` "Rejected"); removing a constraint, check or guardrail that looks unnecessary; changing prompts,
steering, thresholds or evaluation criteria; taking over an unfamiliar part; explaining the project to anyone; a
retrospective or planning round. Do **not** read the whole file at session start.

How: list the headings first (`grep -n '^##' docs/design-philosophy-and-rationale.md`), then read only the sections
that match the work. When new evidence says an earlier reason no longer holds, say so plainly: the original reason,
what changed, and why to reconsider. Past decisions are reasoning to weigh, not doctrine.

## How to write it

Full editorial standards, labels and examples: `references/writing-guide.md`. The essentials:
- **Organise by question and theme, not by date.** Headings are questions a reader would ask ("Why do the two
  failure types cost different amounts?"). A short dated timeline in an appendix is fine; a changelog body is not.
- **Each important decision carries seven elements, told as a narrative**, not seven headings: the problem, the
  initial assumption, the alternatives, the trade-offs, the decision and why, the evidence, and the remaining
  uncertainty with what would make us reconsider.
- **Keep what gets lost first:** Nelson's own questions, examples and analogies; pushback in both directions;
  assumptions we held and dropped; designs that looked right and failed; surprising findings; rejected options that
  were seriously considered.
- **Label the status of every claim**: result, approved decision, design intent, discussion example, retrospective
  reading, speculation, unverified. A suggestion from a discussion is never written as approved.
- **Update in place.** Fold new material into the section that owns the question; when a decision is replaced, keep
  the old reasoning and add what changed and why. Never delete history to make the story tidy.
- **Cite sources** at the end of each section (relative links to trials, decisions, specs, commits). If the reason
  for an old decision is unknown, write "unknown" or "inferred afterwards"; never invent a discussion or evidence.
- Chinese written register, technical terms in English, concrete examples, tables and comparisons. Completeness of
  thinking beats brevity: this is the master copy; shorter versions for other readers are cut from it later.
- No secrets, credentials, or private data the project does not need.

## Starting or reconstructing the document

- **New project:** create it from `references/template.md` at layer 1 of `project-method` (when `BRIEF.md` is
  written), with the origin and problem sections, and grow it as decisions are made.
- **Existing project without one:** follow `references/reconstruction.md` (mine every record, git history, steering
  and available transcripts; state the gaps). Propose it to Nelson first if the project is mid-flight and busy.
- **Project that already has one:** keep its structure and voice. Never rewrite it to fit the template.

Add the document to the project's `AGENTS.md` must-read index ("Read when" tier, not "Always") in the same commit:
`- docs/design-philosophy-and-rationale.md: why the product is built this way (Chinese). List its headings and read
the sections that match before proposing a design change, re-proposing a rejected option, removing a constraint, or
changing prompts, thresholds or evaluation criteria. Update it, unasked, when a design discussion, decision or
experiment settles (design-rationale skill).`

## Scale down

A weekend tool or a one-session script needs none. A small project with a handful of decisions may keep five or six
sections and skip the parts that do not apply (no AI section in a non-AI project, no evaluation section if nothing is
measured). The document has no size cap, because it is never read whole; keep it navigable instead (numbered
sections, question headings, anchors, a reading-route table at the top once it passes about ten sections).

## References

- `references/template.md`: skeleton with the eight parts (A to H) and what each holds.
- `references/writing-guide.md`: editorial standards, status labels, the seven-element narrative with a worked
  generic example, what to keep from discussions, how to update without losing history.
- `references/reconstruction.md`: building a first draft for a project that has run for a while.
