# Pictures and motion

## 1. Background pictures: full-screen or band, chosen by what sits on top

Nelson saw a picture on top over an unrelated flat colour below as two halves, so a painting became the whole screen's
background. Then he found that works **only where the cards are see-through**. Behind opaque cards or a video feed the
zoomed painting lost its subject: the Ghibli-like scene showed only blue sky, the Baroque candle vanished, Art Deco
showed only a spire tip, Starry Night was a fragment.

The rule (implemented as `frame()` in `design-menu/alive.js`, which sets `data-scnfit`):
- **Full screen** when the content over it is mostly see-through (glass, thin outlines, airy cards). The painting is the
  room the content floats in.
- **Band** when solid cards (opaque colour, a texture image, a filled frame) cover about 40% or more of the first screen,
  or the screen leads with a video or photo feed. The painting keeps its authored size on top, framed on its subject.
- **Below a band, never an unrelated colour block.** Continue the painting: its last rows stretched down and heavily
  blurred, fading in, so the lower screen carries the painting's own colours. Or use a texture or tone taken from the
  painting. A flat swatch that just happens to be in the palette reads as a second, unrelated picture.
- Decide per screen, not per style: the same style can be full on Life OS and band on Cat Cam.

## 2. Framing a picture

- Know what is visible: a 390 px phone shows the middle ~64% of a landscape header painting, and only the top ~60% of
  its height shows above the first card. A desktop shows the margins, not the middle. A TV shows everything but at a
  distance, so the subject must be large.
- Move the subject into view (`--fx` horizontal focus, `--fy` lift, `--z` zoom; or `top` / `translateX`), per surface.
- Generate or crop pictures at the aspect of the surface (portrait for phones, 16:9 or 21:9 for desktop and TV). A phone
  painting stretched to a desktop is blurry and loses its composition.
- Give each painterly style its own picture; a shared picture merges two styles into one.

## 3. Living paintings: motion belongs inside the picture

If the painting shows a rainy street, the rain falls in the street, not across the buttons.
- Move what is painted: clouds drift, smoke rises from the real chimney, the candle flickers on its wick, willows sway,
  lanterns swing, water glints, a handscroll pans. Generic full-screen overlays are only for styles with no picture.
- Keep motion behind the cards.
- **Move a copy, not the original:** a masked copy laid exactly on top, transformed a little, with the mask's soft edge
  in a calm area. At rest it is invisible.
- **Make painted objects travel** by cutting them out and inpainting the hole (OpenCV inpaint), else there are two.
- **Split a painting into layers** for real clouds: estimate the sky colour per row, derive cloud alpha as the
  projection toward white, repaint the sky clean, cut the land as a front layer. Floor the un-premultiply divisor
  (`/max(a,.3)`) or thin edges turn to grey lace.
- **Flow-map loops** for smoke, water and fog: two masked copies sliding along the flow, cross-faded so the jump is
  hidden; density puffs through a seamless noise mask. Never a lattice of radial gradients (it shows as diamonds).
- **Visible at a glance** on a phone ("too subtle; I only notice it if I stare"): clouds ~8 px/s, smoke ~6 px/s pass.
  On a TV or an always-on screen, slower and fewer: it must never pull the eye from the clock.
- A time-lapse (dusk falls over 90 s: clouds drift, sky grades, sun sinks, lights come up) is a strong one-off moment
  for a hero picture; use it where the screen is looked at, not where it idles all night.

## 4. Ambient motion: the background breathes, it doesn't perform

- Two depths: far = small, faint, slow; near = bigger, a little stronger, faster.
- Animate only `transform` and `opacity`.
- Long cycles (8-150 s), ease-in-out. Nothing flashes faster than about once a second, except rain.
- Low opacity (.25-.6), small particles; content always reads first.
- Loops end on whole-tile offsets; tiles wider than the screen, pieces on a jittered grid (a narrow tile shows as a grid).
- Out-of-focus light needs real blur (6-9 px) and `mix-blend-mode:screen`, or it looks like a stain.
- Rare events stay rare (a shooting star every 13 s).
- Match the motion to the style's world (petals for ukiyo-e, rays for Art Deco, steam for brass, paws for cats).

## 5. Motion budget by surface

| Surface | Budget |
|---|---|
| Phone app, opened for seconds | a living painting plus press feedback; one entrance per open |
| Desktop tool used for hours | press and hover feedback, state transitions; ambient off or very slow |
| Portrait always-on dashboard | almost none; change only when data changes; mind OLED burn-in |
| TV clock all night | no per-second animation; one clear transition per level change; slow pulse for warnings |
| Poster / slides | none, or one build per slide |
| Reading page | none beyond what answers an action |

## 6. Interaction motion: the screen answers the finger

- Press: scale to .95 for ~120 ms. Tick: the check draws itself in, the row is struck through.
- A number rolls up once when the screen opens, not every time.
- Live values tick from one shared 1 s timer.
- Entrance: cards rise in with a short stagger, once.

## 7. Reduced motion and the switch

Nelson's Windows has "Animation effects" off, so his browsers report `prefers-reduced-motion` and all motion stops. Every
app respects it **and** shows a "motion: off/on" switch (saved in localStorage; `?motion=on` forces it in the repo's
pages). Without the switch he never sees any of it. Headless browsers also report reduced motion: force motion on, pause
all animations and seek them (`document.getAnimations()`, `a.pause()`, `a.currentTime = ms`) to shoot still frames.
