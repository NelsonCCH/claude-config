# Engineering a game for agents: structure, tech choices, automated QA

Code-side know-how for games built by agents. Nelson does not write or read the code; he sets direction at the start
and judges looks, feel, fun and balance at the end. Everything between is the agents' job, so the code base must
steer agents (guardrails) and check itself (automated QA).

Evidence tags on each item: `[proven: <project>]` = used and kept on a real project; `[rule: <project>]` = Nelson's
standing rule from that project; `[baseline]` = from a community best-practice summary (2026 "2D strategy / RPG
AI-assisted dev" reference doc), **not yet tried by us**. When a `[baseline]` item is used, record how it went here:
promote it to `[proven]`, add caveats, or move it to "Tried and dropped".

## 1. How to choose a library or framework

Demand-driven cost/benefit with the human factor removed (Nelson, 2026-11-12). Agents don't mind boilerplate or
learning curves, and nobody reads the code for pleasure.

- **Benefit = guardrails.** A framework is squared paper and a fixed set of pens; no framework is a blank page the
  agent free-draws on past the edges. Count: bug classes it removes, boundaries it enforces, checks or diagrams it
  gives (to the agent or to Nelson).
- **Cost = AI-side**: tokens and project weight; API churn between major versions (models mix old and new syntax);
  hidden implicit behaviour that breaks determinism or headless tests; unmaintained packages; conflict with Nelson's
  taste rules.
- Clear gain at modest cost: adopt. Slight gain on top of an already long dependency list: skip. Never adopt a tool
  to have used it. Write the reason and the cost into the project's decision log either way.
- Mitigate version churn: pin the major version, keep a short local doc of the API in the repo, let strict
  TypeScript reject the wrong syntax.
- Exception: Nelson's single-file offline HTML apps stay vanilla JS + CSS (no build step, works offline).

## 2. Structure rules

- **Content is data, no hardcoding** `[rule: Dragon Force 2]` - Nelson: "less hardcoding, if there are something worth
  putting into some config files, do that too to keep us flexible and agile". Units, stats, counters, items, maps,
  scripts in `data/*.json`; tuning and feature flags in `config/*.json`; every file validated at load (Zod). Core
  logic never branches on a specific entity name; a check script fails the build if a data id appears as a literal
  in core code. Magic numbers only when part of an original formula, with a comment to the source. UI: no hardcoded
  pixel coordinates; colours and type sizes come from design tokens (CSS custom properties) `[baseline]`.
- **One module per game system, enforced import directions** `[rule: Dragon Force 2]`: `view -> core`, `sim -> core`,
  never core -> view; each module exposes one `index.ts`; a lint rule enforces it. Systems talk through game state
  and typed events. Small files (~400 lines / ~60-line functions as split signals). This solves the same problem ECS
  is often sold for (an agent changing a base class and breaking everything), without requiring ECS.
- **Pure core**: no DOM, no clock, no `Math.random`, no I/O in game logic, so it runs headless in Node.
- **Deterministic and replayable** `[rule: Dragon Force 2]` + `[baseline]`: one seedable PRNG passed in; every run
  takes `?seed=N` (URL) or `--seed N` (CLI) and logs it; a reported bug becomes a replay file (seed + inputs) that a
  generic test replays. Outcomes must not depend on frame or message order `[proven: chakei]` (a WebKit frame-order
  combo bug).
- **Explicit flow, no scattered booleans** `[baseline]`, aimed at a problem we have hit `[proven: chakei]`: game
  modes, turn and battle phases, dialogue / cutscene sequences and UI flows are state machines whose transitions fire
  only on explicit events ("animation finished", "dialog closed"). No `isAttacking` flags and no `setTimeout` chains
  driving flow. Core logic never waits on the view: the core advances by ticks and emits events; the view queues
  presentation.

## 3. Tech options with when-to-use thresholds

| Tool | Use when | Skip when | Costs to manage |
| --- | --- | --- | --- |
| **XState v5** (state machines) `[baseline]` | Any game with modes, phases, scripted sequences or multi-step UI flows; i.e. nearly every game. Gives a diagram Nelson can review (Stately visualiser) and generated test paths through every transition (`@xstate/graph`) | A one-screen toy | v4/v5 syntax mix-ups (pin v5, keep API notes in repo); keep timers on the game tick, not the wall clock, so runs stay replayable |
| **ECS** (Miniplex: object-based, good TS types; bitECS: typed numeric arrays, fastest) `[baseline]` | Many entity kinds whose abilities combine or change at runtime (status effects, affixes, unit skills), or hundreds-thousands of units per frame. Fits "content is data": an entity is a bag of components defined in JSON | Few fixed entity kinds, menu-driven or turn-based games, strong hierarchies (general -> troops -> army are awkward in ECS). Not needed just for modularity (section 2 already gives that) | System order becomes an implicit sequence: keep an explicit system-order list with a test. Iteration order must be fixed (sort by id) when results must be reproducible or match an original game's RNG call order. Check maintenance status before choosing |
| **Utility AI** (scored considerations x response curves) `[baseline]` | Tactical and strategic decisions in new games or new modes. Curves and weights live in JSON; log every decision's scores so an agent can debug "why did it do that" | Remakes that must reproduce the original AI (keep the original AI; add utility AI as a separate module behind a config switch) | Tuning curves needs sims plus Nelson's playtest; don't auto-tune on bot win rates (section 4) |
| **GOAP / HTN** planners `[baseline]` | Multi-step goals ("gather troops -> march -> siege") that utility scoring handles badly | Single-step choices | Heavier; add only when utility AI visibly fails. The often-cited `yuka` library looked unmaintained in 2026; verify before using |
| **Preact (or React) for UI** `[baseline]` | Menu-heavy games (lists, forms, dialogs, inventories): UI is rendered from state, so "data changed, screen didn't" bugs disappear | Games with a few HUD numbers | Boundary: UI reads state and sends commands, never mutates core state |
| **Tailwind v4** `[baseline]` | Any game or app with a build step and a DOM UI. Removes the class-collision and rule-order traps we hit in big hand-written stylesheets `[proven: single-file apps]`; a lint rule banning arbitrary values (`w-[123px]`) enforces "no hardcoded pixels"; v4 tokens are CSS variables, so the house multi-scheme colour switcher still works | Single-file offline apps (house style) | Build step (esbuild / Vite) |
| **Phaser / PixiJS** for the game world `[proven: chakei uses its own canvas; Dragon Force 2 plans Phaser greybox]` | 2D world rendering: maps, sprites, effects | UI (that goes in the DOM, so it can be measured; section 4) | Headless Chromium screenshots of WebGL can come back blank without `preserveDrawingBuffer` or a rAF loop: add a blank-canvas gate |
| **Zod + JSON/YAML** `[rule: Dragon Force 2]` | Always: every data, config, save and replay file | - | - |

## 4. Automated QA: everything that does not need human taste

Nelson judges looks, feel, fun and balance. Everything else should be caught before he sees a build.

- **Headless sims in Node** (Vitest) `[proven: chakei, Dragon Force 2 plan]`: thousands of battles or turns in
  seconds; reports of win rates and damage shares. Use them as **alarms** (an outlier unit, a dominant strategy, a
  stalemate), not as an auto-tuner: bots don't play like people, and one overnight bot-tuning run on Kukumari spent
  ~40% of a usage window and still failed Nelson's eye `[proven: Kukumari]`. Remakes must keep the original numbers.
- **UI layout and contrast linter** `[baseline]`: in Playwright, read `getBoundingClientRect()` and computed styles of
  every visible UI element and assert: text box inside its container (overflow), minimum padding to the container
  edge, no unintended overlap between same-layer elements, WCAG contrast >= 4.5:1. Measure contrast against the
  **worst** background pixel under the text, not the average, and in **every** colour scheme
  (`design-language/references/verification.md`). Run it on every state the debug hooks can reach.
- **Debug hooks** `[proven: chakei test-surface]` + `[baseline]`: a test-only global (e.g.
  `window.__GAME_DEBUG__.loadState(...)`, `.setSeed()`, `.step(n)`) so tests jump straight to a battle turn or story
  node instead of clicking through. Guard it so a normal player build doesn't expose it.
- **Debug overlay for screenshots** `[baseline]`: before a shot, outline containers red, text boxes green, the screen
  centre dashed, so a reviewer (agent or VLM) sees alignment and proportion.
- **Filmstrips for motion** `[baseline]`: for skills, effects and transitions, capture every 0.25 s for 2 s and tile
  into one timestamped 4x2 sheet; catches flicker, stalls and offset effects that single shots miss.
- Order of trust: numbers first, pixels second, vision model last; ask a VLM narrow yes/no questions next to a
  reference frame (see SKILL.md). Use free local models for per-item loops, not Claude calls.
- What automation does not replace: Nelson's playtest for looks, feel, fun and balance. While the game is still being
  shaped by his playtests, run only fast tests per change and ship to him; full suites after he approves the play.

## 5. Living documents

- `ARCHITECTURE.md` `[baseline]`: state-machine diagrams, system order, event contracts; agents read it before coding
  and update it with any structural change.
- Lessons: when QA or Nelson finds a bug, first turn it into a check (a test, a lint rule, a detector); write prose
  only where no check is possible. Prose lists grow and get ignored. Global lessons go into these skills, not only
  into the project.
- Decision log, handover and postmortems: see SKILL.md "Records that kept agents honest".

## Tried and dropped

- (none yet from this file)
