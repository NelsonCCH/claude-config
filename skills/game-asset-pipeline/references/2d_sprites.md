# 2D sprites and scenes with image models (modern HD pixel art)

What the chakei art lab (`C:\Users\Nelson\Games\chakei-art-lab`, Nov 2026, about US$3.5 of GPT Image calls) learned
about making a consistent 2D sprite set with image models. That project was a top-down / isometric web game, so the
numbers come from it. The methods carry over to any 2D game; the numbers are a starting point to re-measure, not
rules. Reference code is in `chakei-art-lab/set1/scripts/` (named below). The atlas contract the game consumed is in
`set1/HANDOFF.md`.

## The style Nelson likes: modern HD pixel art

- **What it is.** "Modern high-detail pixel art (hi-bit)": painted, with many colours, hue-shifted shading and a 1 px
  dark outline (dark plum, not black). It reads as pixel art at phone size but is not a retro budget. Nelson compares
  it to *Probably Stolen*.
- **Fidelity over retro abstraction.** Do not force a small palette, a pixel grid or a low resolution on it (his
  standing rule). Draw at 2x or more of the largest size shown on the device (e.g. 1170 px wide for an iPhone). Scale
  down by filtering only, and draw art with image smoothing on. Pixel snapping and palette snapping were tried; they
  cost detail and he preferred the painted parts.
- **Image models do not draw a true pixel grid.** GPT Image and FLUX both draw soft pseudo-pixels about 8 raw px
  wide, and no clean grid can be detected. Stating a grid in the prompt still helps, because it sets the detail level:
  "every art pixel a crisp equal square about N x N screen pixels". Chunkier stated pixels (12 px rather than 10) gave
  simpler faces that survive shrinking.
- **The prompt shape that worked:**
  1. What it is and where: style sentence, setting, mood.
  2. Layout as a list, row by row. Name every item with the detail that makes it that item.
  3. The stated pixel size.
  4. Readability: 1 px dark outline, strong silhouette, hue-shifted shading.
  5. Negatives last: no text, no letters, no numbers, no UI.

  Name exact colours where the model drifts. For example, milk tea came out orange until the prompt said "muted
  greyish tan-beige, café-au-lait, not orange". A blank sign has to be asked for twice. No generator writes reliable
  text, so put text in with code.

## Clean cut-outs: paint on a reserved key colour, never cut by difference

- **Paint each movable sprite on flat magenta `#FF00FF` and cut by key.**
  - Magenta is reserved: it is never used in any asset, and the lab measured 0% of people, furniture and food pixels
    within ΔE 25 of it.
  - Teal was the runner-up, but about 1% of food pixels sit near teal.
  - The plan writes a stage image: flat magenta with one cell per item, a mask, and cell boxes. One masked edit then
    paints one item per cell (`plan_rooms.py`, `plan_next.py`).
- **Gates on every cut** (`keycut.py`, `eval_rooms.py`):
  - Stage purity is 99.6% or higher.
  - Each cell holds one piece.
  - No piece touches the cell edge.
  - No magenta fringe on the outline. Count outline pixels only, because a pink blouse is real.
  - Models often draw items larger than their cell, so cut by the drawn object's box, not the cell.
  - If a sheet comes back on black or white, re-run it with an explicit "the background stays flat magenta" line.
- **Glass and see-through items:** use the API's `background=transparent` with "drawn with opaque colours" instead.
  On magenta, ice and glass picked up a purple cast. Transparent output has a faint low-alpha haze; threshold alpha at
  128 before slicing.
- **Do not cut sprites out of a busy painted scene by differencing** against an emptied copy. The model repaints
  every pixel, so the difference fills with noise. The cleanup that fights the noise also removes real features: a
  tanned arm on salmon floor tiles was peeled away. Shadows cut by difference were noise in every job. Backgrounds
  (room shells, walls) stay as whole pictures.
- **Shadows are drawn by code**, never kept from the art: a soft blurred ellipse or footprint quad at the anchor, in
  one shared tint.
- **Inspect every part at 5x on magenta, black, white, a brick wall and grey** (`inspect_parts.py`), plus
  detectors: alpha junk, islands, second piece, pinholes, 1 px slits, spurs, stray dots, background-coloured edge.
  Pass only with zero hits or a written reason per hit. Also look at the sheets by eye: the detectors miss merged
  objects and slivers.

## Consistent light, shading and style across many calls: set up the stage

- **Send a style board with every call.**
  - The board shows the closest approved parts of the same kind, scaled into a 3x2 grid on plain light grey, with no
    text (`plan_rooms.py` builds it).
  - The prompt asks the model to match their outline weight and colour, shading, saturation and detail exactly.
  - Nelson's condition was "approve, but make sure we will have the same art style". With style boards, five new
    sheets matched the approved set.
- **Write one camera into every prompt and measure it.**
  - Isometric: the game's 2:1 grid, with edges at 26.6° ± 1.5°.
  - Front view: 35° above the horizon, top edges horizontal.
  - Draw food at the same elevation as the tables.
  - Models drift (furniture came back at 18-24°). Record each part's measured angle, and let the compositor shear it
    to the target.
  - Draw one orientation and mirror it for the other. A mirrored bench matched a natively drawn one at IoU 0.94.
- **Feed the game's own screenshot as a reference image** when a scene must keep its layout. This was the single most
  useful trick found, and it works with GPT Image and with local FLUX.
- **Light comes from shared context.** Painting items into one stage under one light and one camera made them match
  each other. A permanent stage per station or scene suits later additions: the empty base image, named slots, a
  fixed paint-in prompt and the scene's palette (`add_item.py`). Run the addition checks: colour distance to the stage
  palette (flag above ΔE 6) and size against parts on the same surface.
- **Check the style with a measured gate as well as the eye** (`style_gate.py`).
  - It measures five metrics per part at a common size: mean saturation, mean value, outline darkness, dark-line
    density and edge sharpness.
  - Compare against approved parts of the same kind, with the range widened 25% each side.
  - Confirm with a side-by-side strip: approved parts above a line, new parts below, at the scene's scale.
  - An outlier can be content rather than style, such as bare arms outlined in skin tone. The strip decides.

## Building scenes from parts

- **Nothing is drawn interacting.** People, benches, tables and dishes are separate sprites, layered by code in
  painter's order (back to front by depth). Drawn together, they can't be separated: seated people carried 20-24%
  bench pixels and lost their legs.
- **Seated people are the standing sprite cut at the hips**, with the table or bench drawn in front of the body. One
  sprite set serves standing and sitting. Never leave a body cut flat in mid-air.
- **Store the contact point with every part**: between the feet, the footprint centre, a plate's base. The compositor
  places parts by this point only; without it, food floated above tables.
- **Scale by category from one reference measure**, for example a person is 1.75x a booth backrest. Bake each part at
  its final size into an atlas with a manifest, so the game never rescales one part against another. Make new parts
  to the same table.
- **Characters come as multi-angle sheets**: front, 3/4 front, side, 3/4 back and back; mirror for the other side.
  Check that heights agree within about 1-2% across facings. Animation frames are the weak spot of image models; a
  code bob for walking was enough.
- Hand the game a written contract: units, camera, anchors, draw order, shadows, facing (`set1/HANDOFF.md`).

## Ideas from a community baseline, not yet tried by us (2026-11-12)

A community "AI-assisted 2D strategy/RPG" reference doc lists four controls against the "bad Photoshop collage" look.
Compared with what chakei learned:
- **Trim, anchor on the ground-contact line, Y-sort, blob shadow by code:** the same as the contact-point, painter's
  order and code-shadow rules above. Confirmed by our own work.
- **3D greybox + depth/line maps + ControlNet** (Blender block-out with a fixed camera and light, render depth or
  line art, restyle with FLUX/SDXL + ControlNet in ComfyUI): worth a small trial only where we are weak, i.e.
  multi-facing characters with consistent heights and buildings seen from many angles. Not a replacement for style
  boards, a measured camera and the game-screenshot reference. Local generation lost to the paid route once (3D,
  8 days); make the trial a side-by-side against the GPT Image route on the same items.
- **One colour LUT / grain pass on the camera:** cheap and in line with "consistency comes from the engine's shared
  look". Try it with 2-3 candidate looks on the same scene and let Nelson pick.
- **Auto normal maps + 2D dynamic lights** (Laigter, Phaser Light2D): painted pixel art already carries its own light,
  so a second light pass can look plastic. Only as an A/B for Nelson's eye.
- **Rejected: forcing every asset into a 32/64-colour palette.** It breaks Nelson's "fidelity over retro abstraction"
  rule and repeats chakei's palette-snapping test, which he turned down. Consistency comes from style boards,
  `style_gate.py` and the shared engine look instead.

## Calls, sizes and cost (GPT Image, Nov 2026; re-check prices before spending)

- **One big sheet per kind is the efficient path.**
  - 16 objects in one 2048x2048 call cost about $0.007 each.
  - About 24-25 different items per call is the sweet spot. At 64 names the model swapped garnishes and made
    look-alikes.
  - Characters: 1-3 people per call, so features don't bleed between people.
  - Each item needs a slot of about 400 raw px.
- **Long strips are cheaper per pixel.** A 3840x1280 masked edit costs about the same as a 1024x1536 portrait and
  holds about 3x the pixels. Size limits: each edge a multiple of 16, at most 3840 px, aspect ratio at most 3:1.
- **Bills.** A 1536x1024 high-quality masked sheet costs about $0.05-0.07. Bills ran at 85-91% of the estimate.
- **Process.**
  - Show Nelson the full item list and get his OK before any paid call, even a pilot.
  - Set a cap in code and log every call.
  - No automatic retries: a failed item goes into the next batch call.
- **Local alternative:** FLUX.2 [klein] 4B on the RTX 3090 (Apache 2.0, outputs free for commercial use).
  - About 1 s per object and 3 s per scene.
  - Close to GPT Image on objects and very consistent on characters.
  - Weaker on culture-specific detail, so spell it out.
  - Good for volume and variants; use GPT Image for hero scenes.
  - Avoid non-commercial LoRAs.
