---
name: ask-chatgpt
description: Ask an OpenAI text model (GPT Sol / Terra / Luna) one question for Nelson through his pay-per-token API key. Use ONLY when he himself asks for ChatGPT, GPT or OpenAI by name in the current request. Never on your own initiative and never for reviews, bulk checks, labelling or spare capacity: his ChatGPT subscription and its Codex CLI ended in December 2026; use Claude subagents for those.
---

# Ask ChatGPT (API key only, on his explicit request)

**Nelson's ChatGPT subscription ended (he said so on 2026-12-23; the account is on the free level).** Do not call Codex CLI, and do not plan work on ChatGPT: for an independent reader use a fresh Claude subagent, a different Claude model if the point is another set of eyes. If he subscribes again, git history of this file has the Codex route.

What is left is his OpenAI API key, whose credit he keeps for images (`image-gen`). Use it for text only when he asks for it by name, and say first that it costs money per call. Works from any folder.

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
