"""Summarise the shared spend ledger (assets/work/api/spend_log.jsonl) by provider/model, trial and day.

  python <skill>/scripts/spend_report.py [--trial PREFIX]

Columns: calls, ok, errors that may have billed, input/output tokens (from the providers' own usage blocks),
estimated USD and USD per successful image. Estimates only: reconcile against the providers' billing dashboards.
"""
import argparse
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ledger  # noqa: E402


def tokens(r):
    u = r.get("usage") or {}
    if "promptTokenCount" in u or "candidatesTokenCount" in u:  # Gemini usageMetadata
        return u.get("promptTokenCount", 0), u.get("candidatesTokenCount", 0) + u.get("thoughtsTokenCount", 0)
    return u.get("input_tokens", 0), u.get("output_tokens", 0)  # OpenAI usage


def table(title, rows, key):
    agg = defaultdict(lambda: [0, 0, 0, 0, 0, 0.0])
    for r in rows:
        a = agg[key(r)]
        tin, tout = tokens(r)
        a[0] += 1
        a[1] += bool(r.get("ok"))
        a[2] += bool(r.get("may_have_billed"))
        a[3] += tin
        a[4] += tout
        a[5] += r.get("est_cost_usd") or 0.0
    print(f"\n{title}")
    print(f"  {'group':<52} {'calls':>5} {'ok':>4} {'bill?err':>8} {'in_tok':>8} {'out_tok':>8} {'est_usd':>9} {'usd/img':>8}")
    for k, (n, ok, be, tin, tout, usd) in sorted(agg.items()):
        per = f"{usd / ok:.4f}" if ok else "-"
        print(f"  {k:<52} {n:>5} {ok:>4} {be:>8} {tin:>8} {tout:>8} {usd:>9.4f} {per:>8}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trial", default="", help="only rows whose trial id starts with this")
    a = ap.parse_args()
    rows = [r for r in ledger.rows() if r.get("trial", "").startswith(a.trial)]
    if not rows:
        print(f"no ledger rows ({ledger.LEDGER})")
        return
    table("By provider / model", rows, lambda r: f"{r['provider']} / {r['model']}")
    table("By trial / model", rows, lambda r: f"{r.get('trial')} / {r['model']}")
    table("By day (UTC)", rows, lambda r: r["ts"][:10])
    total = sum(r.get("est_cost_usd") or 0.0 for r in rows)
    print(f"\nTOTAL est ${total:.4f} over {len(rows)} calls (estimate; reconcile with provider billing dashboards)")


if __name__ == "__main__":
    main()
