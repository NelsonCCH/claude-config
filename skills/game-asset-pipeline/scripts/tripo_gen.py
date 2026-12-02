"""Tripo3D image-to-3D (API v3). Every task is logged to the shared spend ledger (<skill>/scripts/ledger.py) and refused
before it could take the ledger past --cap-credits for its trial prefix.

  python <skill>/scripts/tripo_gen.py balance
  python <skill>/scripts/tripo_gen.py gen --item soy_sauce --image photo.jpg --model v3.1-20260211 --tag h31 \
      --out-dir assets/work/tripo/raw --trial tripo --cap-credits 350 [--face-limit 10000] [--opt key=value]

process() runs the processing endpoints (/models/import, /models/texture) the same way; its caller is
<skill>/scripts/retex_t1.py.

Writes <out-dir>/<item>_<tag>.glb, the provider's preview <item>_<tag>_preview.<ext> and <item>_<tag>.json (request,
task record, balance before/after). Never retries: a failure is logged and returned, and the caller decides.
The key (TRIPO_API_KEY) is read from ~/.config/kukumari/api_keys.env at runtime and never written anywhere.

API (developers.tripo3d.ai, read 2026-10-05): base https://openapi.tripo3d.ai/v3, Bearer auth.
  POST /files (multipart "file") -> data.file_token;  POST /generation/image-to-model {input, model, ...} ->
  data.task_id;  GET /tasks/{id} -> data.{status queued|running|success|failed|cancelled, progress, output.model_url,
  output.rendered_image_url (URLs expire after ~5 min), credits_consumed};  GET /account/balance -> data.{balance,
  frozen}. Credits are frozen at creation and charged only on success.
Price (developers.tripo3d.ai/en/models/v3-1 and /p1, 2026-10-05; $20 = 2000 credits, so $0.01 per credit):
  H3.1 / H3.0 image-to-3D 20 credits, +10 standard texture (+20 detailed); P1 40, 50 standard texture, 60 detailed;
  add-ons (H only): detailed geometry +20, quad +5, smart_low_poly +10, generate_parts +20.
"""
import argparse
import json
import sys
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ledger  # noqa: E402

BASE = "https://openapi.tripo3d.ai/v3"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) game-asset-tripo-gen/1.0"  # Cloudflare rejects python-requests' UA
USD_PER_CREDIT = ledger.CREDIT_PRICES["tripo"]["usd_per_credit"]
PRICE_SOURCE = ledger.CREDIT_PRICES["tripo"]["source"]
POLL_S = 5
TIMEOUT_TASK_S = 900


def est_credits(model: str, p: dict) -> int:
    """Pre-call ceiling from the published price list (the ledger books the task's own credits_consumed afterwards)."""
    tex = p.get("texture", True) or p.get("pbr", True)
    tq = p.get("texture_quality", "standard")
    if model.startswith("P"):
        return 40 + (0 if not tex else 20 if tq == "detailed" else 10)
    c = 20 + (0 if not tex else {"standard": 10, "fast": 10, "detailed": 20, "extreme": 30}[tq])
    c += 20 * (p.get("geometry_quality") == "detailed") + 5 * bool(p.get("quad")) + 10 * bool(p.get("smart_low_poly"))
    return c + 20 * bool(p.get("generate_parts"))


def _h(json_body: bool = False) -> dict:
    h = {"Authorization": f"Bearer {ledger.load_key('TRIPO_API_KEY')}", "User-Agent": UA}
    if json_body:
        h["Content-Type"] = "application/json"
    return h


def _json(resp) -> dict:
    try:
        return resp.json()
    except ValueError:
        return {"code": -1, "message": f"HTTP {resp.status_code}: {resp.text[:300]}"}


def balance() -> dict:
    d = _json(requests.get(f"{BASE}/account/balance", headers=_h(), timeout=30))
    if d.get("code") != 0:
        raise RuntimeError(f"balance: {d.get('code')} {d.get('message')}")
    return d["data"]


def spent_credits(trial_prefix: str) -> float:
    return sum((r.get("units") or {}).get("credits", 0) or 0 for r in ledger.rows()
               if r.get("provider") == "tripo" and r.get("trial", "").startswith(trial_prefix))


def gen(item: str, image: Path, model: str, tag: str, out_dir: Path, trial: str, cap_credits: float,
        cap_scope: str, params: dict) -> dict:
    est = est_credits(model, params)
    used = spent_credits(cap_scope)
    if used + est > cap_credits:
        raise SystemExit(f"BUDGET: ledger {cap_scope} {used} credits + next ~{est} > cap {cap_credits}; refusing")
    out_dir = out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = out_dir / f"{item}_{tag}"
    bal0 = balance()
    t0 = time.time()
    err, billed, task, outputs, task_id = None, False, {}, [], None
    try:
        with image.open("rb") as fh:
            up = _json(requests.post(f"{BASE}/files", headers=_h(), files={"file": (image.name, fh)}, timeout=120))
        if up.get("code") != 0:
            raise RuntimeError(f"upload: {up.get('code')} {up.get('message')}")
        body = {"input": up["data"]["file_token"], "model": model, **params}
        cr = _json(requests.post(f"{BASE}/generation/image-to-model", headers=_h(True), json=body, timeout=60))
        if cr.get("code") != 0:
            raise RuntimeError(f"create: {cr.get('code')} {cr.get('message')} {cr.get('suggestion', '')}")
        task_id = cr["data"]["task_id"]
        billed = True  # credits are frozen from here; charged only on success
        print(f"[tripo] {item} {tag}: {task_id} created", flush=True)
        while True:
            time.sleep(POLL_S)
            q = _json(requests.get(f"{BASE}/tasks/{task_id}", headers=_h(), timeout=30))
            task = q.get("data") or {}
            st = task.get("status")
            if st in ("success", "failed", "cancelled", "banned", "expired", "unknown"):
                break
            if time.time() - t0 > TIMEOUT_TASK_S:
                raise TimeoutError(f"task {task_id} still {st} after {TIMEOUT_TASK_S} s")
        if st != "success":
            billed = False
            raise RuntimeError(f"task {st}: {task.get('error_code')} {task.get('error_message')}")
        out = task.get("output") or {}
        r = requests.get(out["model_url"], headers={"User-Agent": UA}, timeout=300)
        r.raise_for_status()
        stem.with_suffix(".glb").write_bytes(r.content)
        outputs.append(stem.with_suffix(".glb"))
        if out.get("rendered_image_url"):
            r = requests.get(out["rendered_image_url"], headers={"User-Agent": UA}, timeout=120)
            if r.ok:
                ext = {"image/png": ".png", "image/jpeg": ".jpg"}.get(r.headers.get("content-type", ""), ".webp")
                p = out_dir / f"{item}_{tag}_preview{ext}"
                p.write_bytes(r.content)
                outputs.append(p)
    except (requests.RequestException, RuntimeError, TimeoutError, KeyError) as e:
        err = f"{type(e).__name__}: {e}"
    latency = round(time.time() - t0, 2)
    try:
        bal1 = balance()
    except (requests.RequestException, RuntimeError) as e:
        bal1 = {"error": str(e)}
    credits = task.get("credits_consumed")
    if credits is None and billed:  # unknown outcome after creation: book the ceiling so the cap holds
        credits = est
    credits = float(credits or 0)
    usage = {k: task.get(k) for k in ("task_id", "type", "status", "progress", "credits_consumed", "created_at",
                                      "completed_at", "error_code", "error_message") if k in task}
    row = ledger.append({
        "tool": "tripo_gen", "provider": "tripo", "model": model, "trial": trial, "item": item,
        "ok": err is None, "error": err, "may_have_billed": bool(err and billed), "latency_s": latency,
        "params": {"tag": tag, "input": str(image.name), **params}, "usage": usage,
        "units": {"credits": credits, "credits_est": est, "balance_before": bal0, "balance_after": bal1},
        "est_cost_usd": round(credits * USD_PER_CREDIT, 4), "price_source": PRICE_SOURCE,
        "outputs": [str(p.relative_to(ledger.ROOT)) for p in outputs]})
    side = {"request": {"model": model, "image": str(image), **params}, "task": task, **{k: row[k] for k in
            ("ts", "trial", "item", "ok", "error", "latency_s", "units", "est_cost_usd")}}
    stem.with_suffix(".json").write_text(json.dumps(side, indent=2, ensure_ascii=False), encoding="utf-8")
    return row


# ---------------------------------------------------------------- processing tasks: /models/import, /models/texture
# developers.tripo3d.ai/en/docs/models-texture(.md) and models-import, read 2026-10-05. Texture: input = task_id,
# file_token or URL of a GLB/GLTF/FBX/OBJ/STL <= 150 MB; texture_prompt = exactly one of text (+ optional style_image) /
# image / images[4: front, left, back, right]; model default v3.0-20250812. Price (pricing page): texture fast /
# standard / HD / 8K = 10 / 10 / 20 / 30. Import has no published price: the pre-call ceiling assumes 10 and the ledger
# books the task's own credits_consumed.
EST_TEXTURE = {"fast": 10, "standard": 10, "detailed": 20, "extreme": 30}
EST_IMPORT = 10


def upload(path: Path) -> str:
    with Path(path).open("rb") as fh:
        up = _json(requests.post(f"{BASE}/files", headers=_h(), files={"file": (Path(path).name, fh)}, timeout=300))
    if up.get("code") != 0:
        raise RuntimeError(f"upload {Path(path).name}: {up.get('code')} {up.get('message')}")
    return up["data"]["file_token"]


def process(endpoint: str, body: dict, item: str, tag: str, out_dir: Path, trial: str, cap_credits: float,
            cap_scope: str, est: float, model: str = "", note: dict | None = None) -> dict:
    """One paid processing task (e.g. "models/texture", "models/import"): cap check, create, poll, download every
    output URL at once (they expire), one ledger row. Never retries."""
    used = spent_credits(cap_scope)
    if used + est > cap_credits:
        raise SystemExit(f"BUDGET: ledger {cap_scope} {used} credits + next ~{est} > cap {cap_credits}; refusing")
    out_dir = Path(out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = out_dir / f"{item}_{tag}"
    bal0 = balance()
    t0 = time.time()
    err, billed, task, outputs, st = None, False, {}, [], None
    try:
        cr = _json(requests.post(f"{BASE}/{endpoint}", headers=_h(True), json=body, timeout=60))
        if cr.get("code") != 0:
            raise RuntimeError(f"create: {cr.get('code')} {cr.get('message')} {cr.get('suggestion', '')}")
        task_id = cr["data"]["task_id"]
        billed = True
        print(f"[tripo] {endpoint} {item} {tag}: {task_id} created", flush=True)
        while True:
            time.sleep(POLL_S)
            q = _json(requests.get(f"{BASE}/tasks/{task_id}", headers=_h(), timeout=30))
            task = q.get("data") or {}
            st = task.get("status")
            if st in ("success", "failed", "cancelled", "banned", "expired", "unknown"):
                break
            if time.time() - t0 > TIMEOUT_TASK_S:
                raise TimeoutError(f"task {task_id} still {st} after {TIMEOUT_TASK_S} s")
        if st != "success":
            billed = False
            raise RuntimeError(f"task {st}: {task.get('error_code')} {task.get('error_message')}")
        for k, url in (task.get("output") or {}).items():
            if not (isinstance(url, str) and url.startswith("http")):
                continue
            r = requests.get(url, headers={"User-Agent": UA}, timeout=300)
            r.raise_for_status()
            ext = Path(url.split("?")[0]).suffix or {"image/png": ".png", "image/jpeg": ".jpg"}.get(
                r.headers.get("content-type", ""), ".bin")
            p = stem.with_suffix(ext) if k == "model_url" else out_dir / f"{item}_{tag}_{k.removesuffix('_url')}{ext}"
            p.write_bytes(r.content)
            outputs.append(p)
    except (requests.RequestException, RuntimeError, TimeoutError, KeyError) as e:
        err = f"{type(e).__name__}: {e}"
    latency = round(time.time() - t0, 2)
    try:
        bal1 = balance()
    except (requests.RequestException, RuntimeError) as e:
        bal1 = {"error": str(e)}
    credits = task.get("credits_consumed")
    if credits is None and billed:
        credits = est
    credits = float(credits or 0)
    usage = {k: task.get(k) for k in ("task_id", "type", "status", "progress", "credits_consumed", "created_at",
                                      "completed_at", "error_code", "error_message") if k in task}
    row = ledger.append({
        "tool": "tripo_gen", "provider": "tripo", "model": model or endpoint, "trial": trial, "item": item,
        "ok": err is None, "error": err, "may_have_billed": bool(err and billed), "latency_s": latency,
        "params": {"tag": tag, "endpoint": endpoint, **body, **(note or {})}, "usage": usage,
        "units": {"credits": credits, "credits_est": est, "balance_before": bal0, "balance_after": bal1},
        "est_cost_usd": round(credits * USD_PER_CREDIT, 4), "price_source": PRICE_SOURCE,
        "outputs": [str(p.relative_to(ledger.ROOT)) for p in outputs]})
    side = {"request": {"endpoint": endpoint, **body, **(note or {})}, "task": task, **{k: row[k] for k in
            ("ts", "trial", "item", "ok", "error", "latency_s", "units", "est_cost_usd", "outputs")}}
    stem.with_suffix(".json").write_text(json.dumps(side, indent=2, ensure_ascii=False), encoding="utf-8")
    return row


def _val(s: str):
    try:
        return json.loads(s)
    except ValueError:
        return s


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("balance")
    g = sub.add_parser("gen")
    g.add_argument("--item", required=True)
    g.add_argument("--image", required=True)
    g.add_argument("--model", default="v3.1-20260211")
    g.add_argument("--tag", required=True, help="file suffix for this setting, e.g. h31 or p1_1500")
    g.add_argument("--out-dir", required=True)
    g.add_argument("--trial", required=True)
    g.add_argument("--cap-credits", type=float, required=True)
    g.add_argument("--cap-scope", default=None, help="trial-id prefix the cap applies to (default: --trial)")
    g.add_argument("--face-limit", type=int)
    g.add_argument("--texture-quality", default="standard")
    g.add_argument("--opt", action="append", default=[], help="extra request field key=value (JSON value)")
    a = ap.parse_args()
    if a.cmd == "balance":
        print(json.dumps(balance()))
        return
    params = {"texture": True, "pbr": True, "texture_quality": a.texture_quality}
    if a.face_limit:
        params["face_limit"] = a.face_limit
    for kv in a.opt:
        k, _, v = kv.partition("=")
        params[k] = _val(v)
    row = gen(a.item, Path(a.image), a.model, a.tag, Path(a.out_dir), a.trial, a.cap_credits, a.cap_scope or a.trial,
              params)
    print(json.dumps({k: row[k] for k in ("ok", "error", "latency_s", "units", "est_cost_usd")}, ensure_ascii=False))
    sys.exit(0 if row["ok"] else 1)


if __name__ == "__main__":
    main()
