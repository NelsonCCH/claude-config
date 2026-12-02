# Surfaces: design for the device, the distance and the input

A style is not a size. The same recipe has to be re-tuned for each surface it lands on, because each surface changes what
the eye can resolve, how long it looks, and how the user acts. Settle these five facts before styling anything:

| Fact | Why it matters |
|---|---|
| **Viewing distance** | Sets the minimum type size and stroke weight. Visual angle, not pixels, is what the eye sees. |
| **Glance or study** | A glance (TV clock, wall dashboard) needs one dominant number; study (a planner, a report) can carry density. |
| **Input** | Touch needs 44 px targets; mouse adds hover; keyboard needs visible focus and order; a TV remote needs focus you can see from 3 m; a poster has none. |
| **Time on screen** | Ten seconds tolerates flourish; a screen left on all night (tournament clock, camera feed, always-on dashboard) must be calm. Motion budget falls as time on screen rises. |
| **Room light** | Dark room: dark scheme, no pure white fields, lower overall luminance. Bright room or daylight: light scheme, higher contrast. |

**Rule of thumb for size across distances.** Keep the visual angle: size scales with distance. If 16 px body text is
comfortable on a phone at ~30 cm, the same reading comfort needs about 1.6x at a desk monitor (~60 cm, after the
monitor's lower pixel density), and roughly 3x-4x on a 1080p TV at 3 m. Work it out for the actual setup; don't copy a
number.

---

## Phone (390 x 844 is the design frame; test 360 and 430 too)

- The design system's demo frame. Everything in the gallery is tuned here first.
- One column. Hero card in the first screen without scrolling; the rest scroll.
- Thumb zone: primary actions in the lower half or as a large hero button; nothing important behind the notch area.
- Touch targets 44 px minimum, 8 px between neighbours. Chips and segmented controls count.
- Header pictures: a 390 px phone shows only the middle ~64% of a landscape painting's width. Frame the subject into
  that window (`--fx`), and only the top ~60% of a header picture is visible above the first card.
- Full-screen background pictures only behind see-through cards (see `pictures-and-motion.md`, band vs full).
- Header budget: decoration above the hero takes at most ~1/10 of the screen; the hero sits fully on the first screen.

## Desktop browser and web apps (Life OS on the computer, finance, HTML tools)

- **Don't stretch the phone layout.** A 390 px column floating in 1920 px of empty colour is the commonest desktop
  failure. Either give the content a measured column (reading: 60-75 characters, 680-760 px) with the style's scene or
  pattern filling the margins *on purpose*, or recompose to 2-3 columns: hero on the left or top, key cards beside it,
  plain cards in a grid.
- Breakpoints by content, not device names: when a line passes ~75 characters, add a column or cap the width.
- Hover states on everything clickable, visible keyboard focus (2 px outline in the accent with an offset), tab order
  that follows the reading order, shortcuts for repeated actions in tools.
- Density can rise: 14-16 px UI text, tables allowed, more on screen. Keep the hero obvious anyway.
- Background paintings: on a wide screen the painting can run full-bleed behind a centred column; frame its subject to
  the side margins, not under the column. Generate or crop wide (16:9 or 21:9) art for this; a phone header painting
  stretched to 1920 px is blurry.
- Window resize: test 1280, 1440, 1920 and a narrow window (~900). Single-file tools are often run in a half-screen.
- Print styles for anything people will print (reports, plans): white page, no scene, no motion, ink-friendly.

## Portrait monitor, always-on (Life OS Today view on his portrait screen)

- Glanced at across a desk or room, many times a day, for seconds. It is a wall clock, not an app session.
- Top third: today's one job (date, the next item, progress) at glance size. Below: the list.
- Calm: no ambient particle effects, at most one slow ambient element; no flashing; burn-in is a risk on OLED, so
  avoid static high-contrast bars that never move, or shift them by a few px every few minutes.
- The house rule from Life OS: everything needed to *start* an item must be on screen, expanded on demand.

## TV, 10-foot UI (the poker tournament timer)

- **Read from 2-4 m, by a room of people, for hours.** The blind level, the clock and the next blinds are the whole job;
  everything else is secondary.
- Type: the clock is the hero and should fill a large share of the screen height; secondary numbers (blinds, antes,
  players, average stack) still need to be readable from the back of the room. At 1080p, nothing under ~28 px, body
  ~32-40 px; check at the real distance or by scaling a screenshot to the visual angle.
- Heavier strokes: thin serifs, hairlines, 1 px rules and fine textures vanish or shimmer on a TV. Use weight 500+ for
  small text, 2 px+ lines, bolder ornaments, and keep textures low-contrast.
- **Title-safe area:** keep text and controls inside the inner 90% (5% margin each side); some TVs still overscan.
- Colour: TVs boost saturation and contrast. Avoid pure red on dark (blooms and is hard to read), avoid large pure-white
  fields in a dark room, and don't rely on subtle tints to separate things.
- Motion: very low. A clock on screen all night must not animate every second (the split-flap flip every second was
  tiring; change digits without the flip, or flip only on the minute). Level changes deserve one clear event: a sound
  and a 1-2 s transition, then stillness. Warnings (one minute left) can pulse slowly, not flash.
- Input: remote or keyboard, not touch. Big focus rings visible from the sofa; arrow-key navigation; the main actions
  (pause, next level) on single keys.
- Layout: landscape 16:9, no scrolling ever. If it doesn't fit, it doesn't belong on the TV view.

## Posters, slides, covers (single image, seen at a distance or in passing)

- One message, one focal point, three levels of hierarchy at most (headline, support, details).
- Read the headline from the viewing distance: for print, roughly 2.5 cm of letter height per 10 m of viewing distance;
  for slides, nothing under ~24 pt.
- The style's signature cue can take the whole poster: posters are where a style is most itself (the gallery's header
  posters are small examples).
- Grid and alignment carry the quality: one grid, everything on it, generous margins. Off-grid only on purpose.
- Contrast for text over pictures: check at the worst spot of the picture, add a scrim or move the text, never hope.
- Export at the real output size and look at it at 100% and from across the room (scale the image down to simulate).

## Short reading pages (explainers, notes, one-page guides)

- Measure 60-75 characters per line, body 17-20 px on desktop, line-height 1.5-1.7 (serif a little more than sans).
- Chinese text: line-height 1.7-1.9, no letter-spacing tricks, a Traditional Chinese font (Noto Serif TC / Noto Sans TC
  / LXGW WenKai TC), and don't hard-wrap.
- Hierarchy by size and space, not by boxes. Headings closer to what follows them than to what precedes them.
- Pictures: full measure or wider, with captions. The style shows in the headings, the first-letter treatment, the
  rules and the margins, not in decoration around every paragraph.
- Dark scheme for reading: off-black background, off-white text, slightly lighter weight.

## Single-file HTML tools and small apps

- Usually run in a browser window that may be phone-sized, half-screen or full desktop: build mobile-first, then add the
  desktop composition above ~900 px.
- Opened from disk (`file://`): CSS masks and some fetches fail there. Inline masks and images as `data:` URLs, or tell
  him to serve over http.
- Everything offline: no CDN fonts or scripts that break without the network; embed or fall back to local fonts.

## One style across surfaces

When the same app lives on several surfaces (Life OS on phone, desktop and portrait monitor; the poker timer on a laptop
and a TV), keep the **identity** (palette, type families, signature cue, signature object) and re-tune the **scale**
(type sizes, stroke weights, density, motion budget, framing of pictures). Shoot every surface; a style that works on the
phone is not yet known to work on the TV.
