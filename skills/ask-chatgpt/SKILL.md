---
name: ask-chatgpt
description: Use OpenAI's models (ChatGPT, GPT Sol / Terra / Luna) for Nelson, from any directory or project, through his flat-rate ChatGPT subscription (Codex CLI on his PC); his pay-per-token API key is reserved for image generation and used for text only when he asks for it by name. Use when he asks to "ask ChatGPT", "get GPT's opinion", "use Codex", "have another model review / attack / critique this", "third-party review", or to cross-check a plan, document, code, proof or decision with a different AI; and whenever you plan work that could go to spare ChatGPT tokens (bulk checks, labelling, verification passes, independent reviews) or Claude's weekly limit is getting tight. Attaches PDFs, images and text/code files.
---

# Use ChatGPT (subscription via Codex CLI, or API key)

Text work goes through the subscription (route 1). Nelson keeps his OpenAI API credit for image generation (the
`image-gen` skill, mostly for his games, since Claude cannot make images); route 2 is only for when he explicitly
asks for the API on a text task (Nelson, 2026-12-05).

## Route 1: the ChatGPT subscription through Codex CLI (preferred)

Nelson pays a flat US$20/month for ChatGPT (Plus, not Pro); unused quota is waste, but it is small next to his Claude
plan: a 6-lane generation run at high effort used up what was left of it in 3 minutes (2026-12-08). Before a long or
parallel run, check the remaining usage and size the run to it; a run that hits the limit stalls until the reset
time Codex names. Its purposes
(Nelson, 2026-12-05):
1. **Independent second opinion** that covers Claude's blind spots when Claude reviews its own work.
2. **Spare labour:** give it suitable work (bulk checks, labelling, verification passes) and use the quota up each
   week; no need to hold it back for the reset. His own chat use is low priority.

Rules:
- **Never let Codex review what Codex produced;** Claude reviews Codex's work, and Codex reviews Claude's.
- When its output feeds a measured pipeline (e.g. an AI check), measure Codex on the same evaluation set first.
- **Only on his PC.** Codex CLI runs with his ChatGPT login on his machine; a Claude Code web session in Anthropic's
  cloud container has no Codex login and cannot use this route. There, say so and leave the task for a session on
  his PC; do not switch to the API instead.
- Call it from an empty or task-only folder, never a project root (it reads `AGENTS.md` there and would follow the
  project's agent rules). Pattern used in his projects:
  `codex exec --skip-git-repo-check --ephemeral -s read-only -o last-message.txt - < brief.md`
  (`-i image.png` attaches an image; `-m` picks a model; run several in parallel with `run_in_background`). Write
  the brief to a file first; it must be self-contained.
- When the quota runs out, Codex reports a usage-limit error: stop, do not retry, note what is left.

## Route 2: the OpenAI API with his key (pay per token, only on his explicit request)

Not a fallback for route 1: use it for text only when Nelson asks for the API by name. Works from any folder;
everything is below.

### Where the key is

`~/.config/kukumari/api_keys.env` (Windows: `C:\Users\Nelson\.config\kukumari\api_keys.env`), line
`OPENAI_API_KEY=...`, shared with the `image-gen` skill and Project Katamari. The script reads it at runtime. **Never
print, echo, copy or paste the key**, and never read that file into the conversation; just run the script.

### How to call it

```bash
python ~/.claude/skills/ask-chatgpt/ask_chatgpt.py --prompt-file ask.txt --file plan.pdf --effort max --web
python ~/.claude/skills/ask-chatgpt/ask_chatgpt.py --prompt "Find the bug" --file src/engine.js --file src/engine.test.mjs
python ~/.claude/skills/ask-chatgpt/ask_chatgpt.py --prompt "..." --model terra --effort medium --out review.md
```

- Run long calls (effort `high` and above, or with `--web`) with `run_in_background: true`; max effort with web
  search can take 5–30 minutes. The script uses background mode and polls, then writes the answer to
  `~/Documents/chatgpt-answers/<time>-<slug>.md` (or `--out PATH`, e.g. inside the project). Read the answer, then
  give Nelson your summary **and your own view of where it is right or wrong**. Do not just relay it.
- Write the prompt to a file with the Write tool and pass `--prompt-file` (no shell heredocs: a hook blocks them).
- `--file` is repeatable. PDFs go as files, images as images, and text/code is inlined. A self-contained document
  works best: the other model sees only what you send.
- `--system "..."` sets a role or rules, e.g. "You are an adversarial reviewer; you are not paid to be polite."
- `--web` lets it search the web; use it when facts need verifying (tax rules, prices, current events).

### Choosing model and effort

`--model` takes a family; the script looks up its newest version at run time (2026-12-02: `gpt-6.2-sol`) and prints a
warning when that version's price has not been checked yet. A full id (`gpt-6.1-sol`) pins one version.

| Family | Use | USD per 1M tokens (in / out), checked 2026-12-02 |
|---|---|---|
| `sol` (default) | Reviews, decisions, routine checks | 2 / 10 |
| `terra` | Fast and cheap | 1 / 5 |
| `luna` | Cheapest, simple tasks | 0.10 / 0.50 |

`astra` is banned on this API path (Nelson, 2026-11-25): too expensive and never better for him; the script refuses
it. Effort: `low | medium | high (default) | xhigh | max`; Sol does not accept `none`. A max-effort Sol review of a
20-page PDF with web search costs roughly US$0.5-1 (a fifth of the old Astra price); a short question costs cents.

### Rules (each call costs money)

- Tell Nelson the model, effort and rough cost **before** a call likely to exceed ~US$5, and ask first. Report the
  actual cost after every call (the script prints it).
- Sending content to OpenAI sends it outside this machine. If the material is private (finances, health, family,
  a private repo), make sure Nelson asked for it to go to ChatGPT. His request is the permission; do not send
  private content on your own initiative.
- Never retry automatically. A 4xx error fails again unchanged; a timeout or 5xx may already have billed, so say so
  before trying once more.
- Every call is logged to `~/.claude/skills/ask-chatgpt/spend_log.jsonl`.

A worked example with an adversarial-review prompt: `Financial planning/review/gpt_review.py` (2026-10-27).
This works in Claude Code (any folder, CLI or desktop app), not in a plain claude.ai chat.
