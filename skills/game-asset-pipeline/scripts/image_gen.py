"""Paid image generation (OpenAI; Gemini kept for reference) with optional reference images. Every call is logged to
the spend ledger (<skill>/scripts/ledger.py) and refused before it could take the ledger past --budget-usd.

  # one image (OpenAI, pinned snapshot by default; no --ref -> /images/generations, with --ref -> /images/edits)
  python <skill>/scripts/image_gen.py --provider openai --item soy_sauce --prompt-file p.txt \
      --out assets/work/x/soy_sauce.png --trial style_t1 --budget-usd 0.6 --budget-scope style_t1 \
      --size 1024x1536 --quality low
  # a batch of jobs (JSON list, see run_jobs); estimates the whole batch first and checks it against the cap
  python <skill>/scripts/image_gen.py --jobs jobs.json --trial style_t1 --budget-usd 0.6 --budget-scope style_t1

Writes the image plus <out>.json (prompt, model, params, refs, usage, est cost, request id, alpha check, and any
`meta` the caller passes: style_id@version, template, object, anchor hashes). Never retries: a failure is logged with
`retryable` (True only for 429/5xx/timeouts, never for moderation_blocked / image_generation_user_error) and the
caller decides. Before the first paid call of a process it runs <skill>/scripts/check_models.py (free model lists) and
refuses if the pinned model is gone. Keys come from ~/.config/kukumari/api_keys.env at runtime.

Endpoints (docs read 2026-10-05, references/image_apis.md):
  OpenAI: POST /v1/images/generations (JSON) or /v1/images/edits (multipart, image[] = references); explicit
          size / quality / background / output_format=png / n=1; returns b64_json and a usage block.
  Gemini: POST generativelanguage.googleapis.com/v1beta/models/{model}:generateContent; output is JPEG only
          (references/image_apis.md), saved as .jpg. Not used going forward (a 34-image trial picked OpenAI).
"""
import argparse
import base64
import io
import json
import math
import re
import sys
import time
from pathlib import Path

import requests
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ledger  # noqa: E402

TIMEOUT_S = 300
PINNED_OPENAI = "gpt-image-2.5-flare-2026-09-08"  # references/image_apis.md trap 2: never the moving alias
DATED = re.compile(r"-\d{4}-\d{2}-\d{2}$")
# OpenAI error codes that fail again unchanged: never auto-retry (references/image_apis.md 1.6).
NEVER_RETRY = {"moderation_blocked", "image_generation_user_error", "content_policy_violation", "insufficient_quota",
               "billing_hard_limit_reached", "invalid_request_error"}
GEMINI_CEILING_USD = {"1K": 0.08, "2K": 0.12, "4K": 0.18}
MIME = {".png": "image/png", ".webp": "image/webp", ".jpg": "image/jpeg", ".jpeg": "image/jpeg"}
OUT_BASE = {"low": 16, "medium": 24, "high": 48, "xhigh": 64, "max": 96}  # GPT Image 2.5 calculator [GC]

_models_checked = False


def openai_out_tokens(size: str, quality: str) -> int:
    """Image output tokens from the guide's calculator (openai_images.md 1.4; matched our measured 439 at medium 1024²)."""
    w, h = (int(v) for v in size.split("x"))
    base = OUT_BASE[quality]
    u = round(base / (max(w, h) / min(w, h)))
    return math.ceil(base * u * (2e6 + w * h) / 4e6)


def estimate_openai(model: str, prompt: str, refs: list, size: str, quality: str, batch: bool = False) -> float:
    """Pre-call ceiling: calculator output + generous text (chars/3) + 1,000 tokens per reference, plus 25%."""
    p = ledger.price_for(model, batch)
    usd = (openai_out_tokens(size, quality) * p["out_image"] + len(prompt) / 3 * p["in_text"]
           + 1000 * len(refs) * p["in_image"]) / 1e6
    return round(usd * 1.25, 6)


def cost_openai(model: str, usage: dict, batch: bool = False) -> float:
    """Documented fields (openai_images.md 1.5): text and image input separately, image output only (text output
    is unbilled on 2.5). Falls back to the totals when a details block is missing."""
    p = ledger.price_for(model, batch)
    det_in = usage.get("input_tokens_details") or {}
    det_out = usage.get("output_tokens_details") or {}
    in_img = det_in.get("image_tokens", 0)
    in_txt = det_in.get("text_tokens", usage.get("input_tokens", 0) - in_img)
    out_img = det_out.get("image_tokens", usage.get("output_tokens", 0))
    return (in_txt * p["in_text"] + in_img * p["in_image"] + out_img * p["out_image"]) / 1e6


def cost_gemini(model: str, usage: dict) -> float:
    """references/image_apis.md 4.1: unlabelled candidate tokens and any residual bill at the IMAGE rate (H2)."""
    p = ledger.price_for(model)
    det = usage.get("candidatesTokensDetails", [])
    img_out = sum(d.get("tokenCount", 0) for d in det if d.get("modality") == "IMAGE")
    txt_out = sum(d.get("tokenCount", 0) for d in det if d.get("modality") == "TEXT")
    cand = usage.get("candidatesTokenCount", 0)
    thoughts = usage.get("thoughtsTokenCount", 0)
    unlabelled = max(cand - img_out - txt_out, 0)
    residual = max(usage.get("totalTokenCount", 0) - usage.get("promptTokenCount", 0)
                   - usage.get("toolUsePromptTokenCount", 0) - cand - thoughts, 0)
    return (usage.get("promptTokenCount", 0) * p["in_text_image"] + (img_out + unlabelled + residual) * p["out_image"]
            + (txt_out + thoughts) * p["out_text_thinking"]) / 1e6


def check_alpha(img_bytes: bytes) -> dict:
    """A painted checkerboard is not transparency: decode and look (openai_images.md trap 11). Also records how close
    the object comes to the frame edge (whole-in-frame check, informational)."""
    im = Image.open(io.BytesIO(img_bytes))
    res = {"mode": im.mode, "size": list(im.size)}
    if im.mode not in ("RGBA", "LA", "PA"):
        return {**res, "ok": False, "why": f"no alpha channel (mode {im.mode})"}
    a = im.convert("RGBA").getchannel("A")
    w, h = a.size
    hist = a.histogram()
    res["zero_alpha_frac"] = round(hist[0] / (w * h), 4)
    border = [a.getpixel((x, y)) for x in range(0, w, 4) for y in (0, h - 1)] + \
             [a.getpixel((x, y)) for y in range(0, h, 4) for x in (0, w - 1)]
    res["border_clear_frac"] = round(sum(v < 16 for v in border) / len(border), 4)
    bbox = a.point(lambda v: 255 if v >= 16 else 0).getbbox()
    res["bbox"] = list(bbox) if bbox else None
    res["edge_margin_px"] = min(bbox[0], bbox[1], w - bbox[2], h - bbox[3]) if bbox else None
    res["ok"] = res["zero_alpha_frac"] > 0.02 and res["border_clear_frac"] >= 0.95
    if not res["ok"]:
        res["why"] = "too few transparent pixels or an opaque border (painted background?)"
    return res


def _headers_of_interest(resp) -> dict:
    keep = {k.lower(): v for k, v in resp.headers.items()
            if k.lower().startswith("x-ratelimit") or k.lower() in ("x-request-id", "retry-after", "openai-processing-ms")}
    return keep


def _openai_error(resp, data) -> tuple[str, str, bool, dict]:
    err = data.get("error") or {}
    code = err.get("code") or err.get("type") or ""
    extra = {k: err[k] for k in ("type", "param", "moderation_details") if err.get(k)}
    if data.get("moderation_details"):
        extra["moderation_details"] = data["moderation_details"]
    retryable = resp.status_code in (429, 500, 502, 503, 504) and code not in NEVER_RETRY
    msg = f"HTTP {resp.status_code} {code}: {(err.get('message') or resp.text)[:400]}"
    return msg, code, retryable, extra


def call_openai(model, prompt, refs, size, quality, background, mask=None):
    """Returns (bytes|None, usage, err|None, billed, info). info = request id, rate-limit headers, error details.
    mask: a PNG with alpha, same size as refs[0]; alpha 0 = the area to repaint (edits only, openai_images.md 1.2)."""
    auth = {"Authorization": f"Bearer {ledger.load_key('OPENAI_API_KEY')}"}
    form = {"model": model, "prompt": prompt, "size": size, "quality": quality, "background": background,
            "output_format": "png", "n": 1, "moderation": "auto"}
    if refs:
        files = [("image[]", (r.name, r.read_bytes(), MIME[r.suffix.lower()])) for r in refs]
        if mask is not None:
            files.append(("mask", (Path(mask).name, Path(mask).read_bytes(), "image/png")))
        resp = requests.post("https://api.openai.com/v1/images/edits", data={k: str(v) for k, v in form.items()},
                             files=files, timeout=TIMEOUT_S, headers=auth)
    else:
        resp = requests.post("https://api.openai.com/v1/images/generations", json=form, timeout=TIMEOUT_S, headers=auth)
    hdr = _headers_of_interest(resp)
    info = {"request_id": hdr.pop("x-request-id", None), "ratelimit": hdr}
    try:
        data = resp.json()
    except ValueError:
        data = {}
    usage = data.get("usage", {})
    if resp.status_code != 200:
        msg, code, retryable, extra = _openai_error(resp, data)
        info.update({"error_code": code, "retryable": retryable, **extra})
        return None, usage, msg, resp.status_code >= 500, info
    info["retryable"] = False
    return base64.b64decode(data["data"][0]["b64_json"]), usage, None, True, info


def call_gemini(model, prompt, refs, size, aspect):
    parts = [{"text": prompt}]
    for r in refs:
        parts.append({"inline_data": {"mime_type": MIME[r.suffix.lower()], "data": base64.b64encode(r.read_bytes()).decode()}})
    body = {"contents": [{"role": "user", "parts": parts}],
            "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": aspect, "imageSize": size}}}
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    resp = requests.post(url, headers={"x-goog-api-key": ledger.load_key("GEMINI_API_KEY")}, json=body, timeout=TIMEOUT_S)
    data = resp.json() if resp.headers.get("content-type", "").startswith("application/json") else {}
    usage = data.get("usageMetadata", {})
    info = {"request_id": resp.headers.get("x-goog-request-id"), "retryable": resp.status_code in (429, 500, 503)}
    if resp.status_code != 200:
        return None, usage, f"HTTP {resp.status_code}: {resp.text[:400]}", resp.status_code >= 500, info
    info["retryable"] = False  # a 200 without an image must be fixed in the prompt, never retried as is
    for cand in data.get("candidates", []):
        for part in cand.get("content", {}).get("parts", []):
            blob = part.get("inline_data") or part.get("inlineData")
            if blob:
                info["mime_type"] = blob.get("mime_type") or blob.get("mimeType")
                info["finish_reason"] = cand.get("finishReason")
                return base64.b64decode(blob["data"]), usage, None, True, info
    reason = [c.get("finishReason") for c in data.get("candidates", [])] or data.get("promptFeedback")
    return None, usage, f"no image in response: {reason}", True, info  # 200 without image: tokens were still used


def preflight(model: str) -> None:
    """Once per process, before the first paid call: free model-list check. Refuses if the model is gone."""
    global _models_checked
    if _models_checked:
        return
    import check_models
    report = check_models.check(verbose=True)
    if model.startswith("gpt-image") and report.get("openai_image") is not None and model not in report["openai_image"]:
        raise SystemExit(f"MODEL: {model} is not in the account's /v1/models list any more; refusing")
    _models_checked = True


def generate(provider, model, item, prompt, refs, out, trial, budget_usd, budget_scope="",
             size=None, quality="medium", background="transparent", aspect="1:1", meta=None,
             allow_alias=False, skip_model_check=False, mask=None) -> dict:
    """One paid image. Returns the ledger row (ok True/False). Never retries. mask: inpainting mask for refs[0]
    (OpenAI edits; PNG with alpha, alpha 0 = repaint)."""
    refs = [Path(r) for r in refs]
    out = Path(out).resolve()  # relative paths crashed relative_to(ROOT) after a billed call, losing the ledger row
    if not out.is_relative_to(ledger.ROOT):
        raise SystemExit(f"--out must be inside the repo ({ledger.ROOT}), got {out}")
    if not model:
        if provider != "openai":
            raise SystemExit("--model is required for gemini")
        model = PINNED_OPENAI
    if provider == "openai" and not DATED.search(model) and not allow_alias:
        raise SystemExit(f"MODEL: {model!r} is a moving alias; pin a dated snapshot (e.g. {PINNED_OPENAI})")
    if provider == "gemini":
        size = size or "1K"
        params = {"image_size": size, "aspect_ratio": aspect, "n_refs": len(refs)}
        ceiling = GEMINI_CEILING_USD.get(size, 0.18)
    else:
        size = size or "1024x1024"
        params = {"size": size, "quality": quality, "background": background, "n_refs": len(refs),
                  "endpoint": "edits" if refs else "generations"}
        ceiling = estimate_openai(model, prompt, refs, size, quality)
        if mask is not None:  # a full-size canvas + its mask: book 3,000 input tokens each instead of 1,000 (inferred)
            if not refs:
                raise SystemExit("a mask needs the canvas as the first --ref")
            ceiling += 1.25 * (2000 * len(refs) + 3000) * ledger.price_for(model)["in_image"] / 1e6
            params["mask"] = True
    ledger.check_budget(budget_usd, ceiling, budget_scope)
    if not skip_model_check:
        preflight(model)
    t0 = time.time()
    try:
        if provider == "gemini":
            img, usage, err, billed, info = call_gemini(model, prompt, refs, size, aspect)
        else:
            img, usage, err, billed, info = call_openai(model, prompt, refs, size, quality, background, mask)
    except requests.RequestException as e:  # timeout or connection drop after sending: may still bill
        img, usage, err, billed, info = None, {}, f"{type(e).__name__}: {e}", True, {"retryable": True}
    latency = round(time.time() - t0, 2)
    cost = (cost_gemini if provider == "gemini" else cost_openai)(model, usage) if usage else None
    if cost is None and err and billed:  # no usage block but it may have billed: book the ceiling so the cap holds
        cost = ceiling
    checks = {}
    if img is not None:
        if provider == "gemini" and (info.get("mime_type") or "").endswith("jpeg"):
            out = out.with_suffix(".jpg")  # Gemini returns JPEG only; never JPEG bytes under a .png name
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(img)
        if provider == "openai" and background == "transparent":
            checks["alpha"] = check_alpha(img)
            if not checks["alpha"]["ok"]:
                err = f"alpha check failed: {checks['alpha'].get('why')}"
    ok = img is not None and not err
    row = ledger.append({
        "tool": "image_gen", "provider": provider, "model": model, "trial": trial, "item": item,
        "ok": ok, "error": err, "error_code": info.get("error_code"), "retryable": bool(info.get("retryable")),
        "may_have_billed": bool(err and billed), "latency_s": latency, "params": params, "usage": usage,
        "est_cost_usd": round(cost, 6) if cost is not None else None, "price_source": ledger.price_for(model)["source"],
        "request_id": info.get("request_id"), "ratelimit": info.get("ratelimit"),
        "moderation_details": info.get("moderation_details"), "checks": checks or None,
        "style": (meta or {}).get("style"), "outputs": [str(out.relative_to(ledger.ROOT))] if img else []})
    if img is not None:
        side = {"prompt": prompt, "refs": [str(r) for r in refs], **(meta or {}), **{k: row[k] for k in
                ("ts", "provider", "model", "trial", "item", "params", "usage", "est_cost_usd", "latency_s",
                 "request_id", "checks")}}
        out.with_suffix(".json").write_text(json.dumps(side, indent=2, ensure_ascii=False), encoding="utf-8")
    return row


def run_jobs(jobs: list, trial: str, budget_usd: float, budget_scope: str = "") -> list:
    """A paid batch, run synchronously. Each job: {item, prompt, out, size, quality, refs?, meta?, model?}.
    Estimates the whole batch and refuses up front if it would pass the cap; then one call at a time."""
    for j in jobs:
        j.setdefault("model", PINNED_OPENAI)
    est = sum(estimate_openai(j["model"], j["prompt"], j.get("refs", []), j["size"], j["quality"]) for j in jobs)
    print(f"batch: {len(jobs)} images, ceiling ~${est:.4f} (spent so far in '{budget_scope}': "
          f"${ledger.spent(budget_scope):.4f}, cap ${budget_usd:.2f})")
    ledger.check_budget(budget_usd, est, budget_scope)
    preflight(jobs[0]["model"])
    rows = []
    for j in jobs:
        row = generate("openai", j["model"], j["item"], j["prompt"], j.get("refs", []), j["out"], trial, budget_usd,
                       budget_scope, j["size"], j["quality"], j.get("background", "transparent"), meta=j.get("meta"))
        print(json.dumps({k: row[k] for k in ("item", "ok", "error", "est_cost_usd", "latency_s")}, ensure_ascii=False))
        rows.append(row)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", help="JSON list of jobs (see run_jobs); OpenAI only")
    ap.add_argument("--provider", choices=["gemini", "openai"], default="openai")
    ap.add_argument("--model", default=None, help=f"default {PINNED_OPENAI}")
    ap.add_argument("--allow-alias", action="store_true", help="permit an undated model alias (not for production)")
    ap.add_argument("--item")
    ap.add_argument("--prompt")
    ap.add_argument("--prompt-file")
    ap.add_argument("--ref", action="append", default=[])
    ap.add_argument("--out")
    ap.add_argument("--trial", required=True)
    ap.add_argument("--budget-usd", type=float, required=True)
    ap.add_argument("--budget-scope", default="", help="trial-id prefix the cap applies to (default: whole ledger)")
    ap.add_argument("--size")
    ap.add_argument("--quality", default="medium")
    ap.add_argument("--background", default="transparent")
    ap.add_argument("--aspect", default="1:1")
    a = ap.parse_args()
    if a.jobs:
        rows = run_jobs(json.loads(Path(a.jobs).read_text(encoding="utf-8")), a.trial, a.budget_usd, a.budget_scope)
        sys.exit(0 if all(r["ok"] for r in rows) else 1)
    if not (a.item and a.out and (a.prompt or a.prompt_file)):
        ap.error("--item, --out and --prompt/--prompt-file are required without --jobs")
    prompt = a.prompt if a.prompt is not None else Path(a.prompt_file).read_text(encoding="utf-8")
    row = generate(a.provider, a.model, a.item, prompt, a.ref, a.out, a.trial, a.budget_usd, a.budget_scope,
                   a.size, a.quality, a.background, a.aspect, allow_alias=a.allow_alias)
    print(json.dumps({k: row[k] for k in ("ok", "error", "retryable", "est_cost_usd", "latency_s", "request_id",
                                          "usage")}, ensure_ascii=False))
    sys.exit(0 if row["ok"] else 1)


if __name__ == "__main__":
    main()
