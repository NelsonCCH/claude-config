# Walkthrough: checking a flow before Nelson does

Two checks, both before any screen reaches Nelson: an agent plays the user, and a script checks the layout.

## 1. The persona walk (a fresh subagent)

Why fresh: the agent that built the screens knows where everything is and forgives what it built. The walker gets
the persona, the jobs and the browser only: no spec, no code, no list of features.

Prompt shape:

> You are <persona: role, how often they use the app, what they care about, how patient they are with computers>.
> Open <url> in the browser. Do these jobs, one at a time: <job 1 as the user would say it>, <job 2>, ...
> At every step, write: what you wanted to do, where you looked first, what you found, what was missing, confusing,
> slow, cramped or cut off, and what you expected to be able to do but could not. Take a screenshot at each step
> and look at it. Do not read the source. End with the three changes that would help this user most.

Cover these scenarios, not only the happy path:
- **First use:** an empty app; does each screen say what to do first?
- **Daily routine:** the most frequent job, done five times; count clicks and waits.
- **After a year:** the same jobs with hundreds of objects; can the user still find things?
- **Mistakes:** delete the wrong thing, leave mid-edit, enter bad input; can they recover?
- **Interruption:** close the browser mid-job, come back the next day.
- **Hand-off between screens:** after each job, where does the user want to go next, and is it one click away?

Use the browser tools (Playwright or the in-app browser). A walker that only reads the HTML misses most layout faults.
Run a second walk with ChatGPT on spare quota when the flow is new (`ask-chatgpt`); they find different things.

Treat the report as input: fix generic misses at once, put product ideas on Nelson's keep-or-drop list.

## 2. Automated layout checks (a Playwright script, every screen, both data scales)

Run on each screen at the target window sizes, with the first-day data and the after-a-year data. Fail on:
- **Clipped text:** an element whose `scrollWidth > clientWidth` or `scrollHeight > clientHeight` while overflow is
  hidden, without an ellipsis-and-tooltip pattern.
- **Overlap:** bounding boxes of visible controls or text that intersect.
- **Off-screen controls:** a button outside the viewport with no scroll to reach it.
- **Internal text:** visible text matching snake_case (`[a-z]+_[a-z_]+`), dotted ids (`[a-z]+\.[a-z_]+`), hashes or
  raw ISO timestamps.
- **Console errors** and failed requests.
- **Slow screens:** time to usable over 1 second on real data.
- **Tiny targets:** clickable elements under 32 px on desktop (44 px on touch).

Then tile the screenshots into one compare sheet and look at it (`design-language` `references/verification.md`):
the script finds faults, only looking finds ugliness and odd sizes.

Keep the script in the project's tests (it is cheap, and catches regressions); the walk is run by hand at each flow
change, not on every commit.
