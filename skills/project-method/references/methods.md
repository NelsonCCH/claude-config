# Approaches to choose from (layer 2)

A catalogue, not a prescription. Pick per project, and per part of a project: strict where harm is real (data,
content that reaches people), light elsewhere. Before recommending for a project of real size, check whether current
practice for AI-agent development has moved on; add what you learn here.

## Default: spec-driven development

The baseline for Nelson's projects is the spec-driven workflow used by GitHub Spec Kit and Amazon Kiro: project
principles (our `AGENTS.md` "How we work"), then a spec of behaviour (`SPEC.md`), a technical plan
(`ARCHITECTURE.md`), tasks (`STATUS.md`), then code. Behaviour in `SPEC.md` is written as concrete examples, which
become acceptance tests (specification by example; ATDD/BDD). Inside the code, test-first where it helps
(`coding-discipline`). Adapt the baseline per project with the forces below; do not swap it for something exotic
without a reason.

## Decisions most projects need (layer 2 checklist)

Nelson does not know these exist; raise the ones that apply, skip the rest out loud.
- Who the real user is and when they first see something working.
- The riskiest assumptions, and which get a prototype.
- Planning horizon: how far ahead to plan in detail.
- How Nelson reviews each step (demo, sample, screenshot, short decision list in plain sentences).
- Where harm is real (data loss, wrong content to people, money, privacy) and the rigour for those parts only.
- Platform and hosting, and whether something he already built can be reused (his projects index).
- For an app people operate: the UI component kit, and the clickable-prototype loop before the backend (`app-ux`).
- Data: where it lives, what must never be lost, backups.
- Cost: paid APIs, subscriptions, his usage limits.
- How the project is tested and what "done" means for a step.
- Life span and who maintains it after delivery.

## The forces that decide

Ask (or infer from layer 1) these; they pick the approach more than taste does.

| Force | Low | High |
|---|---|---|
| Uncertainty about what the user wants | Plan more up front | Build small and show the user early; plan in short horizons |
| Uncertainty about whether it can be built | Assume and move on | Prototype that question first |
| Cost of being wrong (lost data, wrong content to people, money) | Light checks | Strict checks on that part only |
| Life span | Throwaway: no structure beyond what works | Years: structure, tests that give fast feedback |
| Size (sessions of work) | One conversation, skip layers | Many sessions: status page and decision log from day one |
| Who reviews and how | Nelson sees results | The end user must see something early |

## Planning depth

- **Plan near, sketch far** (rolling-wave planning): detail only the next step or phase; later phases stay one line
  each until their turn. Default for Nelson's projects, because his ideas clarify through use.
- **Decide as late as is safe** (last responsible moment): leave a decision open while keeping it open costs nothing;
  close it when a later step would build on it.
- **Full plan up front:** only when the requirements are fixed and well understood, for example a port of an existing
  tool. Rare for him.

## Ways to start building

- **Thinnest end-to-end version** (walking skeleton / tracer bullet): every part of the path exists in its crudest form,
  and the user can try it. Then thicken the parts that matter. Default for apps.
- **Feature by feature** with a working product after each: when the skeleton already exists.
- **Shape before building** (Shape Up): fix an appetite (how much time this is worth), the rough solution, the rabbit
  holes and the no-gos before any build; good for a large feature in an existing app.

## Prototypes (spikes)

A prototype answers one question that would be expensive to get wrong later. Before starting, write:
1. the question, phrased so the answer is yes / no / partly;
2. how the answer will be judged (pass criteria);
3. the time box; when it runs out, stop and report what was learned.

Code is throwaway and may be sloppy. Do not optimise, harden or polish it: that turns a question into a grind, and
with enough effort almost anything "works", which defeats the purpose. "No" is a successful prototype.

**Which questions earn a prototype:** list the assumptions, rate each by how uncertain it is and how costly it would be
to discover it late. Prototype only the few that are both; write the rest down as assumptions and move on. Not every
feature needs one.

## Scope

- **Story map** (user story mapping): lay out what the user does in order across a typical day or task, put the
  features under each step, then draw a line for the first version. Nelson keeps or drops each line.
- **Not-building list:** written next to scope; a reviewer's or agent's new feature goes onto one list or the other,
  never silently into the plan.

## How Nelson reviews

He does not read code or long documents. He reviews by seeing the thing: a demo, a sample output, a screenshot, a
short list of decisions in plain sentences. Plan every step to end in one of those.
