# Style and identity: making a screen read as itself

## 1. Think in recipes, not themes

A style is a combination of independent decisions ("courses"). The Design style repo encodes 17 of them, and any new
design should be reasoned the same way, even outside that engine:

| Course | Decides | Common mistake |
|---|---|---|
| Palette | bg, surface, ink, muted, line, accent, accent-ink, accent2 | treating it as the style; it rarely identifies one alone |
| Type | display and body families, weights, case, spacing | one default sans for everything |
| Shape | radius, corners, cut corners | one radius on everything regardless of hierarchy |
| Texture | paper, linen, grain, terrazzo, none | a texture that fights the picture or turns into noise on TV |
| Depth | flat, soft shadow, hard offset shadow, inset | the same grey shadow under every card |
| Layout | cards, list, bento, editorial | chopping everything into identical cards |
| Motif / ornament | marks before headings, dividers, corners | ornament on every card |
| Frame / crest / buttons | the hero's frame, a crest, button plaques | frames that don't fit the card's real radius |
| Scene | a painting behind the header or the whole screen | a painting shared by two styles |
| Overlay / motion | ambient layer, living painting | motion on a screen that stays open all night |
| Kit | colour kits (mascot, tape, stickers) or stencil kits (frames, corners, tiles) | a kit from another style family |
| Icons | UI weight (small) and display weight (32 px+) | styled icons at 20 px, where every set looks alike |
| Signature | the one cue that names the style | missing: the style is "nice" but anonymous |

Pick per course, then check the whole. Changing one course (one palette swap) is a recolour, not a new style.

## 2. Identity lives in the elements

A style has to be recognisable, but *how* it becomes recognisable is the whole point.

**What happened.** Blind test, 2026-11-04: 85 styles shown to fresh viewers with names hidden; 40 named, 22 half-named,
23 not named, a dozen pairs read as the same template recoloured. The first fix put a themed poster in the header of 30
styles (a ticket for the cinema style, a Siamese cat, a vinyl record for jazz, primary shapes for Bauhaus). The blind
score jumped. Nelson then called it cheating; of the 10 previously liked styles that got a header poster, 7 fell out of his likes (戲票, 爵士唱片封套, 暹羅貓, Bauhaus, De Stijl, Minimalism, Severance) and 3 stayed (孔版印刷, Synthwave, Studio Trigger).

**Why it was wrong.**
- It names the style without designing anything: the app's own elements stayed generic.
- It takes ~1/5 of the screen from the content, which is what the user came for.
- Remove the picture and nothing of the style is left. "Put a turtle on top: is it a turtle theme now?"
- A fresh-eye test names a *subject* fastest, so an unguarded blind test rewards exactly this label. Recognition is a
  proxy; the goal is that the screen feels like that world while the content reads first.

**What to do instead: translate the subject's traits into the elements the app already has.**

| Style | Traits carried by elements (no picture) |
|---|---|
| Black cat | eyes that shine: glowing amber-green numbers, an iris for the main button; a slit pupil that blinks slowly (status dot); paw prints for day dots and ticked tasks; fur sheen across cards; whiskers after headings; ears on card tops |
| Metro signage | header bar = station name board; status = yellow exit sign; progress = route line with station ticks; day dots = stations on the line; each card a line colour and a numbered roundel; ticks = station rings |
| Riso print | every element printed in two misregistered inks (blue outlines, pink offset copy on type), halftone fills, inks multiply to purple where they cross |
| Swiss | the grid itself shows (column guides), sections open with a heavy rule and a numbered flush-left heading, tight grotesk numbers in red, square controls |
| Japandi | speckled stoneware cards with a hand-made radius, oak primary controls, river-pebble day dots (each a different shape), sage-glaze ticks, linen-thread rules |
| Synthwave | cards as neon tubes, chrome numbers with a horizon line, the main button as the striped sun, bars as lit tubes, day dots as grid lights |
| Studio Trigger | cards cut at an angle, forward-leaning type with a hard offset, outlined comic numerals, triangle-shard day dots, jagged bar ends, a speed-line main button |
| Siamese (to do) | colour-point gradient: cream body darkening to seal brown at card edges and corners; blue-eye accent; short-fur texture |
| Jazz sleeve (to do) | tall condensed caps, two colours plus black, asymmetric type blocks, duotone album art, liner-note small type, the progress bar as a record groove |

Rules:
- **Remove-the-picture test.** Hide every picture of the subject; the screen must still read as the style.
- **A picture of the medium is not a label.** For painterly styles (Starry Night, Ghibli, ukiyo-e, ink wash) a
  background painting shows *how* the style makes images, so it is the style. Content still comes first.
- **A mascot is a character, not a billboard.** Peeking over a card or appearing in empty/done states is fine; a large
  mascot banner is a label.
- **Header budget:** a decorative header takes at most ~1/10 of a content screen. The header *bar* itself may carry the
  style (the metro station board), because it is an element the app already has.
- **Remove what points at another style.** A Victorian corner kit on a ticket, Bauhaus glyphs inside a red frame, a
  notebook kit on a storybook, a terrazzo texture over Memphis tiles. Taking away a borrowed element helped as often as
  adding a cue.
- **Paintings identify only when they are that style's own.** Two styles on one meadow painting read as one style.
- **Neighbouring styles need a separating cue.** Bauhaus vs De Stijl, Synthwave vs Vaporwave, Minimalism vs Swiss: name
  the difference and put it in the elements.
- **Game, film and brand looks: evoke, never copy.** Use the look's materials (Fortiche painterly 3D, Supergiant ink lines,
  Sheikah-like glowing slate) with original art and original names. No logos, characters, real labels ("Blue Note"),
  or fictional companies' names ("Lumon", "MACRODATA"); write your own ("AFTER HOURS", "DEPT. 7").
- **Test with names and subject pictures hidden**, on real screens, with fresh viewers (agents with no context work).
  Open naming, not multiple choice. Then put the result in front of Nelson: his eye outranks the score.

## 3. Hierarchy: three card tiers

Ornament marks importance. If everything is framed, nothing is.
- **Hero (one per screen):** the card that answers "why did I open this app". Full frame, heading ornament, the styled
  number. Choose it by meaning, not position.
- **Key (1-2):** what the user acts on. Small pieces only: a strip of washi tape, two corner ornaments.
- **Plain (the rest):** a quiet finish, never bare grey lines: a soft paper edge, an inner double hairline in the accent.

## 4. One signature object per app

Each app gets one object that could only belong to it, drawn in the current style, inside the hero: a vinyl record for
karaoke, a tear-off calendar page for a daily planner, a ledger with a red margin for finance, a split-flap clock for a
tournament timer, CCTV brackets and a timestamp for a camera. It does more for identity than any amount of ornament.
The style's signature says *which style*; the app's signature object says *which app*. A good screen has both.

## 5. Numbers, charts and states follow the style

- The hero number is the most-read thing on screen: style it (gilded in ornate styles, a highlighter swipe in hand-drawn
  ones, a split-flap in a clock).
- Fill progress bars with the style's pattern or tape. On a phone prefer a stacked bar to a donut.
- Empty, done and error states are moments: a picture (the mascot's pose or a large display icon), a short title, one
  plain line that says what happens next.

## 6. Ornament level

- Default to accent level. Full ornament only for light, geometric ornament (Art Deco, Wes Anderson).
- Heavy historical styles (Baroque, Gongbi, Expedition-33-like belle époque): accent at most.
- Dark atmospheric styles (cyberpunk, Hollow-Knight-like, black-cat night): almost none; the scene carries the mood.
- Finance and monitoring screens want less than daily-life screens. TV and always-on screens want the least.

## 7. Ornaments must fit the shape they sit on

- Corner pieces follow the card's real radius; a square-cornered drawing on a 16 px radius hangs off the curve.
- Frames (`border-image` 9-slice) match the card's real aspect; a frame drawn for a square card stretches on a wide one.
- Nothing decorative covers text, numbers or controls: mascots peeking over cards, stickers, tape, particles, glows.

## 8. Colour schemes and contrast

- Every scheme overrides only the brand and neutral layer (paper, card, ink, muted, line, accent, accent-soft).
  Semantic colours (danger, warn, ok) stay fixed across schemes, so a warning always reads as a warning; dark schemes
  re-brighten the semantic set in one shared block.
- Text over a picture: measure contrast at the worst part of the picture, then add a scrim, darken that part, give the
  text a surface, or move the text. On posters a dark poster gets light titles (`.ttl` colour per poster).
- Accent-ink (text on the accent) is its own token; never assume white works on every accent.

## 9. Type

- One or two families; if two, clearly different jobs (display and body).
- Avoid Inter and the default system stack as a "choice". For Chinese pair with Noto Sans TC / Noto Serif TC /
  LXGW WenKai TC; set the Latin family first so Latin glyphs come from it.
- Display type can carry the style (slanted Constructivist type, tall condensed jazz type, lower-case Bauhaus). Body
  type stays readable: the style should never cost reading speed.
- In SVG posters used as CSS backgrounds only system fonts render, and widths differ by machine: give every line a
  `textLength` with `lengthAdjust="spacingAndGlyphs"` so it can't overflow its shape.
