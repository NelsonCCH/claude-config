"""Quality gate on the one image that goes into image-to-3D (Tripo is the expensive step, so an
image must pass this before any Tripo call; retries happen at the cheap image stage). Free and local.

    python <skill>/scripts/input_gate.py <image> --what "<object description>" [--label none|printed] [--json]

Checks (each: ok + value; FAIL_ON decides which ones block):
  resolution  longest side >= 1024 px
  background  a clean cut-out: real alpha (concepts) or a near-white background connected to the border (store
              photos), covering >= 5% of the frame, with a clear border (>= 95% of border samples background)
  single      one object: one connected component of the mask holds >= 97% of the object pixels
  margin      the whole object in frame: bbox >= 2% of the frame from every edge
  sharpness   variance of the Laplacian inside the eroded mask, at 1024 px (blurry inputs give noisy geometry)
  vlm_object  local VLM (ollama qwen2.5vl:7b) answers yes to "does this show <what>?"; its own short naming is logged
  vlm_alone   VLM: the object alone on a plain background (no water splash, hands, plates, other items)
  vlm_text    VLM: no printed text on an object whose label is "none" (concepts must not invent lettering)
  vlm_view    VLM: three-quarter view from slightly above (logged only: store photos are straight fronts by design)
Thresholds were set on the inputs of earlier trials (bad examples: the splash fish,
the black-background bag shot, lifestyle photos).
"""
import base64
import io
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

VLM = "qwen2.5vl:7b"
OLLAMA = "http://localhost:11434/api/generate"
MIN_SIDE = 1024
MIN_SHARP = 40.0
FAIL_ON = ["resolution", "background", "single", "margin", "sharpness", "vlm_object", "vlm_alone", "vlm_text"]


def mask_of(path: Path) -> tuple[np.ndarray, np.ndarray, str]:
    """(rgb, object mask, how): alpha when the image has real alpha, else near-white flood fill from the border."""
    im = Image.open(path)
    if im.mode in ("RGBA", "LA", "PA"):
        a = np.asarray(im.convert("RGBA"))
        if (a[..., 3] < 16).mean() > 0.02:
            return a[..., :3].copy(), a[..., 3] >= 128, "alpha"
    rgb = np.asarray(im.convert("RGB")).copy()
    white = (rgb.min(2) >= 242).astype(np.uint8)
    pad = np.pad(white, 1, constant_values=1)
    ff = np.zeros((pad.shape[0] + 2, pad.shape[1] + 2), np.uint8)
    cv2.floodFill(pad, ff, (0, 0), 2)
    bg = cv2.morphologyEx((pad[1:-1, 1:-1] == 2).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    return rgb, bg == 0, "white-background flood fill"


def _ask(img: Image.Image, q: str) -> str:
    import requests
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=90)
    r = requests.post(OLLAMA, json={"model": VLM, "prompt": q, "images": [base64.b64encode(buf.getvalue()).decode()],
                                    "stream": False, "options": {"temperature": 0}}, timeout=300)
    r.raise_for_status()
    return r.json()["response"].strip()


def _yes(s: str) -> bool:
    return s.lower().lstrip(" *\"'").startswith("yes")


def gate(path: Path, what: str, label: str = "none") -> dict:
    rgb, m, how = mask_of(path)
    h, w = m.shape
    res = {"image": str(path), "mask": how, "checks": {}}
    C = res["checks"]
    C["resolution"] = {"ok": max(w, h) >= MIN_SIDE, "value": [w, h]}
    border = np.r_[m[0], m[-1], m[:, 0], m[:, -1]]
    bg_frac, border_bg = float(1 - m.mean()), float(1 - border.mean())
    C["background"] = {"ok": bg_frac >= 0.05 and border_bg >= 0.95, "value": {"background_share": round(bg_frac, 3),
                                                                             "border_background": round(border_bg, 3)}}
    n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8)
    areas = sorted(st[1:, cv2.CC_STAT_AREA], reverse=True)
    big = areas[0] / max(sum(areas), 1) if areas else 0.0
    C["single"] = {"ok": big >= 0.97, "value": {"largest_share": round(float(big), 4),
                                                "parts_over_0.5pct": int(sum(a >= 0.005 * sum(areas) for a in areas))}}
    ys, xs = np.where(m)
    mg = min(xs.min(), ys.min(), w - 1 - xs.max(), h - 1 - ys.max()) if len(xs) else 0
    C["margin"] = {"ok": mg >= 0.02 * max(w, h), "value": int(mg)}
    s = 1024 / max(w, h)
    g = cv2.cvtColor(cv2.resize(rgb, (round(w * s), round(h * s)), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY)
    mm = cv2.erode(cv2.resize(m.astype(np.uint8), (g.shape[1], g.shape[0]), interpolation=cv2.INTER_NEAREST),
                   np.ones((9, 9), np.uint8)).astype(bool)
    sharp = float(cv2.Laplacian(g, cv2.CV_64F)[mm].var()) if mm.any() else 0.0
    C["sharpness"] = {"ok": sharp >= MIN_SHARP, "value": round(sharp, 1)}
    # VLM checks on the image composited on mid grey (what Tripo sees after its own cut-out), 768 px
    show = Image.fromarray(np.where(m[..., None], rgb, 200).astype(np.uint8)) if how == "alpha" else Image.fromarray(rgb)
    show.thumbnail((768, 768))
    try:
        name = _ask(show, "Name the main object in this photo in at most eight words.")
        a1 = _ask(show, f"Does this image show {what}? Answer yes or no, then give a reason in a few words.")
        a2 = _ask(show, "Look only at the real scene, not at pictures printed on packaging. Is there exactly one "
                        "physical item (or one pack), alone on a plain empty background, with nothing else in the "
                        "scene (no water splash, no hands, no plate or tray, no second item)? Answer yes or no.")
        C["vlm_object"] = {"ok": _yes(a1), "value": {"named": name, "answer": a1}}
        C["vlm_alone"] = {"ok": _yes(a2), "value": a2}
        if label == "none":
            a3 = _ask(show, "Is there any readable printed text, letters or numbers on the object? Answer yes or no.")
            C["vlm_text"] = {"ok": not _yes(a3), "value": a3}
        a4 = _ask(show, "Is the object seen from a three-quarter angle (its front and one side both visible, camera "
                        "slightly above), rather than straight from the front, side or top? Answer yes or no.")
        C["vlm_view"] = {"ok": _yes(a4), "value": a4, "info_only": True}
    except Exception as e:  # noqa: BLE001 - no VLM means the gate cannot pass: say why
        C["vlm_object"] = {"ok": False, "value": f"VLM unavailable: {type(e).__name__}: {e}"}
    res["failed"] = [k for k in FAIL_ON if k in C and not C[k]["ok"]]
    res["pass"] = not res["failed"]
    res["vlm"] = VLM
    return json.loads(json.dumps(res, default=lambda o: o.item() if hasattr(o, "item") else str(o)))  # numpy -> json


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("images", nargs="+")
    ap.add_argument("--what", required=True)
    ap.add_argument("--label", default="none")
    a = ap.parse_args()
    for p in a.images:
        r = gate(Path(p), a.what, a.label)
        print(json.dumps({"image": Path(p).name, "pass": r["pass"], "failed": r["failed"],  # ascii: Windows console
                          **{k: v["value"] for k, v in r["checks"].items()}}))


if __name__ == "__main__":
    main()
