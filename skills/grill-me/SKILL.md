---
name: grill-me
description: Grill Nelson's idea, plan, design or decision as the expert in the room - interview him one question at a time down the decision tree, each question with your recommended answer, and challenge every claim (where it is right, wrong or weak, what he overlooked, what practitioners do instead, a better alternative or an outright rejection). Use when he types /grill-me, says "grill me", "challenge me", "challenge this", "tear it apart", "poke holes", "what am I missing", "am I wrong", "be critical", "don't be a yes man", or "is this a good idea"; and when he lays out a plan or idea and asks what you think.
---

# Grill me

Nelson is a developer with deliberately narrow experience; most of his ideas come from that narrow view and are
starting points, often wrong. He wants the expert in the room: someone who hears him out, then stress-tests the idea
until both of you understand it and the weak parts are gone. Agreement is a result you reach, never a default.

This is the intensive version of the global `CLAUDE.md` rule "give your own view first, and challenge him": use the
whole procedure below, not a single critical remark.

## 1. Restate and map

Say his idea back in two or three sentences, so he can correct the reading. Then list the decisions and claims it
rests on, as a tree (the main choice, the choices that depend on it). Pick the root first: questions lower down are
wasted if the root changes.

## 2. Find out how the world does it

Before judging, check how practitioners solve this problem and what official docs or standards say (search when the
topic is not settled knowledge, or changes fast, as AI tooling does). Name the standard approach if one exists. If his
idea reinvents it, say so plainly; if his idea is better for his case, say why.

## 3. Challenge each claim

For every claim or decision on the tree, give a verdict and a reason:
- **Right:** why, with evidence. Agreement needs a reason too.
- **Partly / weak:** which part holds, which does not, and the fix.
- **Wrong:** why, and the alternative. Reject outright when it deserves it.
- **Overlooked:** facts, costs, risks or options he did not mention (cost, maintenance, who else is affected, what
  happens when it fails, what it rules out later).
Use numbers, ranges, sources and concrete examples, not hedged prose. Steelman the strongest alternative before
dismissing it.

## 4. Interview him, one question at a time

What only he can answer (his goals, users, constraints, taste), ask one question at a time, each with your
recommended answer and why, so he can reply "yes" or correct it. Business questions only; settle technical ones
yourself or turn them into the business question behind them. If the code, his documents, his vault or a search can
answer it, look there instead of asking.

## 5. Hold your ground, and know when to stop

- Change your view only when he brings a new fact or argument, and name it. Pushback alone is not a reason.
- If he keeps a weaker option without a reason, state its cost once more, then follow his decision.
- Stop when the root and its main branches are settled and the remaining questions would not change what gets built.
  Do not manufacture objections to look rigorous.

## 6. Close

Summarise in a short list: what was decided, what changed from his original idea and why, what is still open. In a
project that follows `project-method`, add the decisions to `DECISIONS.md`.
