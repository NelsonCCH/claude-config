---
name: ask-chatgpt
description: Get a second opinion or third-party review from OpenAI's models (ChatGPT, GPT-6 Astra/Sol) through Nelson's own API key, from any directory or project. Use when he asks to "ask ChatGPT", "get GPT's opinion", "have another model review / attack / critique this", "third-party review", or to cross-check a plan, document, code, proof or decision with a different AI. Attaches PDFs, images and text/code files.
---

# Ask ChatGPT (OpenAI Responses API, Nelson's own key)

A second, independent model is useful when Nelson wants a view that is not anchored on yours: reviewing a plan,
attacking a decision, checking facts, auditing code. It works from any folder; everything is in this skill.

## Where the key is

`~/.config/kukumari/api_keys.env` (Windows: `C:\Users\Nelson\.config\kukumari\api_keys.env`), line
`OPENAI_API_KEY=...`, shared with the `image-gen` skill and Project Katamari. The script reads it at runtime. **Never
print, echo, copy or paste the key**, and never read that file into the conversation; just run the script.

## How to call it

```bash
python ~/.claude/skills/ask-chatgpt/ask_chatgpt.py --prompt-file ask.txt --file plan.pdf --effort max --web
python ~/.claude/skills/ask-chatgpt/ask_chatgpt.py --prompt "Find the bug" --file src/engine.js --file src/engine.test.mjs
python ~/.claude/skills/ask-chatgpt/ask_chatgpt.py --prompt "..." --model gpt-6.1-sol --effort medium --out review.md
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

## Choosing model and effort (read 2026-10-27; check `GET /v1/models` if one disappears)

| Model | Use | USD per 1M tokens (in / out) |
|---|---|---|
| `gpt-6-astra` | **Banned on this API path (Nelson, 2026-11-25)**: too expensive, never better in his experience. Do not use here. Astra through Codex on his ChatGPT subscription is a different path and is allowed (e.g. red-team reviews) while he keeps that subscription; if it lapses, red-team with his Claude subscription instead (2026-12-01). | 10 / 50 |
| `gpt-6.1-sol` (default) | Reviews, decisions, routine checks | 2 / 10 |
| `gpt-6.1-terra` | Fast and cheap | 1 / 5 |
| `gpt-6-luna` | Cheapest, simple tasks | 0.10 / 0.50 |

Effort: `low | medium | high (default) | xhigh | max`. Astra and Sol do not accept `none`. A max-effort Astra review of
a 20-page PDF with web search costs roughly US$2–5; a short Sol question costs cents.

## Rules (each call costs money)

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
