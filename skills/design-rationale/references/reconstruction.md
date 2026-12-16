# Reconstructing the document for a project that has run for a while

The goal is not a summary of the other documents. It is to dig out reasoning that already exists in the project's
records but was never connected: why each turn was taken, what was tried first, what the evidence overturned.

## 1. Inventory the sources (a subagent can do the reading)

Read, roughly in this order, and note for each decision or turning point where its reason is recorded:
- `BRIEF.md`, `ARCHITECTURE.md`, `SPEC.md` (the "because" lines), `DECISIONS.md` (especially "Rejected").
- Early material: interviews, prototypes, brainstorm pages, handoff notes, direction papers.
- Trial and test records: criteria written before the run, verdicts, recounts, stopped experiments.
- Reviews and red-team reports, and which of their points were adopted or refused.
- Lessons logs, handoffs, and frozen records cited by decisions.
- Steering files, prompts and guardrails: each rule's comment or the commit that added it often names the case.
- Git history: `git log --format='%h %ad %s' --date=short`, then read the bodies of commits whose subject mentions
  a decision, a revert, a fix round or a stop. Reverts and "stop" commits are turning points.
- Code comments that explain a refusal ("not X here, because ...").
- Conversation history if available (exported transcripts, `search_session_transcripts`, project memory). If not
  available, say so in the front matter.

For a large project, split the reading across a few subagents by source type, each returning: turning point, date,
reason as recorded, link, and whether the reason is stated or only implied.

## 2. Find the questions, then write

1. List the questions the project actually wrestled with (where the plan changed, where two options were weighed,
   where a test failed, where Nelson pushed back). These become section titles.
2. Group them into the parts of `template.md` that fit; drop parts that do not apply.
3. Write each section as a seven-element narrative from the sources, labelling each claim's status. Where the
   records give a verdict but no reason, write the verdict and mark the reason "unknown" or "inferred afterwards"
   with what the inference rests on.
4. Add the source line to every section.
5. Front matter: which commit and which sources the draft rests on, which sources were missing (e.g. "chat history
   before <date> not available"), and that nothing was re-run.

## 3. Check before handing over

- Spot-check five numbers and five "why" claims against their linked source.
- Nothing labelled approved that Nelson did not approve; nothing a document proposed presented as built.
- No private data from outside the project, no secrets.
- Then tell Nelson in a few lines what the draft covers, the biggest gaps, and the two or three questions only he
  can answer (often: "why did you first want X?"). His answers go into the relevant sections.

## Cost guide

A project of a few weeks with a dozen records: one session, a few subagent reads. A long project with hundreds of
records: agree the scope with Nelson first (which parts matter most), and draft those; the rest can grow later
through normal upkeep.
