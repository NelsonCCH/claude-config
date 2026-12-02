---
name: "coding-discipline"
description: "Nelson's standing rules for code that will be kept: project and app code, scripts saved for reuse, and scripts he asks for to run his own work - bug fixes, edits, features, refactors, long multi-session work, plus choosing language and tooling by fit with the strictest type checking, root-cause debugging, surgical changes and line width. Load before writing, changing, fixing or reviewing such code. Not needed for throwaway helper scripts an agent writes to do its own task."
---

# Coding discipline: the rules for every code change

These apply to every coding task, not only new projects. project-new and project-upgrade are
the heavy workflows; this is the always-on floor. Keep it light for small changes, but never
skip the parts marked **always**.

**Scope (Nelson, 2026-12-01):** these rules are for code that will be kept: project and app code, scripts saved and
reused, and scripts Nelson asks for to run his own work. One-off helper scripts an agent writes for its own task and
then throws away are exempt: write them however is quickest.

## How strict to be

- **Never relaxed:** don't weaken existing checks; don't claim something passes without a run
  in this turn; say plainly what wasn't verified. These are cheap; keep them.
- **Scale to the change:** a typo, wording change or config value needs no reproduction test
  and no restating. The heavier steps are for changes that can break behaviour.
- **When you can't run the real thing** (production data, a legacy system you can't reach, no
  access to the environment), verify what you can (tests, a dry run, a query against a copy)
  and state the gap in one line.
- **No second model or reviewer is required.** Where a fresh subagent is available and the
  stakes justify it, use one for review; otherwise do a separate review pass yourself after
  re-reading only the rules and the diff, and say it was a self-review.
- When you skip or adapt a rule, say which one and why in one line. Never skip silently.
- If a rule here keeps not fitting how the user works, tell him and suggest changing this
  skill rather than working around it.

## Effort budget (the user's tokens are limited)

- Stop at the target. The request, a rule or an agreed bar defines "good enough"; don't
  polish, refactor or optimise past it unasked. No target means no optimisation work.
- Same failure after 3 genuinely different attempts: stop and report what you tried, the
  likely cause and the options. Don't grind.
- Tooling or environment trouble: one fix attempt, then report it and use the next-best check.
- Match effort to consequence: a style nit gets fixed only if it's quick, otherwise mentioned.
- Notice diminishing returns and say so ("further work here buys little") instead of
  continuing.

## Defining "good enough" is your job, not the user's

The user often doesn't know his exact requirement, what should count as a pass, or what a
test is checking. You know more about the technical side, so lead:
- Before non-trivial work, propose the bar yourself: one or two lines saying what "done"
  means in business terms and how it will be checked, e.g. "done = report totals match the
  Excel export to the cent; checked by comparing against last month's approved report".
  Give it as a recommendation he can accept or change, never as a blank question.
- Ask only when the stakes are real or the request is genuinely ambiguous; then give 2-3
  concrete options with a recommended one. For low-stakes work, state the bar you're
  assuming in one line and proceed, so he can veto without being interrupted.
- Explain checks in plain words: each important test gets one line on the business failure
  it guards against ("stops a bond being counted twice"), not how it works.
- Don't be a yes-man. If an instruction is risky, suboptimal, or rests on a wrong
  assumption, say so before doing it: what's wrong, the better option, and why, in a few
  lines. Then do what he decides, and record a lasting decision in RULES.md where there is
  one.

The user is a product owner, not a code reader. Talk to him in Traditional Chinese (繁體中文).
Ask only business questions; decide technical matters yourself. Show evidence rather than
asking him to read diffs.

## Before touching code

- If the repo has `RULES.md`, `ANTIPATTERNS.md`, `FEATURES.md` or a project `CLAUDE.md`, read
  the parts relevant to the task first. Existing rules bind.
- For anything beyond a one-line change, restate the problem in one or two plain sentences
  before coding. Misunderstandings are cheapest to catch here.
- Before assuming why code is shaped the way it is, check its history (git log/blame, linked
  issues). Odd-looking code is often deliberate.

## While changing code

- **Bug fixes, always:** reproduce first. Write a test that fails because of the bug, fix the
  root cause, watch the test pass. No fix without a reproduction unless reproduction is
  genuinely impossible; then say so.
- **Performance:** measure before and after, with real numbers.
- **New or changed behaviour gets a check** that would fail if the behaviour broke. A check
  asserting only "no exception" or "right type" doesn't count; prefer invariants, round-trips,
  idempotence or comparison against a simple model.
- **Existing checks, always:** never delete, skip, loosen or special-case an existing test,
  type, lint rule or contract to make your change pass. None of these is a reason: "too
  strict", "flaky", "only an edge case", "fix it later", "everything else passes". If a check
  looks wrong, stop and say why. If the rule behind it should change, that's the user's
  decision.
- **No silencing:** no `type: ignore`, `any`, `eslint-disable`, bare `except: pass`, sleeps or
  timeouts to paper over races. If one is truly unavoidable, name it in the report.
- **Agents copy what they see.** Follow the cleanest existing pattern for the job, not the
  nearest one. Don't introduce a new workaround. If you notice a workaround copied in several
  places, point it out and propose a lint rule against it.
- Keep each change small and self-contained, so each step can be verified and reverted.

## Before saying it's done (always)

- Run the project's verification (its `verify.py`, test suite, type checker and linter, or
  whatever the project uses) **fresh, in this turn**, and show the command and its summary
  line. Never claim "passes" from an earlier run, from memory, or from a subagent's report.
- For anything a user can see or use, run the real thing (the app, script or report) and show
  evidence: a screenshot, the output file, a before/after diff, timings.
- Say plainly what wasn't verified and why.
- **Clean up after yourself, always.** Keep track of every process you start (dev servers,
  watchers, test runners, monitors, background scripts, containers) and stop each one before
  you finish, unless the user asked for it to keep running. Prefer one-shot commands with a
  timeout over watch modes and long-lived servers. Remove the scratch files, temporary
  scripts, debug prints and test data you created, so `git status` shows only the intended
  changes. Then check that nothing you started is still running. In the final report, list
  anything deliberately left running and how to stop it.

## Large or long-running work

- Keep durable state in files in the repo (RULES.md, FEATURES.md, ANTIPATTERNS.md, a plan
  file for multi-step work), not only in the conversation, so a new session or a fresh agent
  can pick it up.
- Break the work into small tasks that each end in a verified state.
- Delegate bounded investigation to subagents so the main context stays clean.
- Plan with prototypes and evidence rather than long speculative documents. For a real
  design choice, try two approaches quickly and compare results.

## Turning lessons into checks

- When the user corrects you on something that could happen again, propose making it
  mechanical, in this order of preference: a type or API that makes the mistake impossible, a
  lint rule, a test, then a line in ANTIPATTERNS.md. A prose reminder is the last resort.
- If a bug slips past the checks, add a line to ANTIPATTERNS.md (what went wrong, what should
  have caught it, the check now added). If the class of bug isn't specific to this project,
  suggest adding it to this skill.

## When to escalate to the heavy workflows

- Starting something new, or adding a substantial feature: suggest project-new.
- The project has no real checks and the change touches money, scores, saved data or state:
  suggest project-upgrade once for that area. Don't force it, and don't widen scope unasked.

## Nelson's own rules (moved from the global CLAUDE.md, 2026-12-01)

### Fixing bugs: root cause before patching (his rule, 2026-11-13)
Agents fix what they see at face value, because a quick patch turns the check green; the cause keeps producing
variants, each gets a band-aid, and the code becomes a tangle of special cases. For every bug, failing test or error:
- **Diagnose before you edit.** Reproduce it, then ask why until you reach the decision or data that is wrong: which
  assumption broke, which module owns it, what else depends on it.
- **Look for siblings.** If two or more symptoms share a cause, fix the cause once, not each symptom.
- **Patch smells mean you stopped too early:** a special case for one input, id or value; a hard-coded constant; a
  null check or try/catch that hides the problem; a retry, sleep or timeout bump; a loosened assertion; a copy of
  logic "just for this case". Keep digging, or say plainly why it really is the right fix.
- **Report the cause, not only the fix,** and add a test that would catch the cause.
- A stopgap is allowed only when named as one, marked in the code, and the real cause is reported to Nelson.

### Surgical changes and simplicity
- Touch only what the task requires. Do not refactor, rename, reformat or "improve" code outside the scope, and do not
  remove or change comments you didn't write.
- Dead code or unrelated issues you notice: flag them, don't fix them silently. Clean up only the mess you created.
- Write only the code the request needs: no unrequested features, speculative abstractions or configurability, and no
  error handling for cases that cannot happen. Match the codebase's existing complexity.

### Language and tooling for new projects (revised 2026-12-01)
Nelson has no language preference: he neither writes nor reads the code. Choose the language and tooling that fit the
job and that the model handles well; his familiarity and human readability are not criteria. Whatever the language,
use it with its strictest checks: full static typing at its strictest setting, a linter, and validated data at every
boundary (API responses, files, user input, config). Existing projects without strict typing are not migrated unless
Nelson asks; follow their language and style.
- **Web front ends:** TypeScript strict rather than plain JS, including single-file HTML apps (compiled into the single
  file; his decision, 2026-12-01; see the `design-language` skill's house conventions).
- **No escape hatches:** no `Any`/`any`, `# type: ignore`, `@ts-ignore` or `cast` to silence errors; if truly
  unavoidable, explain why in a comment.
- **Done** means the type checker (zero errors), linter and tests all pass, run by you. If something can't be made to
  pass, say so clearly. (A PostToolUse hook, `~/.claude/hooks/strict_typecheck.py`, already type-checks edited files in
  projects configured as strict.)

### Line width
Do not hard-wrap code at 80 columns. About 120 characters is a comfortable default; longer is fine when the line reads
better whole. Break a line only when the break makes it clearer (a long argument list, a call chain that reads as
steps), never just to fit; the same goes for string concatenation. Markdown prose still wraps normally.