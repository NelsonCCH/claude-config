# Assets: where pictures, icons and ornaments come from

## Sourcing order (Nelson, 2026-11-04)

1. **What the Design style repo already has**: `design-menu/assets/` (69+ paintings and textures in `art/`, 15 icon sets
   of 288 names in `icons/`, 17 kits in `kits/`, signature posters in `sig/`). Check `kits.html` and `icons.html`.
2. **Public domain or free licence**: museum and Wikimedia Commons scans of old paintings (shanshui handscrolls, ukiyo-e,
   Western masters), CC0 photos and textures. Record source, title and licence next to the file (`assets/art/CREDITS.md`)
   and verify the file against the source.
3. **Adapt what we have**: crop, mask, inpaint, recolour, split into layers.
4. **Draw it in code** when the thing is geometric: SVG posters for Bauhaus, Mondrian, Constructivism, metro diagrams,
   tickets, record sleeves were written by a script (`design-menu/tools/sig_art.py`) at zero cost and stay sharp at any
   size, including on a TV.
5. **Generate** with the `image-gen` skill only when nothing usable exists. Ask before downloading anything.

Never use screenshots, wallpapers or art from commercial games, films or animation, even "for reference in the page".
These styles are "in the spirit of"; their art is ours.

## Generation notes (OpenAI gpt-image via the image-gen skill)

- A 1024x665-ish scene at medium quality costs about US$0.011; nine scenes cost about US$0.10.
- One 3840x2160 `high` sprite sheet costs about US$0.10 whatever it holds. 12x8 for small pieces, 10x6 for detailed ones.
  `medium` smudges; never use it for masks.
- Colour kits (transparent, used as drawn) hold one mascot consistent across 24 poses on a sheet.
- Stencil kits (black on white, tinted by the palette): the model keeps rows but not columns; cut row by row.
- Make sheet 2 with sheet 1 as `--ref` so both share one hand. Always check a labelled contact sheet before use.
- Painterly icon sets stay generic even with rules and a reference: the model keeps the standard silhouette.
- Style shows in icons only at 32 px and up; use plain UI sets small and styled display sets big.
- Report the cost after each batch; ask before more than ~10 images or anything over US$0.50; never auto-retry.

## Asset formats by surface

- Phone: header paintings ~1024 px wide are enough (a 390 px phone at 2-3x density).
- Desktop and TV: 1920-3840 px wide pictures, or SVG. A 1024 px painting on a 4K TV is soft; upscale or regenerate.
- Masks (icons, stencil frames) fail on `file://`; inline them as `data:` URLs in single-file apps.
- Prefer SVG for anything geometric or typographic; JPG for paintings; PNG/WebP with alpha for cut-outs and layers.
