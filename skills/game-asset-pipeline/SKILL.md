---
name: game-asset-pipeline
description: Know-how for making game assets with AI on Nelson's machine - 2D sprites and scenes in modern HD pixel art (key-colour cut-outs, style boards and fixed camera for consistent light and shading, atlas from separate parts; see references/2d_sprites.md) and 3D: concept images (OpenAI gpt-image, Gemini), image-to-3D (Tripo3D API, paid account), Blender headless cleanup (reduce, bake, metallic fix, UVs, repair) and getting GLBs into any engine (Godot, Unity, Unreal). Use when a game needs props, objects, characters or textures made, downloaded, cleaned up or restyled, or when choosing between free libraries, code-built primitives and paid generation.
---

# Game asset pipeline: concept -> image -> 3D model -> Blender -> engine

What one full game prototype (Sep-Nov 2026) found actually works on this machine, with costs and traps. Treat it
as a starting point and a set of hints, not a procedure: tools, models and prices move, and a better route may
exist by the time you read this. Verify anything time-sensitive (model ids, prices) before spending.

## What's on this machine

- **API keys** in `~/.config/kukumari/api_keys.env` (the folder name is historical): `OPENAI_API_KEY`,
  `TRIPO_API_KEY`, `GEMINI_API_KEY`. Nelson has prepaid credit on OpenAI and Tripo3D. Scripts read the file at
  runtime; never print, cat or copy it.
- **Blender 5.2**: `"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"`, headless with
  `-b --factory-startup --python script.py -- args`.
- **Ollama** with `qwen2.5vl:7b` (local vision model, free; fine for narrow yes/no checks, too noisy as a judge).
- RTX 3090 24 GB. Old local generators (TRELLIS.2, Hunyuan3D, ComfyUI) sit under `C:\Users\Nelson\AI` - they were
  tried for 8 days and lost to the paid route; don't restart that track without a strong reason.
- The global `image-gen` skill makes one-off images; this skill's `scripts/` are for batches with caps and a ledger.

## Hints that cost the most to learn

- **Cheapest route that looks right, per object:** free library download (Poly Haven, Kenney, Quaternius, ambientCG,
  Google Scanned Objects, Poly Pizza) -> build it in code (cans, boxes, bottles, crates: a lathe or bevelled box with
  a real photo as the label) -> Tripo from a real photo -> concept image then Tripo. Pick downloads by thumbnail, not
  by name.
- **Money is small, human minutes are the cost.** A 170-object level estimated at ~$18 in API calls but ~14 h of
  someone looking and measuring. Spend effort on cutting review time.
- **Show the untouched generator output first, and every processing step beside it.** Post-processing that "fixes"
  the last complaint often destroys detail; the raw output was repeatedly the best version.
- **Metrics pass what the eye rejects.** Geometry/fidelity scores kept improving while Nelson still picked out the
  generated objects in blind tests. End every batch with a contact sheet or turntable page that a person looks at.
- **Consistency comes from the engine's shared look** (one lighting setup, shader, palette, post-process) more than
  from any generator. Choose the look by rendering 2-3 candidates on the same objects side by side. Keep one
  realistic master per object at real-world size, derive stylised variants locally if needed; generators plus
  decimation don't produce a designed stylised look.
- **No generator writes reliable text.** Real labels come from real photos on exact geometry.
- **Thin parts are real geometry**, not alpha cut-outs. Avoid Draco / meshopt compression in masters.

## Step hints

**1. Concept image** (only when no photo or download exists). gpt-image-2.5 at `quality=medium`, 1024 px,
`background=transparent` won a 34-image trial against Gemini: ~$0.02 per image, ~12 s, native alpha, and the set
read as one family. Prompting and API details: `references/image_apis.md`. For 3D the image should be plain:
one whole object, three-quarter view, even light, transparent background.

**2. Gate the input** before any paid 3D call (free, local): `scripts/input_gate.py <img> --what "a red teapot"`
checks resolution >= 1024, clean cut-out, single object, margins, sharpness, plus yes/no questions to the local VLM.
Retries belong at the cheap image stage.

**3. Image to 3D with Tripo3D** - `scripts/tripo_gen.py balance | gen ...`. v3.1 (`v3.1-20260211`), standard
texture, 30 credits ($0.30), ~2 min, ~10k tris, one clean shell, legible print, correct colour. Front faces +X, Y up,
longest side = 1. Full notes, recipe, re-texture and the trap list: `references/tripo3d_api.md`. Biggest traps:
the download URL expires in ~5 min; every "successful" ugly task bills in full; never set `export_orientation`.

**4. Blender cleanup** (headless). What mattered:
- Metallic to 0 on import (generators predict metal on glossy plastic; it renders dark grey).
- Reduce to the game budget and bake the texture onto the reduced mesh: 1.5k-3k tris looked like the 10k-200k
  original (surface error ~0.2% of size). `scripts/decimate.py` is the simple version; feature-adaptive reduction
  with LODs did better on thin parts. Don't add colour correction on top of Tripo output: its colour is right.
- Scans with fur bake blotchy at low tris: voxel remesh first.
- Lumpy round objects (cups, cans): smoothing doesn't fix broad dents; a surface-of-revolution rebuild + bake does
  (`scripts/repair_mesh.py`). But Nelson preferred the generator's own shape on most objects: repair texture
  before shape, and only when asked.
- UVs: automatic unwrappers put labels sideways or the seam through the front. For code-built shapes write UVs
  analytically (seam at the back); for generated meshes xatlas was as good as any add-on tried.
- Ground objects from evaluated mesh bounds, bake every material (not only the first), watch palette-UV kits
  (low-poly packs) baking to black.
- Rotate so the front matches the engine's convention, and record it.
- `scripts/render_thumbs.py` + `scripts/contact_sheet.py`: one camera and light for every object; a group shot of a
  whole set at real size shows the odd ones out at once.

**5. Into the engine.** GLB works in Godot directly, in Unity via glTFast / UnityGLTF, in Unreal via the built-in
glTF importer (or convert to FBX in Blender). Real size in metres, pivot at the bottom centre, simple collision
shapes (box / capsule / convex hull) rather than the render mesh. Judge assets in the engine under the game's
real light and camera, next to their neighbours.

## Spend control (worth setting up before the first paid call)

- `scripts/ledger.py`: every paid call appends a JSONL row (provider usage block, params, latency, may-have-billed
  flag, estimated cost) to `<repo>/assets/work/api/spend_log.jsonl` and refuses a call that would pass the cap.
  Run scripts from the game repo root or set `GAME_ROOT`. `scripts/spend_report.py` summarises;
  `scripts/check_models.py` stops a run if a pinned model was withdrawn. Estimates drift 20-35% from real bills.
- Ask Nelson before a batch likely to pass ~US$5; report spend after. Pin dated model ids. No automatic retries.

## 2D sprites and scenes (modern HD pixel art)

For 2D games, read `references/2d_sprites.md` before the first image call. It was learned on chakei (Nov 2026) and
covers:
- The style Nelson likes: modern HD pixel art, à la *Probably Stolen*. It is painted at device resolution, with no
  forced grid or palette.
- Clean cut-outs. Paint each sprite on a reserved flat magenta key with one item per cell, cut by key, and run the
  gates. Use a transparent background for glass. Never cut sprites out of a busy scene by differencing.
- Consistent light and style. Send a style board of approved parts with every call, write one camera into every
  prompt and measure it, and feed the game's own screenshot as the layout reference. Keep permanent stages for later
  additions.
- Building scenes from separate parts. Use contact-point anchors, painter's order, seated = standing cut at the hips,
  and shadows drawn by code.
- Batch sizes and costs per call, plus a free local model alternative.

## Shape that scaled to hundreds of objects

One small spec file per object (route, inputs, real size, repairs, review gates) and one resumable command that
records finished steps (so a re-run never pays twice), stops an object at a human gate with "waiting at <step>:
<what to do>" and moves on, and ends with an HTML review sheet showing flagged objects first. Measured: real photo ->
primitive ~$0.015 + ~13 min measuring; photo -> Tripo $0.30 + ~2 min; concept -> Tripo ~$0.37 + ~2 min; download
$0 + ~3 min. Allow +20% for re-rolls.
