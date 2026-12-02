"""Shared spend ledger for every paid API tool (image generation now, Tripo3D and others later).

One JSON object per line in assets/work/api/spend_log.jsonl (git-ignored). Each paid call appends exactly one row,
success or failure, so the ledger is the record of what we spent. Fields every tool writes:
  ts (UTC ISO), tool, provider, model, trial (run/trial id), item (what the call was for), ok, error,
  may_have_billed (an error after the request reached the provider, e.g. timeout / 5xx), latency_s,
  params (size, quality, ...), usage (the provider's own usage block, verbatim), units (credits etc. when a provider
  bills in its own units), est_cost_usd (computed from usage with PRICES), price_source, outputs (files written).
Our est_cost_usd is an estimate: reconcile it against the providers' billing dashboards.

Keys never go in here: tools read them at runtime from KEYS_FILE and pass nothing secret to append().
"""
import datetime as dt
import json
import os
from pathlib import Path

ROOT = Path(os.environ.get("GAME_ROOT") or Path.cwd()).resolve()  # skill copy: run from the game repo root (or set GAME_ROOT)
LEDGER = ROOT / "assets" / "work" / "api" / "spend_log.jsonl"
KEYS_FILE = Path.home() / ".config" / "kukumari" / "api_keys.env"

# USD per 1M tokens, standard (non-batch) tier. Read from the providers' pricing pages on 2026-10-05.
PRICES = {
    "gemini-3.1-flash-image": {"in_text_image": 0.50, "out_text_thinking": 3.00, "out_image": 60.00,
                               "source": "https://ai.google.dev/gemini-api/docs/pricing (2026-10-05): 1K image = "
                                         "1,120 tokens = $0.067"},
    "gpt-image-2.5": {"in_text": 5.00, "in_image": 8.00, "out_image": 30.00,
                      "batch": {"in_text": 2.50, "in_image": 4.00, "out_image": 15.00},
                      "source": "https://developers.openai.com/api/docs/pricing (2026-10-05): GPT Image 2.5; Batch "
                                "= half (references/image_apis.md 1.4)"},
    "gpt-image-2": {"in_text": 5.00, "in_image": 8.00, "out_image": 30.00,
                    "batch": {"in_text": 2.50, "in_image": 4.00, "out_image": 15.00},
                    "source": "https://developers.openai.com/api/docs/pricing (2026-10-05): GPT Image 2 priced "
                              "as 2.5 per token (IMAGE_GEN.md survey); Batch = half"},
}

# Providers that bill in their own credits: USD per credit, and the price list in credits per task.
CREDIT_PRICES = {
    "tripo": {"usd_per_credit": 0.01,
              "source": "Tripo3D: $20 = 2000 credits (a purchase); developers.tripo3d.ai/en/models/v3-1 and /p1 "
                        "(2026-10-05): H3.1 image-to-3D 20 + 10 standard texture (+20 detailed); P1 50 with standard "
                        "texture; detailed geometry +20, quad +5, smart_low_poly +10, generate_parts +20"},
}


def price_for(model: str, batch: bool = False) -> dict:
    """Longest PRICES key that prefixes the model id (gemini-3.1-flash-image-preview -> gemini-3.1-flash-image).
    batch=True returns the Batch-API rates (with the same source), and fails if the model has none recorded."""
    keys = [k for k in PRICES if model.startswith(k)]
    if not keys:
        raise KeyError(f"no price for model {model!r}; add it to <skill>/scripts/ledger.py PRICES with its source")
    p = PRICES[max(keys, key=len)]
    if not batch:
        return p
    if "batch" not in p:
        raise KeyError(f"no Batch price for model {model!r}; add a 'batch' entry to <skill>/scripts/ledger.py PRICES")
    return {**p["batch"], "source": p["source"] + " [batch rates]"}


def load_key(name: str) -> str:
    for line in KEYS_FILE.read_text(encoding="utf-8").splitlines():
        k, _, v = line.strip().partition("=")
        if k.strip() == name:
            return v.strip().strip('"').strip("'")
    raise KeyError(f"{name} not in {KEYS_FILE}")


def rows() -> list[dict]:
    if not LEDGER.exists():
        return []
    return [json.loads(line) for line in LEDGER.read_text(encoding="utf-8").splitlines() if line.strip()]


def spent(trial_prefix: str = "") -> float:
    return sum(r.get("est_cost_usd") or 0.0 for r in rows() if r.get("trial", "").startswith(trial_prefix))


def check_budget(budget_usd: float, next_est_usd: float, trial_prefix: str = "") -> None:
    """Refuse (raise) before a call that could take the ledger total past the cap."""
    total = spent(trial_prefix)
    if total + next_est_usd > budget_usd:
        raise SystemExit(f"BUDGET: ledger {trial_prefix or 'total'} ${total:.4f} + next call ~${next_est_usd:.4f} "
                         f"> cap ${budget_usd:.2f}; refusing")


def append(row: dict) -> dict:
    row = {"ts": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), **row}
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    with LEDGER.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return row
