---
name: game-dev-with-agents
description: How to build and test a video game with Claude agents for Nelson - what an agent can and cannot judge, code structure and library choices (data-driven, state machines, ECS / XState / Utility AI / Preact / Tailwind thresholds), automated QA (sims, UI layout linter, filmstrips), headless and invisible test runs, bots and detectors, screenshot compare sheets, human playtests, usage and budget pacing, decision logs and handovers. Engine-agnostic (Godot, Unity, Unreal), with notes for each. Use at the start of any game project and whenever planning milestones, writing tests or probes, or deciding how to verify a game change.
---

# Building a game with agents: process and testing know-how

Lessons from a ~6-week game prototype built almost entirely by agents for Nelson (Godot 4.7 + Jolt physics). Most of
it is about the gap between what can be automated and what only a person can judge. Use it as a starting base;
adapt freely to the engine and the game. On any game project, also load `game-design` and `game-asset-pipeline`.

## What an agent can and can't judge

- **Can**: crashes, hangs, script errors, performance, physics probes with numbers (speed kept, stuck time,
  bounces), reachability, resource arithmetic, geometry checks, regressions against an earlier commit.
- **Can't, reliably**: fun, feel, "does it look good / consistent", "does it still feel like the place". Every set of
  assets and the one big redesign that passed all their gates still failed Nelson's eye. A small local vision model
  as a judge was noise; frontier vision models are noisy on game frames too - ask narrow yes/no questions next to a
  reference frame.
- So the loop that worked: **it builds, no errors, looks right in screenshots -> Nelson plays for 5 minutes ->
  fix from his notes.** His 5 minutes beat hours of bot tuning (one overnight run spent ~40% of a usage window
  tuning against bots and still failed his eye).

## Before the first line of game code

- A playable core loop on the real controller within days; content later. Early playtests are about controls,
  camera and collision.
- Decide the art route up front (see the `game-asset-pipeline` skill) and the design approach (the `game-design`
  handbook: start from its `spine.md`; take playtest complaints to its `problems.md`).
- Set up from day one: the invisible test harness, one input-mapping file shared by game, bots and probes, a decision
  log, flags for every new behaviour, and the spend ledger before any paid API call.
- Recreating a reference game you love proves feel but is a trap unless it is the product: give it an exit date.

## Code structure, tech choices and automated QA

Read `references/engineering.md` before the architecture is set. It holds: how to choose a library (demand-driven
cost/benefit from the agent's side; the benefit is mostly guardrails), structure rules (content is data, no
hardcoding, module boundaries, pure deterministic core, explicit state machines for flow), tech options with
when-to-use thresholds (XState, ECS, Utility AI / GOAP, Preact, Tailwind, Phaser, Zod), and automated QA (headless
sims as alarms, UI layout/contrast linter, debug hooks, filmstrips). Items marked `[baseline]` are untested by us:
whoever uses one records the result there.

## Test runs must be invisible and silent

Nelson works on the same PC; a window flashing up or music playing during agent runs is unacceptable.
- Prefer true headless runs: Godot `--headless`; Unity `-batchmode -nographics` (plus `-executeMethod` / `-runTests`);
  Unreal `-nullrhi -unattended -nosplash` (Gauntlet / automation tests).
- Runs that need pixels (screenshots, captures) can't be headless. Moving the window off-screen fails (engines clamp
  it onto a monitor; Godot's `--position` / `--wid` were both tried). What worked: **run on a separate hidden Windows
  desktop** - `scripts/hidden_run.ps1 <exe> args...`; the GPU still renders. Mute audio (Godot `--audio-driver
  Dummy`). stdout isn't visible from there: have the engine write a log file.
- **Test guard**: the game checks its command line for test arguments and quits at once if it's a windowed test run
  not launched through the hidden wrapper (env `AGENT_HIDDEN_RUN=1`). A normal play session is untouched. Every new
  test argument must be added to that guard's list.
- Fixed timestep for repeatable runs (Godot `--fixed-fps 60`) - but it hides frame-time problems: also run a real-
  time perf mode that prints mean / p95 / max frame and physics-step ms.

## Bots, probes and detectors

- **Probes per mechanic** (steering, slopes/steps, wall contact, jumping, perf), each printing numbers and a pass/fail,
  kept as gates and re-run after every physics or controller change. Several fixes regressed something else
  because probes weren't re-run.
- **Bots drive the real input actions**, like a player; a bot that writes physics state directly skips the controls
  and camera, where many real bugs live.
- **Name detectors after what the player suffers** ("what fills the frame", "input held with no progress",
  "seconds with nothing useful in view"), not an internal proxy - a camera check measured "eye inside geometry" and
  reported 0 while the screen was filled by the character.
- **A detector is trusted only after it fires on a re-introduced historical bug and stays quiet on a good run.**
  A bug a human finds that the suite missed is a suite bug first. Beware silent no-ops (a function that did nothing
  for 3 days).
- Numbers first, pixels second, vision model last. Runs are noisy: judge medians and worst cases over several
  seeds, never one run.
- Play whole sessions too (menu -> level -> results -> restart, 30 min) to catch leaks and teardown errors.
- Bisect regressions headlessly against committed history: a probe run per commit found a silent speed halving.

## Showing work to Nelson

- **Side-by-side compare sheets against the previous version**, at the real play camera, before any scorecard.
  Render the "before" from a clean `git archive HEAD` export so work in progress doesn't leak in.
- Asset reviews: turntable / contact sheets in the game's own look, with the untouched generator output beside every
  processed version. Blind tests (ours mixed with reference objects) were the only honest recognisability measure.
- Publish review pages as artifacts so he can open them on any device. Batch his decisions as numbered questions
  at the end of a doc, answered in one go. Write to him in Traditional Chinese; repo stays English.

## Usage and spend pacing

- His Claude usage is a shared 5-hour window plus a weekly limit across all his projects. Default to 1-2 agents at a
  time, Sonnet / medium for engineering, a stronger model for design; stop at milestones. Ten parallel research
  sessions spent a whole window: run them ~3 at a time.
- Scripted tests are cheap; agents reading results are not. For small fixes run as many scripted tests as needed and
  read only summaries; for big changes implement everything, then test once and analyse once.
- Paid APIs: a per-run cap enforced in code, agreed with him in advance for unattended runs; report spend.
- Agents killed by a usage limit leave half-done files: commit after each discrete step.

## Records that kept agents honest

- **Append-only decision log** (`D-01`, `D-02`, ...): the decision, why, what it rules out, the owner's own words. It
  stopped agents re-trying rejected ideas.
- A **postmortem** for every abandoned track within a day: what was tried, why it failed, what's kept, the commit to
  recover it from.
- **Short handover**: current state and the first command to run at the top; archive old sections (one project's
  handover grew to 600 lines of stacked "READ FIRST" blocks).
- Every fix lands next to its probe, with before/after numbers in the decision entry.

## Engine notes (Godot 4.x + Jolt, from experience)

- Jolt `speculative_contact_distance`: raising it to 0.08 for look-ahead made the physics step cost 18-24 ms with
  many small bodies; 0.04 gave ~3 ms. Do look-ahead with an explicit ray instead, and never change a global physics
  setting for one feature without running the perf probe. Filter speculative contacts by their real gap.
- Jolt contact normals already point away from the obstacle; orienting them from the wrong contact point created
  fake ceilings and bounces. Contacts with n.y < -0.5 are ceilings, not walls.
- Rebounds that keep ~95% speed plus the same push loop forever: after a bounce, take a different path (climb/stop).
- Bind looping tweens to their node (`bind_node`); unbound ones outlive the node and flood errors on scene
  teardown. Lambdas capturing a freed object error even when guarded. Reproduce by restarting the scene repeatedly.
- Jolt has a body limit (~10k); budget physics bodies like triangles. Auto mesh LODs made 1.5k-tri props cheap in
  crowds of thousands; 512 px textures looked like 1024 at play size.
- Camera: follow height through a critically damped spring; fade or hide occluders rather than pulling the camera in.
- One scene spanning centimetres to kilometres gets float jitter: split into scale tiers or levels.
