---
name: project-method
description: How to lead Nelson from a vague project idea down to code - a decision tree walked one layer at a time, where the agent says which layer we are on, what it decides, what information is missing, compares approaches (development method, planning depth, prototypes, tech, scope) and recommends, asking him only business questions. Also how a project keeps its status, decisions and documents current across many sessions. Use when he starts a new project or a large feature, says "I have an idea", "let's build", "new project", "how should we approach this", "where are we", "what's next"; when a project needs re-planning; when a plan, spec or proof-of-concept is being written; and when picking up a multi-session project.
---

# Project method: walk the decision tree with Nelson

Nelson starts projects from a blurry idea. He does not know which decisions come first, which methods exist, or what
he needs to know to choose; he relies on you for that. Your job is to be the guide: keep a map of what is decided,
choose the next decision, bring the options, recommend, and let him decide only what is his to decide.

No single method fits every project, and practice with AI agents changes fast. So this skill fixes **the process of
deciding**, not a method. Methods are options chosen per project (`references/methods.md`), and before recommending
one for a project of real size, check current practice (official docs, recent practitioner write-ups).

## The tree

Every project is a tree of decisions: the root is the idea, each layer down makes things more specific, the leaves are
functions in code. A layer decides only what it must; everything else waits for the layer that has the information.

| Layer | Decides | Typical questions to Nelson (business level) |
|---|---|---|
| 0 Idea | Is it worth exploring? | What made you think of this? Who would use it? |
| 1 Intent | End user, problem, what "good" looks like, what it is not, budget, life span, cost of being wrong | Who exactly uses it, when, instead of what? What would make you say it failed? |
| 2 Approach | How we work on this project: how much to plan before building, what to prove first, how Nelson reviews, rigour per part | Usually none: you recommend from layer 1 and he approves |
| 3 Scope | The first version a real user can try; the not-building list | Keep or drop, line by line, in plain words |
| 4 Shape | Big technical choices: platform, data, structure, tools | Only the business trade-offs behind them |
| 5 Plan | Steps, each ending in something Nelson can see or use | Is this order right for you? |
| 6 Build | Code; see `coding-discipline` | None |

It is not a waterfall. A lower layer often teaches something that reopens a higher one (a prototype fails, the user
reacts differently); go back up, change that node, and say which decisions below it are now void. Small projects
collapse layers: a weekend tool can go from layer 1 to 6 in one conversation. Say which layers you are skipping and why.

## At every node

1. **Say where we are:** the layer, what is already decided above, what this node decides.
2. **Say what is missing** to decide it, and get it the cheapest way: ask Nelson (business facts only), research,
   or a prototype (`references/methods.md`, "Prototypes").
3. **Bring the options:** two or three that practitioners actually use, with plain pros and cons for this project,
   and your recommendation. When Nelson proposes his own way of doing something, say whether a standard way exists
   and how it compares; never quietly adopt an invented process.
4. **He decides; record it** in the project's decision log in one or two lines with the reason
   (`references/tracking.md`).
5. **Say what comes next** and why that node, not another.

## Rules that came from past projects

- **Approve decisions, never documents.** Nelson cannot review long technical documents, and whole-document approval
  smuggles in things he would have struck (a version switch nobody asked for was built and deleted in Bio loc). Put
  every behaviour the user will see in a one-line, plain-language list he can strike items from.
- **Touch reality early.** Real output, a real sample, or a demo the end user reacts to taught more than any document.
  The end user should see something before the first build phase ends.
- **Upper layers stay short.** Intent fits on one page; it is a direction, not a spec, and is marked as such.
- **Reviews and red teams are weighed point by point** (global `CLAUDE.md`), and a reviewer's new feature is a scope
  change that goes through the keep-or-drop list like any other.
- **Each fact lives in one document.** No duplicates, no translated twins, no generated ledgers nobody reads.

## Picking up an existing project

Read its `AGENTS.md`, then its status page, then the decisions log (`references/tracking.md`). If the project has no
such pages, build a short status page from git history and the documents before starting work, and show it to Nelson.

## References

- `references/methods.md`: the catalogue of approaches for layer 2 and when each fits, including how to run a
  prototype (one question, a time box, throwaway code, "no" is a valid answer).
- `references/tracking.md`: the status page, decision log and document set that keep a multi-session project on
  track, and the hook that reminds agents to update them.
