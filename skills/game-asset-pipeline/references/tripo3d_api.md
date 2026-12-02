# Tripo3D API: working notes

Read from the official developer docs on 2026-10-05 and confirmed by ~20 paid tasks. Re-check model ids and prices
before a big batch: they change. Every docs page has a raw Markdown copy at the same URL plus `.md`
(`https://developers.tripo3d.ai/en/docs/<page>.md`), which is the easiest way to re-read it.

## Basics

- Base `https://openapi.tripo3d.ai/v3`, header `Authorization: Bearer <TRIPO_API_KEY>`.
- **Cloudflare rejects the default python-requests User-Agent.** Send a browser-like UA.
- Envelope: `{"code": 0, "data": {...}}` on success; errors carry `code`, `message`, `suggestion`, `request_id`.
- Everything that produces something is an async task: POST returns `task_id`; poll `GET /v3/tasks/{id}` (or
  `POST /v3/tasks/list`, up to 100 ids). Statuses: queued, running, success, failed, cancelled, banned, expired.
- `input` is one string: a `file_token` (from `POST /v3/files` upload), a public URL, or an earlier `task_id`.
- **`output.model_url` is signed and expires in ~5 minutes.** Download the moment the task succeeds; re-fetch the
  task for a fresh URL. Tripo does not promise to keep outputs.
- 1 credit = $0.01. Credits never refund once bought: top up in small amounts while trialling.
- `GET /v3/account` (or the driver's `balance`) shows the balance, which already excludes frozen credits.

## Endpoints worth knowing

| Endpoint | Use | Credits (as seen) |
|---|---|---|
| `POST /generation/image-to-model` | one image -> textured GLB | 30 (v3.1, standard texture); +10 HD texture; +20 detailed geometry |
| `POST /generation/multiview-to-model` | `inputs: [{"front": ...}, {"back": ...}]` (front mandatory, >= 2 views, same lighting) | 30 |
| `POST /generation/image-to-multiview` | one front image -> front/left/back/right views; then feed its task_id to multiview-to-model | 10 |
| `POST /generation/text-to-model` | prompt -> model (has an internal image stage) | see pricing |
| `POST /models/texture` | re-texture an existing mesh (keeps vertices and your UVs) | 10 |
| `POST /models/import` | bring your own mesh in (then texture/rig it) | 0 |
| `rig-check` / `rig` / `retarget` | rigging and preset animations | 0 / 25 / 10 per animation |
| `mesh/segment` | parts | 40 |

## Models

Send the **dated id** (aliases risk a 400 or a silent default):
- H series: `v3.1-20260211` (best, default choice), `v3.0-20250812`.
- P series (designed low-poly topology): `P1-20260311` (`face_limit` 50-20,000; below ~250 faces quality drops),
  `P2-20260801` (preview, ~2.5x P1's price).
- Texture model can be pinned separately: `texture_version=v3.5-20260815` (adds `delight`, which removes baked-in
  lighting; careful, it can erase white print).

## A recipe that worked

```json
{"input": "<file_token>", "model": "v3.1-20260211", "texture": true, "pbr": true,
 "texture_quality": "standard", "face_limit": 10000,
 "texture_alignment": "original_image", "orientation": "align_image"}
```

- 90-126 s per task; ~9.6k triangles; three 2048 px maps (base colour JPEG, metallic-roughness JPEG, normal PNG).
- Y up, longest side normalised to 1, **front faces +X**. `auto_size=true` (free) returns metres, useful as a sanity
  check; scale from real dimensions yourself.
- The material comes with `metallicFactor` 1 or unset and Tripo often predicts metal on glossy things: **force
  metallic to 0** on import unless the object really is metal, or it renders dark grey.
- P1 at 1,500 faces (50 credits) looked the same as v3.1 + a local reduction to 1,500 (30 credits). Reduce locally.
- For characters to animate: neutral A/T pose input; `rig-check` (free) before `rig`; decimate before skinning,
  not after.

## Re-texture (`/models/texture`)

- Request: `{"input": <task_id or import id>, "model": "v3.0-20250812", "texture_prompt": {"text": ..., "style_image":
  {"file_token": ...}} | {"image": {"file_token": ...}}, "pbr": true, "texture_quality": "standard"}`. `text`, `image`
  and `images` are mutually exclusive.
- Never changes the mesh, keeps your UVs, one material per part. Paints in 3D, so no poster distortion or hard seam.
- The style image sets the palette; text barely steers (but colour words in text-only mode are taken literally).
- Invents what it cannot see (front repeated on the back). Brand print is not reliable on any route.
- Good for unprinted organic objects with a same-kind style image; poor for multi-part hard surfaces (one hue).
- It applies references as seen from +X: turn your mesh so its front is +X before import.

## Traps that waste credits

1. `texture=false` alone still bills texture: `pbr` defaults to true and forces it. Geometry-only = both false.
2. A finished task bills in full however ugly it is. Fix the input (crop, background, view), not the luck. Agree a
   re-roll rule in advance (e.g. at most one retry, then change the input).
3. Parallel submissions all freeze credits at once; a task left `running` holds its credits.
4. `export_orientation`: later texture / rig / convert tasks come out wrong while reporting success. Never set it;
   rotate locally.
5. `quad=true` silently switches the output to FBX. `generate_parts` needs texture and pbr off; `smart_low_poly`
   silently disables it.
6. `geometry_quality=detailed`, `texture_quality=extreme` (+20 each): detail you will decimate away.
7. Non-default convert options double the convert price. Do conversions locally for free.
8. Tripo's own image generation costs ~5x the direct OpenAI call. Keep concept images on the direct API.
9. The OpenAI-compatible endpoint times out at 240 s *after* charging: resubmitting pays twice.
10. `texture_quality=fast` without `texture_version=v3.5-...` returns error 1004 (no charge, wasted time).
11. `compress=geometry` (meshopt) may not import in your engine; you re-export after processing anyway.

## Input images (what Tripo and its users agree on)

One object filling the frame; three-quarter view; even diffuse light; plain or transparent background; no floating
decorations; nothing glassy or mirror-like if avoidable; >= 1024 px. Printed pictures on a flat bag get extruded into
relief. Multi-item photos: crop to one item. Store / catalogue product photos (1200 px on pure white) are excellent
inputs; some CDNs refuse headless clients but accept ordinary browser headers.

## Checklist before spending

- [ ] Could a free library asset or a code-built primitive do?
- [ ] Input passed the gate and was looked at.
- [ ] Dated model id; `texture`/`pbr` set deliberately; none of the trap options.
- [ ] Expected credits under the run cap; balance covers it; <= 3 running at once.
- [ ] Download + ledger row happen immediately on success.
