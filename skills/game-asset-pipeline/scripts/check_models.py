"""Free model-list check: has a provider shipped (or retired) a model since we last looked?

  python <skill>/scripts/check_models.py            # print the diff against <skill>/scripts/known_models.json
  python <skill>/scripts/check_models.py --update   # accept the current lists as known (commit the JSON)

Sources, both free (no credits, no paid call):
- OpenAI: GET /v1/models with our key, ids containing "image" or "dall-e".
- Tripo: there is no model-list endpoint in the API (references/tripo3d_api.md), so the version ids are read from the
  public docs pages (.md versions) that list them: image-to-model standard and P series, models-and-versions, and
  the changelog. Ids look like v3.1-20260211, P1-20260311, or aliases like tripo-v3.1.

A NEW MODEL line means: read the provider's docs (openai_images.md 5 / tripo3d.md 6) before the next level, and decide
whether to move snapshots (between levels only). A GONE line for a model we pin means stop. image_gen.py runs check()
before its first paid call; a failed fetch only warns.
"""
import argparse
import json
import re
import sys
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ledger  # noqa: E402

KNOWN = Path(__file__).resolve().parent / "known_models.json"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36"
TRIPO_PAGES = ["https://developers.tripo3d.ai/en/docs/generation-image-to-model/standard.md",
               "https://developers.tripo3d.ai/en/docs/generation-image-to-model/p.md",
               "https://developers.tripo3d.ai/en/docs/models-and-versions.md",
               "https://developers.tripo3d.ai/en/docs/changelog.md"]
TRIPO_ID = re.compile(r"\b(v\d\.\d-20\d{6}|P\d-20\d{6}|tripo-(?:v\d(?:\.\d)?|p\d))\b")


def openai_image_models() -> list[str]:
    r = requests.get("https://api.openai.com/v1/models", timeout=30,
                     headers={"Authorization": f"Bearer {ledger.load_key('OPENAI_API_KEY')}"})
    r.raise_for_status()
    return sorted(m["id"] for m in r.json()["data"] if "image" in m["id"] or "dall-e" in m["id"])


def tripo_models() -> list[str]:
    ids = set()
    for url in TRIPO_PAGES:
        r = requests.get(url, headers={"User-Agent": UA}, timeout=30)
        r.raise_for_status()
        ids |= set(TRIPO_ID.findall(r.text))
    if not ids:
        raise RuntimeError("no Tripo model ids found on the docs pages (page layout changed?)")
    return sorted(ids)


def check(verbose: bool = True) -> dict:
    """Returns {"openai_image": [...] | None, "tripo": [...] | None, "new": {...}, "gone": {...}, "errors": {...}}."""
    known = json.loads(KNOWN.read_text(encoding="utf-8")) if KNOWN.exists() else {}
    rep = {"new": {}, "gone": {}, "errors": {}}
    for key, fn in (("openai_image", openai_image_models), ("tripo", tripo_models)):
        try:
            cur = fn()
        except Exception as e:  # noqa: BLE001 - a failed free check must not block work; it is reported
            rep[key], rep["errors"][key] = None, f"{type(e).__name__}: {e}"
            if verbose:
                print(f"check_models: WARNING could not list {key}: {rep['errors'][key]}")
            continue
        rep[key] = cur
        old = set(known.get(key, []))
        rep["new"][key] = sorted(set(cur) - old)
        rep["gone"][key] = sorted(old - set(cur))
        if verbose:
            for m in rep["new"][key]:
                print(f"check_models: NEW MODEL ({key}): {m}  -> read the provider docs before the next level")
            for m in rep["gone"][key]:
                print(f"check_models: GONE ({key}): {m}")
            if not rep["new"][key] and not rep["gone"][key]:
                print(f"check_models: {key}: no change ({len(cur)} known)")
    return rep


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--update", action="store_true", help="write the current lists to known_models.json")
    a = ap.parse_args()
    rep = check()
    if a.update:
        if rep["errors"]:
            raise SystemExit(f"not updating: {rep['errors']}")
        import datetime as dt
        KNOWN.write_text(json.dumps({"_doc": "Known model ids; refresh with check_models.py --update after reading "
                                             "the docs for any NEW MODEL.", "checked": dt.date.today().isoformat(),
                                     "openai_image": rep["openai_image"], "tripo": rep["tripo"]}, indent=1) + "\n",
                         encoding="utf-8")
        print(f"wrote {KNOWN}")


if __name__ == "__main__":
    main()
