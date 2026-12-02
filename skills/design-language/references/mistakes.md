# Mistakes that already cost time (read before a big change)

Each entry: what happened, why, and the rule it left. Add new ones at the end.

## Design mistakes

1. **Every app looked the same** (system font, rounded cards, grey background, blue button). Cause: asking only for
   features, so the model returned the average. Rule: decide the feeling first, with visible options he picks by eye.
2. **"Random" frames.** A kit frame went on the first card because it was first. Rule: ornament by meaning; one hero per
   screen; key cards get small pieces; plain cards a quiet finish.
3. **Square corner ornaments on rounded cards** (blue-and-white porcelain key cards). Rule: ornaments follow the radius.
4. **A clock that flipped every second** on a screen that stays on all night. Rule: motion budget falls with time on
   screen; TV and always-on views change only when the data changes.
5. **Motion nobody saw.** His Windows has animation effects off, so reduced motion stopped everything. Rule: respect it
   and add a visible switch.
6. **Motion too subtle** (1-2% drifts, slow breathing). Rule: visible at a glance on a phone; move the painted thing.
7. **CSS puffs beside painted clouds** read as stickers. Rule: do the hard version: split layers, flow-map loops.
8. **Rain over the buttons** instead of in the painted street. Rule: motion lives inside the picture, behind the cards.
9. **Particle tiles narrower than the screen** showed as a grid; bokeh without blur looked like stains.
10. **Black specks in a hard-light texture** (values far below 128 multiply to black). Rule: check every hard-light
    texture's dark tail.
11. **Picture over an unrelated colour block** read as two halves. Then **full-screen paintings behind solid cards** lost
    their subject (blue sky only, candle gone). Rule: full screen only behind see-through content; otherwise band, and
    below a band continue the painting's own colours.
12. **23 of 85 styles nobody could name**, and a dozen pairs that looked recoloured. Cause: styles defined by palette,
    font and texture, plus kits borrowed across families. Rule: one large signature cue per style, remove borrowed
    elements, test blind.
13. **The answer written on the forehead.** To pass the blind test, 30 styles got a themed poster in the header (a
    ticket, a Siamese cat, a vinyl record). The score rose; Nelson called it cheating, and 7 of the 10 previously liked
    styles that got a poster fell out of his likes. Rule: the style lives in the elements; hide the picture and it must still
    read. Guard the blind test against labels.
14. **Two styles on one painting** merged into one style. Rule: painterly styles get their own picture.
15. **Poster type under the app header** (jazz sleeve, festival, Bauhaus): two titles on top of each other. Rule: posters
    with type at their top edge start below the header.
16. **SVG text overflowing its shape** because the background-image SVG fell back to a wider system font. Rule:
    `textLength` + `lengthAdjust` on every line of a poster SVG.
17. **Real IP slipping in** ("Blue Note", "MACRODATA", a Sheikah eye). Rule: evoke the look, invent the names.
18. **Two duplicate recipes** (孟菲斯 and Memphis Design identical; 孔版印刷 close to Riso) found only by the blind test.
    Rule: when a library grows by import, diff the recipes.

## Process and tooling mistakes

1. **Patch scripts inside shell heredocs** got their escapes mangled; a hook now blocks them. Write the script with the
   Write tool and run the file.
2. **Parallel headless browsers** returned blank or missing shots. Two at a time, retries, kill leftovers; a run with a
   single style misfired in the tiling script, so shoot at least two.
3. **Double URL-escaping** of style names produced pages with no style. Escape once.
4. **requestAnimationFrame never fired in a hidden pane**; use `setTimeout` for layout checks that must run there.
5. **Attribute name clash** (`data-frame` was already a course). Check names before adding a data attribute.
6. **Browser cache served old CSS** after edits: `fetch(url, {cache: "reload"})` then reload.
7. **A metric that couldn't separate the cases** (a motion score) wasted a round. Prefer a direct, physical measure
   (card opacity and area) over a clever proxy.
8. **CSS specificity ties**: a later rule of equal specificity silently wins. When overriding a per-style variable,
   edit that style's own rule rather than adding a grouped rule earlier in the file.
9. **Masks fail on `file://`.** Serve over http, or inline masks as `data:` URLs in single-file apps.
10. **Headless browser profiles cache CSS.** A reused `--user-data-dir` served the old stylesheet and a shot looked
    unchanged. Use a fresh profile per run.
11. **Working before discussing.** Nelson gave a long critique and wanted a conversation first; I started rebuilding.
    When he gives substantial feedback, reply with your view, agreements and disagreements, then act.
12. **Swapping the page before the server could serve its assets.** Cat Cam's server reloads open phones when
    `index.html` changes, but the new `/ui/` route needed a restart, so phones would have reloaded into a page with
    no icons or fonts. When porting a restyle into a served app, ship the route and restart first (or together),
    then replace the page.
