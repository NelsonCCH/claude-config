---
name: "coding-discipline"
description: "Nelson's standing rules for code that will be kept: project and app code, scripts saved for reuse, and scripts he asks for to run his own work - bug fixes, edits, features, refactors, tests, long multi-session work, plus choosing language and tooling, strict type checking, root-cause debugging, when to add, change or retire tests, effort budgets when stuck, and line width. Load before writing, changing, fixing or reviewing such code. Not needed for throwaway helper scripts an agent writes to do its own task."
---

# Coding discipline

For code that will be kept. One-off helper scripts an agent writes for its own task are exempt. How to talk to Nelson,
proportion and "good enough" are in the global `CLAUDE.md` and are not repeated here. Reviewed item by item with Nelson
on 2026-12-02.

**Enforced by hooks, not by memory** (`claude-config/hooks/`, on his PC and in cloud sessions): a commit that deletes
or loosens tests, adds error-silencing comments or changes check settings is sent back until its message explains why;
a session cannot end with leftover processes (the `python.exe` processes of his Wyze project always run: never stop
or report them), stray new files, or edited code and no test run without saying so. When a
hook fires, do what it asks or say plainly why not; never work around it.

## How strict to be

- Scale rigour to the risk of the change. A typo, wording change or config value cannot break behaviour, so it needs
  no reproduction test. Changes that can break behaviour get the steps below.
- Never claim something passes without running it in this turn; say plainly what was not verified.
- When the real environment cannot be reached (production data, a live service), check what can be checked, simulate
  the rest as closely as is reasonable, and state the gap in one line.
- When you skip or adapt a rule here, say which and why in one line. If a rule keeps not fitting, tell Nelson and
  propose changing this skill.

## When stuck: effort follows importance

- Set the budget by what breaks if this stays broken: a cosmetic issue gets a few attempts; a core function whose
  failure stops the product justifies hours.
- When attempts stop making progress, escalate in this order instead of grinding: step back and recheck the
  assumptions; search how others solved it; hand the bare problem and what was tried (not your theory) to a fresh
  subagent, which is not stuck in your line of thought; then stop and report what was tried, the likely cause and the
  options.
- Broken tooling or environment (an install fails, a browser will not start): one fix attempt, then use the next-best
  check and state the gap. When everything is suddenly slow, measure the machine before changing code or budgets.
- Small issues outside the task that are not worth fixing now go into the project's `BACKLOG.md`, one line each (what,
  where, how bad), so they are not lost. It is not loaded automatically; read it when planning the next piece of work.

## Before changing code

- Before removing or rewriting code that looks odd, check its history (`git log -L` / blame): it may be the fix for
  an old bug.
- Touch only what the task needs: no refactors, renames, reformatting or "improvements" outside it, no unrequested
  features, abstractions, configuration or handling for cases that cannot happen. Flag unrelated problems (or log them
  in `BACKLOG.md`); clean up only your own mess.
- Follow the cleanest existing pattern for the job, not the nearest one: agents copy what they see. A workaround that
  appears in several places is worth a lint rule.
- Keep each change small enough to verify and revert on its own.
- At a trust boundary (what an AI, user or plugin may do), list what is allowed, never what is forbidden.
- On Windows, background processes start through one shared helper with `CREATE_NO_WINDOW`, so no console window
  pops up on Nelson's screen. Every tool and test removes its temp folders when it ends, failure included.
- Automated browsers are Playwright's own headless shell, the newest on the disk, never the installed Chrome or Edge
  (each fresh profile costs a failed Windows logon; ten lock his account). When the revision Playwright asks for is
  missing, pass that shell as `executablePath`, as `app/tests/browser.ts` in Project Crochet does; do not switch to
  `channel`. After installing or upgrading Playwright, fetch its revision (about 300 MB; Nelson agreed to this as a
  standing step): `PLAYWRIGHT_SKIP_BROWSER_GC=1 npx playwright install --only-shell chromium` (Python: `python -m
  playwright install ...`); without that variable it may delete the revisions other projects use. Hook: `browser_guard.py`.
- Whatever you start, you end. A command that "was moved to the background" is still running: read what it waits for
  and stop it, or it burns a core and memory all night (2026-12-24: some ten forgotten Pythons, very likely what filled the memory).

## Fixing bugs: root cause, from first principles

Agents fix what they see, because a quick patch turns the check green; the cause keeps producing variants, each gets a
band-aid, and the code becomes a tangle of special cases.
- Reproduce first. Then work out from first principles how the code should behave and why it does not; ask why until
  you reach the decision or data that is wrong.
- Look for siblings: symptoms that share a cause are fixed once, at the cause.
- Patch smells mean you stopped too early: a special case for one input or id, a hard-coded constant, a null check or
  try/catch that hides the problem, a retry, sleep or timeout bump, a loosened assertion, logic copied "just for this
  case". Keep digging, or say why it really is the right fix.
- A stopgap is allowed only when named as one, marked in the code, and the real cause is reported to Nelson.
- Report the cause, not only the fix.

## Tests and checks

Tests are the agent's fast feedback loop and the project's executable spec. Every test names, in one line, the harm it
prevents in business terms ("stops a mark being counted twice").
- **A bug fix starts with a test that fails because of the bug**, written against the cause, not the symptom. Put it
  in the existing test for that rule as a new case where one exists; a new test is the last option.
- **Changed behaviour: change the tests that describe it first.** Order of preference: update the relevant existing
  test, add a case to an existing test, then add a new test. Behaviour that is removed takes its tests with it.
  Search the whole suite for assertions on the old behaviour, not only the tests of the new feature, and update them
  in the same change; otherwise they fail later and look like a new bug.
- **Changing a test changes the spec, so it is allowed but never silent.** Commit it separately from the code change,
  with a `Test-change:` line in the message saying what the test guaranteed and why that is no longer right (the
  requirement changed, or the test was wrong). Never loosen, skip or delete a test just to make the code pass. Tests
  that guard against harm that cannot be repaired (lost data, wrong content reaching users) need Nelson's word first.
- A check that only asserts "no exception" or "right type" does not count; prefer invariants, round-trips or a
  comparison against a simple model.
- **Checks retire too.** A lint rule or test whose behaviour is gone, or which another check fully covers, is deleted
  (with a `Test-change:` line). When a lesson becomes a lint rule or test, delete its entry from any lessons or
  anti-pattern list: the machine now remembers it.
- **Feedback speed is project speed** (Nelson, 2026-12-11). The wall-clock time an agent waits on checks is the main
  cost: a 10-minute check allows 6 tries an hour, a 2-minute one 30. Keep the quality, cut the waiting. In a past
  project the commit gate ran the whole suite, about 11 minutes, and 85% of that was tests that each started a
  process; the suite already had change-based selection, but the gate ignored it.
  - *While working:* only what the change reaches (test impact analysis: `pytest-testmon`, Vitest `--changed`, Jest
    `--findRelatedTests`, the build tool's affected command). Aim: under a minute.
  - *Each commit:* those tests plus a small fast set covering the main flow and any harm that cannot be repaired
    (lost data, wrong content reaching people). Aim: 2-3 minutes. A project's own rules must not raise this to the
    whole suite.
  - *The whole suite at milestones, chosen by risk, not by commit count:* a feature or plan step finished, before
    telling Nelson something is done, before a push, merge or handover, and after any change to shared foundations
    (data schema, configuration, shared fixtures, a module most code depends on). Run it in the background and keep
    working; a failure found there is traced back through the small commits and fixed.
  - *Several agents in parallel clones or worktrees:* only the one that merges runs the whole suite and any full
    rebuild, once per merge. The others run what their change reaches, merge main only when asked, and say in the
    hand-back what they did not run. Put this in their briefs: each agent alone looks reasonable, together they jam the
    machine (2026-12-24: five clones ran one suite at once, each worker got a fifth of a core, and the PC's security
    scanner, whose load follows process starts and opened files, took 9 of 24 cores).
  - *Budgets are soft.* Going over is allowed when a test truly needs the time, never silent: when a run is over its
    aim, list its slowest tests and for each either make it cheaper (share expensive setup, test the logic without
    starting processes, fold examples into one property test, delete what another test already covers) or keep it
    with a one-line reason. Never weaken what a test checks to make it faster.
- **Write each test in the cheapest form that still catches the harm:** a case in an existing test before a new
  test, a unit test before one that starts processes, one property or table test before many hand-written examples.
  Tests are not free; a suite that only grows is the over-building the global rules warn about.
- **Output people read** (reports, exports, rendered pages): keep one output Nelson approved and diff each new run
  against it (golden or approval test); only he approves a change to it. The evidence is the final output compared
  with its source, not an intermediate form: a check must be able to see the defect it is trusted to catch.
- **Hard-coded limits** (ranges, allowed values): first ask whether legitimate inputs break them; where judgment is
  needed, do not fake it with a table.
- **Keep the evidence:** save the full output of long or parallel test runs to a file; trim only when reading it.
- **Existing code without tests:** before changing it, lock its current behaviour with a few characterization tests
  on what users rely on, then change it.
- Performance work: measure before and after, with real numbers.

## Before saying it is done

- Show the command you ran and its summary line, from this turn. Read the whole verdict (every step's line and the
  total), not one tool's line: a run once looked green on pytest's line while another step had failed.
- Before quoting a count, print the population it was taken from (how many rows of which kind, from which file).
- Name a cause only after reading the data the failing step actually saw; until then write "suspected". A cause
  written from what the code meant to do, or from another agent's sentence, has been wrong more than once.
- Anything a person will see or use (a screen, report, export, CLI output): run it and look at the result (screenshot,
  output file). Passing tests do not show that a screen renders correctly.
- Stop every process you started unless Nelson asked to keep it running (then say how to stop it); put scratch files
  in the scratchpad, not the repo.

## Language, typing and layout

- Nelson neither writes nor reads the code: choose the language and tooling that fit the job and that the model
  handles well. Use the strictest checks the language offers (full static typing at its strictest setting, a linter,
  validated data at every boundary). Web front ends, single-file HTML apps included, use TypeScript strict.
- Enforce these with configuration, not reminders: strict compiler settings, lint rules that forbid `any`,
  `@ts-ignore`, blanket `# type: ignore` (for example `@typescript-eslint/no-explicit-any`, `ban-ts-comment`,
  `linterOptions.noInlineConfig`, ruff `PGH003` / `ANN401`), and a formatter. Set them up when a project starts by
  copying `templates/` (Python: merge `pyproject-checks.toml`; TypeScript: `tsconfig.json`, `eslint.config.mjs`,
  `.prettierrc.json`); the `edit_check` hook then type-checks and lints every edited file. For another language, use
  its strictest equivalent and add it to `templates/` and the hook;
  existing projects are not migrated unless Nelson asks.
- Set the formatter's line length to about 120 and let it wrap. Do not break lines by hand with continuation
  characters (`\` in shell or Python, the PowerShell backtick): they break easily and waste time.

## Long work

- Keep durable state in repo files (a plan, a status note), not only in the conversation, so a new session can pick
  it up. Break the work into small steps that each end verified and committed.
- Prototype only where a choice is core or hard to undo and the answer is uncertain; elsewhere take a reasonable
  default and move on.
