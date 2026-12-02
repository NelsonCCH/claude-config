---
name: image-gen
description: Generate or edit images for Nelson with his OpenAI API key (GPT Image, newest version, "ChatGPT image generation"). Use whenever he asks to make, draw, generate, render or edit a picture, illustration, icon, sticker, wallpaper or photo-style image, from any directory or project.
---

# Image generation (OpenAI GPT Image, Nelson's own API key)

Nelson pays per image through his OpenAI API key; this is the tool he means by "ChatGPT image generation". It works
from any folder: everything is in this skill.

## Where the key is

`~/.config/kukumari/api_keys.env` (Windows: `C:\Users\Nelson\.config\kukumari\api_keys.env`), line
`OPENAI_API_KEY=...`. The script reads it at runtime. **Never print, echo, copy or paste the key anywhere**, and never
read the file into the conversation; just run the script. (The same file also holds his Tripo and Gemini keys.)

## How to generate

```bash
python ~/.claude/skills/image-gen/gen_image.py --prompt "..."            # 1024x1024, medium, ~$0.02
python ~/.claude/skills/image-gen/gen_image.py --prompt-file prompt.txt --size 1536x1024 --quality high
python ~/.claude/skills/image-gen/gen_image.py --prompt "change X" --ref input.jpg   # edit / use references
python ~/.claude/skills/image-gen/gen_image.py --prompt "..." --background transparent   # sticker / icon / cut-out
python ~/.claude/skills/image-gen/gen_image.py --estimate --prompt "..." --quality high  # price only, free
```

- Default output: `~/Pictures/claude-images/<time>-<slug>.png` (or `--out PATH`). After saving, **look at the image
  yourself** (Read it) and then show it to Nelson (SendUserFile with display render when available, or give the path).
- For a long or multi-line prompt write it to a file with the Write tool and use `--prompt-file` (no shell heredocs:
  a hook on this machine blocks them).
- Options: `--model flare` (default: fast, cheap) or `sunburst` (best quality, best for precise edits); each resolves
  to the newest version at run time (2026-12-02: 2.6) and the exact id is printed and logged; a full id pins one;
  `--size` 1024x1024 / 1536x1024 (landscape) / 1024x1536 (portrait) / up to 3840 per edge (multiples of 16, ratio
  <= 3:1; 512x512 is invalid); `--quality low|medium|high|xhigh|max`; `--n 1-10`; `--mask` for inpainting the first
  `--ref` (PNG with alpha, alpha 0 = repaint).
- Rough cost at 1024x1024: low ~$0.003, medium ~$0.013, high ~$0.05, max ~$0.2; references add ~$0.01 each.
  The script refuses anything estimated above `--max-usd` (default $0.50): ask Nelson before raising it, and before
  any batch of more than ~10 images.

## Rules (they each cost money once)

- Never retry automatically. A moderation / 4xx error fails again unchanged: rephrase. A timeout or 5xx may already
  have billed: say so before trying once more.
- Don't describe a background in the prompt when asking for `--background transparent` (it overrides it); ask for
  "an isolated subject". The script checks real alpha and warns.
- Put specific details in the prompt (subject, style, composition, lighting, text to render in quotes). Ask Nelson
  one question only if the request is genuinely ambiguous; otherwise make a good first image and offer variations.
- Every call is logged to `~/.claude/skills/image-gen/spend_log.jsonl` (cost from the API's usage block). Tell
  Nelson the cost of what you made.
- Prices checked 2026-12-02 (2.6, unchanged from 2.5). A newer version prints a warning until `PRICE` /
  `CHECKED_VERSIONS` in `gen_image.py` are updated from https://developers.openai.com/api/docs/pricing.

**Game art (sprites, props, characters, scenes for a game):** first read the `game-asset-pipeline` skill's
`references/2d_sprites.md`. It covers the modern HD pixel style he likes, magenta key-colour sheets for clean
cut-outs, style boards and one camera for consistent light, and batch sizes.

This works in Claude Code (any folder, CLI or desktop app). A plain claude.ai chat cannot run local scripts or read
the key file; for that he needs to open Claude Code.
