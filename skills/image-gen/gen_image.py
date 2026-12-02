"""Generate or edit an image with OpenAI's image API (GPT Image, newest version) for Nelson, from any directory.

Standalone: needs only Python 3.10+ and `requests` (Pillow optional, for the transparency check). The key is read at
runtime from ~/.config/kukumari/api_keys.env (line OPENAI_API_KEY=...) or the OPENAI_API_KEY environment variable;
it is never printed or written anywhere. Every call (ok or failed) appends one row to spend_log.jsonl next to this
script, so spending stays visible.

  python ~/.claude/skills/image-gen/gen_image.py --prompt "a watercolour fox in snow"
  python ~/.claude/skills/image-gen/gen_image.py --prompt-file p.txt --size 1536x1024 --quality high --out fox.png
  python ~/.claude/skills/image-gen/gen_image.py --prompt "make the sky orange" --ref photo.jpg      # edit
  python ~/.claude/skills/image-gen/gen_image.py --prompt "a sticker of a cat" --background transparent
  python ~/.claude/skills/image-gen/gen_image.py --estimate --prompt "..." --quality high           # cost only, free

Rules baked in (from Project Katamari docs/api/openai_images.md): explicit size / quality / background (never
`auto`), never an automatic retry (a timeout may already have billed), refuse a call whose estimate is above
--max-usd. --model flare / sunburst resolves at run time to the newest version listed by /v1/models (a dated snapshot
when one exists), so the script follows OpenAI's releases; the exact id is printed and logged. A full id pins one.
"""
import argparse
import base64
import datetime as dt
import json
import math
import os
import re
import time
from pathlib import Path

import requests

HERE = Path(__file__).resolve().parent
LEDGER = HERE / "spend_log.jsonl"
KEYS_FILE = Path.home() / ".config" / "kukumari" / "api_keys.env"
DEFAULT_OUT_DIR = Path.home() / "Pictures" / "claude-images"
FAMILIES = {"flare", "sunburst"}  # flare: fast and cheap (default); sunburst: best quality and editing precision
# USD per 1M tokens, both families; checked for 2.5 (2026-10-05) and 2.6 (2026-12-02, unchanged). A newer version
# prints a warning until its price is checked here.
PRICE = {"in_text": 5.00, "in_image": 8.00, "out_image": 30.00}
CHECKED_VERSIONS = {"2.5", "2.6"}
OUT_BASE = {"low": 16, "medium": 24, "high": 48, "xhigh": 64, "max": 96}  # OpenAI's output-token calculator
MIME = {".png": "image/png", ".webp": "image/webp", ".jpg": "image/jpeg", ".jpeg": "image/jpeg"}
TIMEOUT_S = 300


def load_key() -> str:
    if os.environ.get("OPENAI_API_KEY"):
        return os.environ["OPENAI_API_KEY"]
    if KEYS_FILE.exists():
        for line in KEYS_FILE.read_text(encoding="utf-8").splitlines():
            k, _, v = line.strip().partition("=")
            if k.strip() == "OPENAI_API_KEY" and v.strip():
                return v.strip().strip('"').strip("'")
    raise SystemExit(f"No OPENAI_API_KEY: put a line OPENAI_API_KEY=sk-... in {KEYS_FILE}")


MODEL_ID = re.compile(r"gpt-image-(\d+(?:\.\d+)*)-([a-z]+)(?:-(\d{4}-\d{2}-\d{2}))?")


def resolve_model(choice: str) -> tuple[str, str]:
    """(model id, version). A family resolves to its newest version, preferring a dated snapshot of that version."""
    m = MODEL_ID.fullmatch(choice)
    if m:
        return choice, m[1]
    if choice not in FAMILIES:
        raise SystemExit(f"--model must be flare, sunburst or a full gpt-image id, got {choice!r}")
    r = requests.get("https://api.openai.com/v1/models", headers={"Authorization": f"Bearer {load_key()}"}, timeout=30)
    if r.status_code != 200:
        raise SystemExit(f"HTTP {r.status_code} listing models: {r.text[:300]}")
    found = []
    for item in r.json().get("data", []):
        m = MODEL_ID.fullmatch(item["id"])
        if m and m[2] == choice:
            found.append((tuple(int(x) for x in m[1].split(".")), m[3] or "", item["id"], m[1]))
    if not found:
        raise SystemExit(f"no gpt-image model in the '{choice}' family is listed by OpenAI")
    _, _, model, version = max(found)
    return model, version


def check_size(size: str) -> None:
    m = re.fullmatch(r"(\d+)x(\d+)", size)
    if not m:
        raise SystemExit(f"--size must be WxH, got {size!r}")
    w, h = int(m[1]), int(m[2])
    if w % 16 or h % 16 or max(w, h) > 3840 or not 655_360 <= w * h <= 8_294_400 or max(w, h) / min(w, h) > 3:
        raise SystemExit(f"--size {size}: edges multiples of 16, <= 3840, ratio <= 3:1, 655,360-8,294,400 pixels "
                         "(so 512x512 is invalid; 1024x1024, 1536x1024, 1024x1536, 2048x2048 are fine)")


def estimate_usd(prompt: str, n_refs: int, size: str, quality: str, n: int) -> float:
    """Ceiling: calculator output tokens + prompt chars/3 + 1,000 tokens per reference, plus 25%."""
    w, h = (int(v) for v in size.split("x"))
    base = OUT_BASE[quality]
    out_tok = math.ceil(base * round(base / (max(w, h) / min(w, h))) * (2e6 + w * h) / 4e6)
    usd = (n * out_tok * PRICE["out_image"] + len(prompt) / 3 * PRICE["in_text"] + 1000 * n_refs * PRICE["in_image"]) / 1e6
    return round(usd * 1.25, 4)


def cost_usd(usage: dict) -> float:
    din, dout = usage.get("input_tokens_details") or {}, usage.get("output_tokens_details") or {}
    in_img = din.get("image_tokens", 0)
    in_txt = din.get("text_tokens", usage.get("input_tokens", 0) - in_img)
    out_img = dout.get("image_tokens", usage.get("output_tokens", 0))
    return round((in_txt * PRICE["in_text"] + in_img * PRICE["in_image"] + out_img * PRICE["out_image"]) / 1e6, 4)


def log(row: dict) -> None:
    with LEDGER.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"ts": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), **row}) + "\n")


def default_out(prompt: str, ext: str) -> Path:
    slug = "-".join(re.findall(r"[a-z0-9]+", prompt.lower())[:6]) or "image"
    return DEFAULT_OUT_DIR / f"{dt.datetime.now():%Y%m%d-%H%M%S}-{slug}.{ext}"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--prompt")
    ap.add_argument("--prompt-file")
    ap.add_argument("--ref", action="append", default=[], help="reference / input image (repeatable): uses /edits")
    ap.add_argument("--mask", help="PNG with alpha, same size as the first --ref; alpha 0 = area to repaint")
    ap.add_argument("--model", default="flare", help="flare (default) | sunburst | a full dated model id")
    ap.add_argument("--size", default="1024x1024")
    ap.add_argument("--quality", default="medium", choices=list(OUT_BASE))
    ap.add_argument("--background", default="opaque", choices=["opaque", "transparent"])
    ap.add_argument("--format", default="png", choices=["png", "jpeg", "webp"])
    ap.add_argument("--n", type=int, default=1, help="number of images (1-10)")
    ap.add_argument("--out", help="output file (default ~/Pictures/claude-images/<time>-<slug>.<fmt>); with --n > 1, "
                                  "_1, _2 ... are appended")
    ap.add_argument("--max-usd", type=float, default=0.50, help="refuse if the estimate is above this (default 0.50)")
    ap.add_argument("--estimate", action="store_true", help="print the cost estimate and exit (free)")
    a = ap.parse_args()

    prompt = Path(a.prompt_file).read_text(encoding="utf-8") if a.prompt_file else a.prompt
    if not prompt:
        raise SystemExit("--prompt or --prompt-file is required")
    check_size(a.size)
    model, version = resolve_model(a.model)
    if version not in CHECKED_VERSIONS:
        print(f"WARNING: {model} is newer than the checked prices; the estimate assumes GPT Image 2.6 prices. Check "
              "developers.openai.com/api/docs/pricing and update PRICE / CHECKED_VERSIONS.")
    if a.background == "transparent" and a.format == "jpeg":
        raise SystemExit("transparent needs png or webp")
    refs = [Path(r).expanduser() for r in a.ref]
    for r in refs:
        if not r.exists() or r.suffix.lower() not in MIME:
            raise SystemExit(f"reference not found or not png/jpg/webp: {r}")
    est = estimate_usd(prompt, len(refs), a.size, a.quality, a.n)
    print(f"model {model}, {a.size}, quality {a.quality}, {a.background}, n={a.n}, refs={len(refs)}: "
          f"estimate <= ${est:.4f}")
    if a.estimate:
        return
    if est > a.max_usd:
        raise SystemExit(f"estimate ${est:.4f} is above --max-usd {a.max_usd}; raise it explicitly if intended")

    form = {"model": model, "prompt": prompt, "size": a.size, "quality": a.quality, "background": a.background,
            "output_format": a.format, "n": a.n, "moderation": "auto"}
    auth = {"Authorization": f"Bearer {load_key()}"}
    t0 = time.time()
    try:
        if refs:
            files = [("image[]", (r.name, r.read_bytes(), MIME[r.suffix.lower()])) for r in refs]
            if a.mask:
                files.append(("mask", (Path(a.mask).name, Path(a.mask).expanduser().read_bytes(), "image/png")))
            resp = requests.post("https://api.openai.com/v1/images/edits", headers=auth, files=files,
                                 data={k: str(v) for k, v in form.items()}, timeout=TIMEOUT_S)
        else:
            resp = requests.post("https://api.openai.com/v1/images/generations", headers=auth, json=form,
                                 timeout=TIMEOUT_S)
    except requests.RequestException as e:
        log({"ok": False, "model": model, "error": f"{type(e).__name__}: {e}", "may_have_billed": True, "est_usd": est})
        raise SystemExit(f"request failed ({type(e).__name__}); it may still have billed, so do not blindly retry")
    latency = round(time.time() - t0, 1)
    data = resp.json() if resp.headers.get("content-type", "").startswith("application/json") else {}
    usage = data.get("usage", {})
    if resp.status_code != 200:
        err = data.get("error") or {}
        msg = f"HTTP {resp.status_code} {err.get('code') or err.get('type') or ''}: {(err.get('message') or resp.text)[:300]}"
        log({"ok": False, "model": model, "error": msg, "may_have_billed": resp.status_code >= 500, "usage": usage})
        if resp.status_code == 401:
            raise SystemExit(msg + f"\nThe key is invalid or expired: Nelson creates a new one at "
                                   f"https://platform.openai.com/api-keys and replaces the OPENAI_API_KEY line in {KEYS_FILE}")
        raise SystemExit(msg + ("\n(moderation / user errors fail again unchanged: rephrase, don't retry)"
                                if resp.status_code < 500 else ""))

    outs = []
    base = Path(a.out).expanduser() if a.out else default_out(prompt, a.format)
    base.parent.mkdir(parents=True, exist_ok=True)
    for i, item in enumerate(data.get("data", []), 1):
        p = base if a.n == 1 else base.with_name(f"{base.stem}_{i}{base.suffix}")
        p.write_bytes(base64.b64decode(item["b64_json"]))
        outs.append(str(p))
    cost = cost_usd(usage) if usage else est
    note = ""
    if a.background == "transparent":
        try:
            from PIL import Image
            im = Image.open(outs[0])
            ok = im.mode in ("RGBA", "LA") and im.getchannel("A").histogram()[0] > 0
            note = "" if ok else " WARNING: no real transparent pixels (painted background?)"
        except ImportError:
            pass
    log({"ok": True, "model": model, "params": {k: form[k] for k in ("size", "quality", "background", "n")},
         "refs": len(refs), "prompt": prompt[:200], "usage": usage, "cost_usd": cost, "latency_s": latency,
         "outputs": outs})
    print(f"saved {', '.join(outs)}  (${cost:.4f}, {latency} s){note}")


if __name__ == "__main__":
    main()
