---
name: claude-cli-automation
description: How to call Claude programmatically on Nelson's machine through the local `claude` CLI on his Max subscription instead of the paid Anthropic API - the subprocess pattern, flags, failure modes (session/rate limits, auth, turn limits), CLI-primary/API-fallback architecture and the reference implementation to copy, plus how to spend his monthly API credit on batch jobs (calibrate first, cost levers, balance and spend cap). Use whenever a project, script, pipeline or app on this machine needs to call Claude/an LLM from code, batch-process items with Claude, choose between the CLI and the API, or fan out many subagents in a session (one per drawing, file or chapter).
---

# Use the local `claude` CLI for cheap automation (Max subscription)

When building any project on this machine that calls Claude programmatically, **default to subprocess'ing the local `claude` CLI** instead of the Anthropic API. The user's Max subscription covers CLI calls (effectively free at the margin); the API costs real money. The exception is the monthly API credit (next-but-last section): spend it on batch jobs rather than let it lapse.

## When this applies
- Project runs on this machine (CI runners, Docker containers, and remote servers won't have the user's Max session and need the API path)
- Auth already done once: `~/.claude/` holds the persisted session — no env vars, no API key needed
- Workload fits within Max session windows (~5h rolling). When the window is exhausted the CLI returns errors like `"session limit"` / `"resets 4am"` and you must wait or fall back to API

## Minimal Python pattern
```python
import subprocess, json

def run_claude(prompt: str, model: str = "sonnet", effort: str = "medium",
               max_turns: int = 1, allowed_tools: list[str] | None = None,
               cwd: str | None = None, timeout: int = 600) -> dict:
    cmd = ["claude", "--print", "--output-format", "json",
           "--model", model, "--effort", effort,
           "--no-session-persistence"]
    if max_turns > 0:
        cmd += ["--max-turns", str(max_turns)]
    if allowed_tools:
        cmd += ["--allowedTools", ",".join(allowed_tools)]

    proc = subprocess.run(cmd, input=prompt, capture_output=True,
                          text=True, encoding="utf-8", cwd=cwd, timeout=timeout)
    if proc.returncode != 0:
        return {"success": False, "error": (proc.stderr or proc.stdout)[:500]}

    data = json.loads(proc.stdout)
    if data.get("is_error"):
        return {"success": False, "error": data.get("result", "")}
    usage = data.get("usage", {})
    return {
        "success": True,
        "output": data.get("result", ""),
        "input_tokens": usage.get("input_tokens", 0),
        "output_tokens": usage.get("output_tokens", 0),
        "cost_usd": data.get("total_cost_usd", 0.0),  # absorbed by Max plan, not billed
        "num_turns": data.get("num_turns", 1),
    }
```

## Flag reference
- `--print` — non-interactive, prompt from stdin → response on stdout
- `--output-format json` — emits `{result, usage, total_cost_usd, is_error, num_turns, ...}`; always prefer over `text` so you get token counts
- `--model` — use the **family aliases** `sonnet` (default), `haiku` (fast/cheap), `opus` (deepest). They resolve to the newest model of each family, so scripts follow new releases without edits (his call, 2026-09-22: "just go with the latest one"). Never pin a dated ID like `claude-sonnet-4-6` in automation. Aliases work for the CLI only; the API path needs a real ID, so look it up at build time rather than copying one from memory. An alias means the newest model **the installed CLI knows**: on 2026-12-25 a CLI seven weeks old still ran Opus 5.5 as `opus`, and three trials were lost before anyone looked. Record the model of every run (`modelUsage` in the JSON) and run `claude update` when it is not the newest
- `--effort low|medium|high|xhigh|max` — reasoning depth
- `--max-turns N` — cap agentic tool turns (1 = single-shot, 0 = unlimited)
- `--allowedTools Read,Write,Bash,WebSearch,...` — pre-approve tools for non-interactive runs
- `--no-session-persistence` — don't write to `~/.claude/sessions/` (cleaner for automation)
- `--bare` — **do NOT use for Max-subscription work**: it skips `.claude` config and switches to API-key auth, defeating the whole point
- **Plain one-shot calls (extraction, classification, drafting) add `--tools "" --setting-sources "" --system-prompt "<short role>"`.**
  Tested 2026-12-08 (Thesis monitor): without them, Nelson's global Stop hook adds a second turn, so
  `--max-turns 1` fails with `subtype: error_max_turns` even on a trivial prompt (the answer is lost, the cost is
  not), and every call carries about 50k tokens of Claude Code's own system prompt and tool schemas. With them: one
  turn, under 1k tokens of overhead. Auth still comes from the Max login. Agentic jobs that need tools or project
  settings leave them out and set `--max-turns` above 1.

## Failure modes to handle
- **Session / rate limit**: stderr or JSON contains `"session limit"`, `"rate limit"`, `"hit your limit"`, `"resets 4am"`. Retryable later, not now — surface to the user or fall back to API.
- **Auth failure**: JSON `is_error: true` with `"not logged in"` → user must run `claude` interactively once to re-auth.
- **Turn limit hit**: stdout starts with `"Error: Reached max turns"` → bump `--max-turns` or partition the work.
- **CLI not on PATH**: `FileNotFoundError` on Popen → install Claude Code (https://claude.ai/code).
- **Settings-file clash when several jobs call the CLI at once** (measured 2026-12-21: 13 times in 70 minutes with four
  jobs running): every `claude` process reads and writes `~/.claude.json`; a read during another's write exits with
  `Claude configuration file ... is corrupted: JSON Parse error: Unexpected EOF`. The file is intact, so retry after a
  few seconds with random spread; never restore or overwrite it. A crash with no output (exit 3221226505) is retried
  the same way. Without the retry one clash ended a 95-minute run, and steps that swallow errors had already lost work.
- **Count the calls that failed and were not recovered at the end of every run.** For a test or evaluation the number
  must be 0, or machine faults are scored as the model's misses.
- **Multi-turn token under-reporting**: in agentic sessions (`--max-turns 0`), `usage.{input,output}_tokens` may report only the *last* turn while `total_cost_usd` reflects the whole session. If `cost_usd > 0.01` but tokens look tiny, reverse-estimate from cost.

## Architecture: CLI-primary, API-fallback
For production-quality automation, write a single `run(prompt, model, ...) -> Result` interface that tries CLI first and falls back to the Anthropic SDK (`anthropic.Anthropic().messages.stream(...)`) only on session/rate-limit errors. Same prompt, same model IDs — only auth and cost differ.

## Monthly API credit: a budget to spend on batch jobs
Nelson's plan includes a monthly Anthropic API credit with no rollover, and he wants it used. Batch jobs (hundreds of
items) go to the API on that credit; this also spares the Max weekly limit he needs for his own work. Key:
`ANTHROPIC_API_KEY` in `C:\Users\Nelson\Documents\GitHub\.env` (workspace-scoped; never print it).
- **Before any paid or long batch, read two or three of the exact prompts it will send.**
- **A call succeeds only on a positive, schema-checked result.** A refusal, an empty answer or "could not do it" is a
  failure to count and report, never a pass.
- **Before the full run, calibrate:** run a small set with known answers, pass criteria written first and a spend cap;
  compare 2-3 setups (model, effort, input size); log real `response.usage`; project the full cost from the measured
  numbers. Choose the cheapest setup that meets the quality bar, not the cheapest by default.
- **Cost levers, in order:** Batch API (50% off, results within hours, key by `custom_id`); send only what is needed
  (e.g. crop images to the region of interest); prompt caching on a long repeated prefix; lower effort (thinking bills
  as output); a cheaper model. Prices and details: the `claude-api` skill, never memory.
- **Balance:** a plain key cannot read it. Quote the job's estimated cost before starting; if it is above about
  US$10, ask Nelson to read the balance on the Console billing page. The script keeps a running total from
  `response.usage` and stops at its cap. When the credit runs out, calls fail at once with "Credit balance is too
  low": stop cleanly, save what is done, and report what is left.
- **The credit cannot pay for Claude Code itself.** Tested 2026-12-03: `claude -p --bare` with the same key answers
  "Credit balance is too low" while the Python SDK call with that key succeeds. So credit-funded work is SDK or
  Batch API code, not an unattended Claude Code session; an agentic job (drawing, editing files) stays on Max.

## Repeated subagent work inside a session
The same cost discipline applies when a session fans out many subagents (one per drawing, chapter or file). A
general-purpose subagent starts with every tool schema loaded (about 54k tokens); the global `files-worker` agent
(Read, Write, Edit, Bash, Grep, Glob) starts at about 15k. In a past project (2026-12), 22 drawings cost about 460M cache-read
tokens (subagents plus a main thread that grew to 790k context) before this was measured, and Nelson caught it before the agent did.
- Use `files-worker` (or a project's own narrow agent) for any job that needs only files and the shell.
- **Before scaling to more than about ten items, run two or three and measure** their token use (the task result
  reports it); project the total and cut tool count, reading and round trips before going on.
- Give each subagent its own scratch folder; scripts the work relies on live in the repo under unique names. A shared
  scratch folder once let one subagent's `fix.py` overwrite another's working file.
- A long background run gets a watch that reports progress every few minutes and flags no progress; a completion
  notice alone once left a stalled run unnoticed for five hours.

## AI as judge or reviewer at scale
- Each rule in a judge's or reviewer's brief says the harm it prevents. Without the reason, a cheaper model released
  factually wrong content to users as "loose wording".
- Before trusting a pass rule, read the exact scale the judge was given and compute what a constant or random judge
  would score; a rule the trivial baseline nearly passes measures nothing.
- Tools that feed an agent evidence (search, lookup, extract) return whole records; cut only for display, and say so.
  Tools written for display and then used as evidence silently showed agents part of the source.

## Usage limits and heavy windows
- Fable usage counts toward the overall Claude weekly limit (its separate bar notwithstanding): never suggest Fable to
  save quota. When weekly usage is high, offload to the API credit (his ChatGPT subscription ended 2026-12-23).
- When he opens a big budget window, run independent workstreams in parallel, still pilot before scaling, give every
  iterating workstream a stop rule, and give each new job of more than a few rounds to a fresh session or subagent: a
  reused long session re-reads its huge context every turn and costs several times more (a past project, 2026-12-05).

## Reference implementation
The Agentic Research Firm project at `~/Documents/GitHub/Agentic-Research-Firm/scripts/execution_backend.py` has a battle-tested implementation of this pattern (`CLIBackend`, `APIBackend`, `FallbackBackend`) with heartbeats, session-reset-time parsing, partial-cost recovery on mid-run failure, and token-count reverse-estimation for agentic sessions. Copy that file when starting a new project that needs robust Claude automation; don't re-derive it from scratch.
