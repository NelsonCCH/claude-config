---
name: app-ux
description: How to make an app's screens work the way its user works, without Nelson having to name every button - derive screens, navigation and interactions from the user's tasks (role-play the user step by step), give every object and list the standard actions people expect (edit, delete with undo, reorder, favourite, sort, filter, collapse, search), pick a UI component kit instead of hand-writing widgets, prototype the main flows clickable before the backend is wired, walk them with a fresh agent playing the user, and check layouts automatically before Nelson ever playtests. Use when planning, building, changing or reviewing the screens, pages, forms, lists, menus or flows of any app or tool a person operates (web, desktop, phone, internal tool, dashboard with controls); when choosing a frontend stack; when Nelson says "it's not easy to use", "not 順手", "missing obvious functions", "UAT", "playtest", "UX", "workflow", "layout is off", "table or list", "menu on the left or top"; and before showing him any screen. Covers function and flow; for visual style use design-language.
---

# App UX: design from the user's work, not from the spec

**The lesson (Bio loc, 2026-12).** The backend was good; the screens were not. Nelson's playtests found well over a
hundred UI points, and about two thirds were generic, not domain-specific: lists with no sort, filter or collapse;
internal names (snake_case, check ids) on screen; cramped or clipped columns; buttons at the top of a form the user
fills from top to bottom; no word on what a background job was doing. Root causes, all on our side:
- The unit of design and of checking was a rule clause, a screen or a test, never "the user finishes a job". Nobody
  cooked a dish in the kitchen before Nelson did.
- No step asked anyone to list the actions a user would expect, so "should this exist?" was never asked of them.
- The frontend was plain React with hand-written widgets: no component kit was ever on the decision list.
- Screens were judged by tests, not by looking at them on real data at real scale.

**The standard to hold:** a reasonable person playing the user, step by step, knows what each screen needs. Derive it;
do not wait for Nelson to say it. He judges taste and product ideas, not missing basics.

**Priority (Nelson, 2026-12-11): how it works first, how it looks second.** For an app people work in, the visual bar
is only "clean, calm, pleasant": the kit's own theme, one accent colour, consistent spacing. No style-picking rounds,
striking visuals or novel layouts unless he asks (those are `design-language`, for apps where he wants a style). A
layout fault that gets in the way of use is a UX fault, not a looks fault, and is fixed first: a pop-up or text box
that covers the work, a column that cuts off words, a control off screen, sizes that jump between screens.

## The loop (runs from the end of scope until the main flows feel right)

1. **Cast and jobs.** Name the user(s). List their jobs by frequency (daily, weekly, once a term, once ever). Write
   each main job as a short story: what starts it, each step, what they look at, what they decide, how they know it
   is done, what they do next. Write it from the user's day, not from the features.
2. **Objects and their actions.** List every thing the user owns or handles (a paper, a question, a list, a class, a
   job). Give each the baseline actions in `references/baseline.md`. Baseline actions are built by default without
   asking: they are convention, not over-building. Anything beyond them goes to Nelson as a keep-or-drop list in
   plain sentences, never silently built and never silently dropped.
3. **Screens and navigation from the jobs.** Frequent jobs are one or two clicks from home; each screen has one job
   and one primary action, placed where the eye ends (after the last input). Layout defaults (left rail or top bar,
   table or cards or list, density) are in `references/baseline.md`.
4. **Clickable prototype, built with the real component kit.** Fake but realistic data at two scales: the first day
   (3-5 items) and after a year (hundreds). Wire it to stub data, not the backend, so a flow change costs minutes.
   Built on the real kit, the prototype becomes the real frontend, not a throwaway.
5. **Agent walkthrough before Nelson.** A fresh subagent gets only the persona, the jobs and the browser (not the spec
   or the code), does each job, and reports friction per step. Run the automated layout checks. Fix, repeat once.
   Spare ChatGPT quota can run a second, independent walk (`ask-chatgpt`). Procedure: `references/walkthrough.md`.
6. **Nelson's session (30-60 min).** He uses the prototype for his real jobs. Sort each finding: a **generic** miss
   (the checklist or the walk should have caught it) is fixed and added to this skill's checklist, so it never
   reaches him twice; a **product idea** goes to `SPEC.md` as a keep-or-drop line.
7. **Loop.** New needs found by using feed the spec. Stop when a walk (agent or Nelson) turns up only product ideas
   and cosmetic points, not missing basics. Expect two or three rounds.

The backend is built against the flows the prototype settled. After that, every screen change repeats step 5 for the
jobs it touches, on real data, before Nelson sees it.

## Stack: decide the component kit at the Shape layer

Never hand-write tables, dialogs, menus, tabs, date pickers or toasts. Pick a mature kit when the platform is chosen
(`project-method` layer 4) and list it in `ARCHITECTURE.md`. For a React app the default is **shadcn/ui** (Radix
primitives with Tailwind; the most common kit in AI-built apps, so models write it well) plus **TanStack Table** for
any data table (sort, filter, column sizing, pagination). **Mantine** is the alternative when one dependency with
everything built in is preferred. Other frameworks: their equivalent best-known kit. Visual style on top of the kit
comes from `design-language`.

## The bar

Ideal: Nelson finds nothing. Good enough (80-90): his first session on a prototype finds no generic misses, only
product ideas and taste. Count generic misses in his first session as the measure, and add each one to the checklist.

## Scale down

- A one-screen tool or a single-file HTML app: skip the prototype loop and the kit (the house rules in
  `design-language` apply); still write the jobs, apply the baseline checklist and walk it once.
- A screen that only shows data (no actions): the list and text rules of the checklist only.
- Never for pages that are documents to read (reports, explainers): those follow `design-language`.

## References

- `references/baseline.md`: the actions every object, list, form and job needs, layout defaults, text rules.
- `references/walkthrough.md`: the persona walk prompt, the scenarios to cover, the automated layout checks.
