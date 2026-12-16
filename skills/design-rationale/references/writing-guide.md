# Writing guide

The reference quality bar is a document that a product owner can study to understand his own product deeply, that
a new agent can use to avoid re-litigating settled questions, and from which a presentation or white paper can be
cut without new research. Depth of thinking beats brevity; clarity beats both.

## Status labels

Every claim has a status the reader can tell at a glance. Define the labels once in the front matter and use them
in bold at the start of a paragraph or in a table column.

| Label (Chinese in the document) | Means | Never confuse with |
|---|---|---|
| 試驗結果 / 實測 | What a recorded run produced, with its conditions | A general claim about the product |
| 已批准決策 | Nelson agreed, and it is in the authoritative documents | A suggestion made in discussion |
| 設計意圖 | What a part is meant to do; may not be built or proven | A working feature |
| 討論例子 / 合成案例 | Constructed to explain a trade-off or to test; not evidence | A real case |
| 回顧判斷 / 事後推斷 | Our reading afterwards; the original reason was not recorded | The reason at the time |
| 推測 / 建議 | Plausible, not checked | A finding |
| 待驗證 | An assumption the project rests on that nothing has tested yet | A known fact |
| 未知 | We do not know, and say so | Silence |

Write dates as absolute dates and say which stage a decision belongs to (prototype, pilot, full).

## The seven elements, as a narrative

For each decision or design question worth recording, the reader should be able to recover: (1) the problem we
met, (2) what we first assumed, (3) the alternatives, (4) what each would gain and cost, (5) what we chose and why,
(6) the evidence, (7) what is still uncertain and what would make us reconsider. Write them as connected prose and
tables; add headings only when a section is long.

Generic worked example (a quiz-marking app; the shape, not the content, is the point):

> **Why not mark free-text answers by keyword?** The first prototype matched each answer against a list of
> keywords per question, because it was cheap, explainable and needed no AI (initial assumption: students who
> understand will use the textbook's words). Two alternatives were on the table: keyword lists with synonyms, or a
> model that reads the answer against a marking scheme. On 40 real answers the keyword version accepted 9 of 17
> correct paraphrased answers and accepted 3 wrong answers that happened to contain the words (試驗結果, link).
> Synonym lists fixed the first count only by growing per question, which the teacher would have to maintain. We
> chose model marking with the scheme's own sentence quoted beside each mark, so the teacher can overrule it in one
> click (已批准決策, date). The cost: each paper now needs a model call, and marks can vary between runs, which is
> why every mark carries its quote. **Still open:** whether teachers trust the quote enough to stop re-marking; a
> month of real use where teachers overrule more than one mark in ten would reopen the question.

## What to keep from discussions (it is lost first)

- Nelson's concrete questions, in his words or a faithful paraphrase, especially the one that reframed the problem.
- His examples, analogies and thought experiments, and what each was meant to show and where it stops working
  (an analogy's limit is part of the lesson).
- His pushback on the agent's proposals, and the agent's reasonable pushback on his ideas; how the view converged.
- Assumptions we believed and later found wrong, and the observation that broke them.
- Designs that looked right and failed in testing; features that passed every unit test yet never fired on real
  data; scores that rose for reasons other than the change being credited.
- Surprising findings, and errors in how we measured (a counting bug is a finding too).
- Rejected options that were seriously considered, with the reason, so nobody proposes them again blind.

Do not paste the chat. Rewrite it into prose that stands alone for a reader who never saw the conversation. The
agent's private reasoning is not recorded; the arguments, evidence and positions that were put forward are.

## Patterns that worked

- **A question as the section title**, answered in the first bold sentence.
- **A small constructed table** to make a trade-off concrete (e.g. four systems with recall and noise side by side),
  labelled as a discussion example.
- **Follow one case through the whole pipeline**, station by station: what happens, and what can still go wrong
  here even if the previous station worked.
- **Same input, two versions**: show what the old and new design produce from identical input.
- **"What it answers / what it leaves open"** next to every headline number; name its numerator and denominator.
- **Principle | choice | cost we accept**, so readers can challenge a trade-off.
- **Rule | the case that prompted it | what to ask instead**, for AI steering, so a later model upgrade can test
  whether the rule is still needed.
- **Responsibility tracing**: for a failure, ask step by step where it could have been lost (source, intake,
  knowledge, matching, judgement, ranking, the reader) before assigning blame.
- **End with the open question** that only users or new evidence can answer.

## Updating without losing history

- Find the section that owns the question (grep headings) and integrate; do not append a dated note at the bottom.
- When a decision is reversed, keep the earlier reasoning and its evidence, then add what changed, when, and why;
  a reader must be able to see that the first choice was reasonable at the time.
- When a result is corrected (a scoring error, a recount), show both numbers and keep the correction separate from
  product improvements.
- Merge repeated explanations into one place and link to it.
- Keep the version line in the front matter current (draft number, date, the commit the facts were checked against).
- An unresolved but important discussion goes to the "still under discussion" appendix with each side's reasoning
  and what would decide it; it moves into the body when decided.

## Plain words, no internal codes

Write trial, work-package and spec-line codes (V1b, P3, SPEC C9) as plain names in the prose, tables and link
texts: the reader must not need a lookup table to follow the story (Nelson, 2026-12-16, after a draft used them
throughout). Keep the codes where agents need them: in file names and link targets, and in an agent-facing map
(for example `docs/trials/INDEX.md`: code, the plain name used in Chinese documents, what it tested, record). Use the
same plain name every time so the map stays one-to-one.

## Attributions to Nelson

A sentence that says Nelson asked, proposed or preferred something carries the date and, where it exists, the
record. A first draft written from one conversation tends to make older ideas look new ("in this review Nelson
said...") and to lose the recorded reason (a constraint taken for budget reasons retold as a research choice). Before
handing over a draft, have a subagent check every attribution against the project's records and fix what is only
partly supported.

## Do not

- Do not invent discussions, reasons, evidence or experiments. Unknown reasons are marked unknown or inferred.
- Do not present an early document's plan as a feature that shipped, or a reason found today as the reason then.
- Do not let the rationale state current status, scope or scores as its own facts: link to the authoritative file.
- Do not record credentials, secrets or unnecessary personal or confidential data.
- Do not shorten the master copy for a hurried reader; cut a separate version for them instead.
