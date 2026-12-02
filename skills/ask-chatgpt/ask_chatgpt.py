"""Ask OpenAI's models (ChatGPT, via Nelson's own API key) for a second opinion, from any directory.

Standalone: Python 3.10+ and `requests`. The key is read at runtime from ~/.config/kukumari/api_keys.env
(line OPENAI_API_KEY=...) or the OPENAI_API_KEY environment variable. It is never printed.

Uses the Responses API in background mode and polls, so long max-effort runs survive. Every call is appended to
spend_log.jsonl next to this file.

Examples:
  python ask_chatgpt.py --prompt "Is this proof right?" --file proof.md
  python ask_chatgpt.py --prompt-file ask.txt --file plan.pdf --file data.csv --effort max --web
  python ask_chatgpt.py --prompt "..." --model terra --effort medium --out answer.md

--model takes a family (sol, terra, luna): the newest version of it is looked up in /v1/models at run time, so the
script follows OpenAI's releases without edits. A full model id pins one version.
"""
import argparse
import base64
import datetime as dt
import json
import mimetypes
import os
import re
import sys
import time
from pathlib import Path

import requests

HERE = Path(__file__).parent
KEYS = Path.home() / ".config" / "kukumari" / "api_keys.env"
LOG = HERE / "spend_log.jsonl"
OUT_DIR = Path.home() / "Documents" / "chatgpt-answers"
API = "https://api.openai.com/v1/responses"

# USD per 1M tokens (input, output) per family, and the versions whose price was checked (2026-12-02: sol 6.2 is
# still 2/10). Web search is billed on top. A newer version prints a warning until its price is checked here.
# Astra is not listed: banned on this API path by Nelson (2026-11-25), too expensive and never better for him.
PRICE = {"sol": (2.0, 10.0), "terra": (1.0, 5.0), "luna": (0.10, 0.50)}
CHECKED = {"sol": {"6.1", "6.2"}, "terra": {"6.1"}, "luna": {"6"}}
NO_EFFORT_NONE = {"sol", "astra"}  # these reject reasoning effort "none"
TEXT_EXT = {".md", ".txt", ".csv", ".json", ".py", ".js", ".mjs", ".ts", ".html", ".css", ".yaml", ".yml", ".toml",
            ".sql", ".xml", ".ini", ".log", ".tex", ".rs", ".go", ".java", ".cs", ".cpp", ".c", ".h", ".sh", ".ps1"}
IMG_EXT = {".png", ".jpg", ".jpeg", ".webp", ".gif"}


def load_key() -> str:
    if os.environ.get("OPENAI_API_KEY"):
        return os.environ["OPENAI_API_KEY"]
    if KEYS.exists():
        for line in KEYS.read_text(encoding="utf-8").splitlines():
            k, _, v = line.partition("=")
            if k.strip() == "OPENAI_API_KEY" and v.strip():
                return v.strip()
    sys.exit(f"No OPENAI_API_KEY: put a line OPENAI_API_KEY=sk-... in {KEYS}")


def resolve_model(choice: str, headers: dict) -> tuple[str, str, str]:
    """(model id, family, version). A family name resolves to its newest version listed by /v1/models."""
    m = re.fullmatch(r"gpt-(\d+(?:\.\d+)*)-([a-z]+)", choice)
    if m:
        return choice, m[2], m[1]
    r = requests.get("https://api.openai.com/v1/models", headers=headers, timeout=30)
    if r.status_code >= 400:
        sys.exit(f"HTTP {r.status_code} listing models: {r.text[:500]}")
    found = []
    for item in r.json().get("data", []):
        m = re.fullmatch(r"gpt-(\d+(?:\.\d+)*)-" + re.escape(choice), item["id"])
        if m:
            found.append((tuple(int(x) for x in m[1].split(".")), item["id"], m[1]))
    if not found:
        sys.exit(f"no model in the '{choice}' family is listed by OpenAI")
    _, model, version = max(found)
    return model, choice, version


def file_part(p: Path) -> dict:
    ext = p.suffix.lower()
    if ext in TEXT_EXT:
        return {"type": "input_text", "text": f"--- FILE: {p.name} ---\n{p.read_text(encoding='utf-8', errors='replace')}\n--- END FILE ---"}
    b64 = base64.b64encode(p.read_bytes()).decode()
    mime = mimetypes.guess_type(p.name)[0] or "application/octet-stream"
    if ext in IMG_EXT:
        return {"type": "input_image", "image_url": f"data:{mime};base64,{b64}"}
    return {"type": "input_file", "filename": p.name, "file_data": f"data:{mime};base64,{b64}"}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--prompt")
    g.add_argument("--prompt-file", type=Path)
    ap.add_argument("--file", type=Path, action="append", default=[], help="attach a file (PDF, image, text/code); repeatable")
    ap.add_argument("--system", help="optional instructions (role / rules) sent as the developer message")
    ap.add_argument("--model", default="sol", help="sol (default) | terra | luna, or a full id such as gpt-6.2-sol; "
                                                   "astra is banned by Nelson (2026-11-25)")
    ap.add_argument("--effort", default="high", choices=["none", "low", "medium", "high", "xhigh", "max"])
    ap.add_argument("--web", action="store_true", help="let the model use web search")
    ap.add_argument("--max-output", type=int, default=0, help="cap on output tokens incl. reasoning (0 = model default)")
    ap.add_argument("--out", type=Path, help="where to write the Markdown answer")
    a = ap.parse_args()
    if "astra" in a.model:
        sys.exit("astra is banned on this API path (Nelson, 2026-11-25); use sol")

    headers = {"Authorization": f"Bearer {load_key()}", "Content-Type": "application/json"}
    a.model, family, version = resolve_model(a.model, headers)
    if family not in PRICE:
        sys.exit(f"unknown family '{family}': add its price to PRICE first")
    if version not in CHECKED[family]:
        print(f"WARNING: {a.model} is newer than the checked prices; cost shown assumes the {family} family price. "
              "Check developers.openai.com/api/docs/pricing and update PRICE/CHECKED.", flush=True)
    prompt = a.prompt if a.prompt else a.prompt_file.read_text(encoding="utf-8")
    content = [file_part(p) for p in a.file] + [{"type": "input_text", "text": prompt}]
    inp = ([{"role": "developer", "content": a.system}] if a.system else []) + [{"role": "user", "content": content}]
    body = {"model": a.model, "input": inp, "background": True}
    if a.effort != "none" or family not in NO_EFFORT_NONE:
        body["reasoning"] = {"effort": a.effort}
    if a.web:
        body["tools"] = [{"type": "web_search"}]
    if a.max_output:
        body["max_output_tokens"] = a.max_output

    r = requests.post(API, headers=headers, json=body, timeout=180)
    if r.status_code >= 400:
        sys.exit(f"HTTP {r.status_code}: {r.text[:1500]}")
    resp = r.json()
    rid = resp["id"]
    print(f"started {rid} ({a.model}, effort {a.effort}{', web' if a.web else ''})", flush=True)

    t0 = time.time()
    while resp.get("status") in ("queued", "in_progress"):
        time.sleep(15)
        try:
            resp = requests.get(f"{API}/{rid}", headers=headers, timeout=120).json()
        except requests.RequestException as e:  # a dropped poll is not a failed job; keep waiting
            print(f"poll error: {e}", flush=True)
            continue
        print(f"{int(time.time() - t0)}s {resp.get('status')}", flush=True)

    u = resp.get("usage") or {}
    pin, pout = PRICE[family]
    cost = u.get("input_tokens", 0) / 1e6 * pin + u.get("output_tokens", 0) / 1e6 * pout
    searches = sum(1 for o in resp.get("output", []) if o.get("type") == "web_search_call")
    stamp = dt.datetime.now()
    with LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"time": stamp.isoformat(timespec="seconds"), "id": rid, "model": a.model, "effort": a.effort,
                            "status": resp.get("status"), "input_tokens": u.get("input_tokens"), "output_tokens": u.get("output_tokens"),
                            "web_searches": searches, "usd_tokens": round(cost, 4), "cwd": os.getcwd()}) + "\n")

    if resp.get("status") != "completed":
        sys.exit(f"status {resp.get('status')}: {json.dumps(resp.get('error') or resp.get('incomplete_details'))} (~US${cost:.2f} billed)")

    text = "".join(c.get("text", "") for o in resp.get("output", []) if o.get("type") == "message"
                   for c in o.get("content", []) if c.get("type") == "output_text")
    slug = re.sub(r"[^a-z0-9]+", "-", prompt[:50].lower()).strip("-") or "answer"
    out = a.out or OUT_DIR / f"{stamp:%Y%m%d-%H%M%S}-{slug}.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    reasoning = (u.get("output_tokens_details") or {}).get("reasoning_tokens")
    head = (f"<!-- {a.model}, effort {a.effort}, {stamp:%Y-%m-%d %H:%M}; in {u.get('input_tokens')} / out {u.get('output_tokens')} tokens "
            f"(reasoning {reasoning}); {searches} web searches; ~US${cost:.2f} + search fees; response {rid} -->\n\n")
    out.write_text(head + text, encoding="utf-8")
    print(f"wrote {out}  ~US${cost:.2f} (+{searches} searches)")


if __name__ == "__main__":
    main()
