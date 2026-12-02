# Image APIs for game assets: working notes

As of 2026-10. Re-check model ids and prices before a large batch.

## OpenAI gpt-image (the default that won a trial)

- Model: `gpt-image-2.5` ("flare"). Pin the **dated snapshot** (e.g. `gpt-image-2.5-flare-2026-09-08`) for a whole
  asset set: a set half-made on one snapshot and finished on another loses its consistency.
- Endpoints: `POST /v1/images/generations` (prompt only) and `POST /v1/images/edits` (prompt + up to 16 input
  images as references or the image to edit; optional `mask` applies to the first image, needs alpha, and is only
  guidance, not an exact boundary).
- Always send explicit `size` and `quality` (`low` / `medium` / `high` / `xhigh`). Medium at 1024 px was ~$0.021 with
  three small references; high ~$0.05; xhigh ~$0.09. Priced by tokens ($30 per 1M output tokens); large reference
  images cost input tokens (omit `input_fidelity` on 2.x: input is always high fidelity).
- `background=transparent` returns real alpha (PNG/WebP). **A background described in the prompt overrides it**;
  verify alpha in code (mode RGBA, real zero-alpha pixels) - a painted checkerboard passes a glance.
- Batch API = half price, results within 24 h. Pilot ~10 synchronously first.
- Never auto-retry `moderation_blocked` or `image_generation_user_error` (fail again unchanged). A retry after a
  timeout may double-bill.
- A Responses-API image tool call without an explicit `model` may run an older default model.
- Our estimate ran ~20% above the actual OpenAI bill; reconcile against the dashboard.

## Google Gemini image ("Nano Banana")

- `gemini-3.1-flash-image` via `generateContent` (header `x-goog-api-key`): ~$0.067 per 1K image ($0.034 batch);
  `gemini-3-pro-image` ~$0.134. The free tier has no image models.
- Up to 10 object references + 3 style references per call (the only real "style slots" among the big APIs).
- Opaque output only (needs background removal) and a SynthID watermark.
- In our trial it was more detailed but drifted between objects and between tries of the same object, rendered more
  realistically, and cost ~3x OpenAI. Our token-based estimate was ~34% under Google's bill (thinking / unlabelled
  tokens bill at the image rate) - reconcile.
- Possible uses: turnaround sheets for multiview-to-3D, cleaning a real photo into a three-quarter shot.

## Others surveyed (not used)

- Recraft V4: `style_id` from 1-10 images ($0.005), then ~$0.035 per image; background removal $0.01 in the same API.
  The only persistent style code. Leans illustration/vector.
- FLUX.2 pro (~$0.03-0.05 with references), strong on materials and exact colour.
- Scenario / Krea / FLUX LoRA: train a style from 10-30 images; the escalation path when prompting cannot hold
  hundreds of assets in one look.
- Midjourney: no official API and its terms ban automation. Hand-made anchor images at most.

## Prompting that held a set together

- Store prompt parts as data, render a fixed labelled plain-text template: scene / subject / key details /
  constraints. Format (JSON vs prose) did not matter; a stable, skimmable template did.
- gpt-image 2.5 is literal: every shared line applies to every object. Object-only features ("has a printed label")
  go only in that object's block, or everything gets labels.
- Visual facts beat adjectives ("overcast daylight, brushed aluminium, chipped paint", not "stunning").
- Consistency comes from reuse, not description: one verbatim style paragraph + the same 2-3 approved anchor images
  on every call (each given a numbered role) + a "keep these traits, do not redesign" block + one change per
  iteration. Grid sheets (many objects in one image) and edit-from-an-approved-master hold a set even better.
- Camera angle is the weakest control: describe visible faces + elevation, or inherit the angle from a reference.
  Aspect ratio in the prompt is ignored; use the `size` parameter.
- For image-to-3D the image should be plain, not beautiful: one whole object, three-quarter view, flat even light,
  plain/transparent background, no depth of field, rim light or floating stickers.
- No image model writes reliable brand or product text. Real text comes from real photos.
