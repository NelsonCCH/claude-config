---
name: design-language
description: Nelson's design language and design process for anything visual he builds - phone apps, desktop and browser web apps, single-file HTML tools, always-on dashboards on a portrait monitor, 10-foot screens on a TV (the poker tournament timer), posters, slides and short reading pages. Holds what was learned building an 84-style design system (Design style repo) - how to give a screen a recognisable style, card hierarchy, signature objects, scenes and living paintings, ambient and interaction motion, asset sourcing, last-mile tuning, verification by screenshots and blind tests - plus per-surface rules for size, distance, density and input, and a log of the mistakes that cost time. Use when designing, restyling or reviewing any UI, page, poster or visual for Nelson, when choosing or applying a style from his gallery, when a screen "looks generic", "looks like every other app", "looks wrong" or "doesn't read" on a phone, desktop or TV, or when he asks how something should look. Holds the native app look too: use when he wants a web app to feel like an iOS app or a real app ("app 質感", "似樣"), or says one looks like an HTML mini-game or toy. Also holds the house UI conventions (multi-scheme colour switcher, single-file offline build, localStorage with export) that apply by default to every single-file HTML app of his, new or existing, whenever one is built or changed. Extends the frontend-design skill (that one is how to think; this one is what he has, likes, and has learned).
---

# Nelson's design language

Everything Nelson builds used to look the same: system font, rounded cards, grey background, blue button. The cause is
convergence: asked only for features, a model returns the average design. This skill is the cure he paid for in one long
project: a system of 84 named styles, the rules that make a style read as itself, the surfaces his apps live on, and every
mistake that taught a rule. Use it with the `frontend-design` skill: that skill is how to think about a distinctive
interface; this one is what already exists, what he likes, and what works.

**The arsenal lives in** `C:\Users\Nelson\Documents\GitHub\Design style` (`DESIGN-PRINCIPLES.md` is the short version of
this skill tied to the files; `design-handoff.md` §7 holds the dated evidence). Serve it with
`python -m http.server 8766` in that folder and open `http://127.0.0.1:8766/design-menu/gallery.html?motion=on`.

**Single-file HTML apps** (Project Baby, Project French, Poker Tournament Timer, Project Go, Financial planning, ...):
the house conventions in `references/house-ui-conventions.md` apply by default to any new or existing app. Read it
before building or changing one; do not ask which project to copy from and do not wait to be told.

## The six rules that matter most

1. **He picks by eye, never by words.** He has no design vocabulary and doesn't want to be asked "which font?". Make
   several real, visible versions on his real content, side by side, each with a short name and one plain sentence. He
   answers "3 looks good, 5's colours with 2's layout", and you turn that into decisions. Offer the strongest options
   first, not a safe one that waits for him to push.
2. **The last mile is the job.** Applying a style gets 80% in minutes; the 20% left is what people see. One ornament off a
   rounded corner, one picture over a word, one misaligned baseline pulls the eye away from everything that works.
   People forgive a plain screen, not a fancy one that is slightly wrong. Tune every app, page and often every card.
3. **A style lives in the elements, never on the forehead.** Cards, type, numbers, bars, dots, checkboxes, buttons and
   the header bar carry the style. A themed picture in the header (a ticket for a cinema style, a cat for a cat style)
   writes the answer on the forehead, steals content space and leaves nothing once removed: Nelson calls it cheating.
   Test: hide every picture of the subject; the screen must still read as the style. See
   `references/style-and-identity.md` §2.
4. **Design for the surface and the distance, not for "a screen".** A phone held at 30 cm, a portrait monitor glanced at
   across a room, a TV read from a sofa at 3 m, a poster seen while walking: each sets its own type size, density,
   motion budget and input. See `references/surfaces.md`.
5. **Hierarchy before decoration.** One hero per screen gets the full treatment; one or two key cards get a little; the
   rest stay quiet but finished. Ornament marks importance; if everything is framed, nothing is.
6. **Look before you claim.** Shoot every changed screen at real size (headless browser), tile the shots into a compare
   sheet, read them yourself, check the console, and get Nelson's eye on it before calling it done. See
   `references/verification.md`.

## Workflow for any new visual

1. **Name the surface(s)** and how the thing is used: device, viewing distance, input (touch, mouse, keyboard, remote,
   none), how long it stays open, light or dark room. Read the matching part of `references/surfaces.md`.
2. **Name the job of each screen** in one sentence ("why did I open this?"). That sentence picks the hero card.
3. **Pick a style with him, by eye.** Start from the gallery (84 recipes on 5 real apps); for a phone-first app with
   ordinary content, the native app look is one of the candidates, and when he has asked for it, skip the gallery. Show 3-6 candidates on his
   real content. His taste is in `references/nelson-taste.md`; reach for those families first.
4. **Decide the structure before styling:** hero, key cards, the app's signature object, empty and done states.
5. **Apply the recipe, then tune the last mile** per screen and per card (`references/style-and-identity.md`,
   `references/pictures-and-motion.md`).
6. **Verify:** screenshots at each target size, contrast, touch/focus targets, reduced motion with a motion switch,
   console clean, no external dependency that breaks offline (`references/verification.md`).
7. **Show him, iterate, then lock the decisions** into the app's `DESIGN.md` (tokens, type scale, components, motion,
   and a "don't" list) and log anything durable back into this skill.

## Upgrading an existing app (for example Cat Cam)

1. Read the app first: its screens, real content, what each screen is for, how long it stays open, which surfaces it
   runs on. This is a visual pass; don't change behaviour.
2. Open the gallery over http (see the arsenal note above). The five demo screens in `design-menu/screens.js` include
   Cat Cam (`catcam`). Pick 3-6 candidates from his likes (`style-library/liked-2026-11-04b.txt`), show them on the
   app's real screen, and let him choose by eye.
3. Port the chosen recipe. A recipe is one option id per course; options and palettes are defined in
   `design-menu/axes*.js`, and each option's CSS sits in `design-menu/kit*.css` keyed as `.kit[data-<course>="<id>"]`
   (`kit.css` base; `kit-css1/2.css` shapes, layouts, depths; `kit-art.css`, `kit-scene.css` pictures; `kit-ornate.css`
   frames; `kit-kits.css` kits; `kit-alive.css`, `kit-ambient.css` motion; `kit-sig.css` signature cues). Copy only the
   rules for the chosen ids, mapped to the app's own classes, plus the kit pieces, icon set, pictures and fonts they
   use (inline masks as `data:` URLs and embed fonts if the app must work from disk or offline).
4. Structure: one hero (on Cat Cam, the live feed), 1-2 key cards, the app's signature object (CCTV brackets and
   timestamp), styled empty and done states, a motion switch.
5. Cat Cam notes: a feed screen always uses band framing for any painting and never puts a picture over the video; it
   is a monitoring app, so less ornament than Life OS and calm motion; check phone and desktop.
6. Last mile and verification (`references/verification.md`), then the house rules for his single-file apps
   (`references/nelson-taste.md`: multi-scheme colour switcher, localStorage, offline).

## Routes by task

| Task | Read |
|---|---|
| Phone, desktop, browser, portrait dashboard, TV, poster, slides, reading page | `references/surfaces.md` |
| He wants the feel of an iOS app or a real app, or says a web app looks like an HTML toy | `references/native-app-look.md`, with a starter in `assets/native-app/` |
| Making a style read as itself; palettes, type, ornament level, card tiers, signature objects | `references/style-and-identity.md` |
| Background paintings, full-screen vs band framing, living paintings, ambient and interaction motion | `references/pictures-and-motion.md` |
| Where images, icons, kits and textures come from; generation costs; IP | `references/assets.md` |
| Screenshots, compare sheets, blind tests, the last-mile checklist | `references/verification.md` |
| What he likes, his apps and their surfaces, house conventions (colour schemes, single file, offline) | `references/nelson-taste.md` |
| Before a big change: the mistakes that already cost time | `references/mistakes.md` |
| What a screen must let the user do, flows, navigation, missing functions, playtests before Nelson | the `app-ux` skill |
| An app people work in (tool, editor, admin, question bank) where he has not asked for a style | no gallery round: the UI kit's clean theme and one accent (`app-ux` "Priority") |

## Floors (never negotiable)

- Text contrast at least 4.5:1 (3:1 for text 24 px+ or bold 19 px+); check text over pictures at its worst spot.
- Touch targets at least 44 px; on TV, focus states visible from the sofa; on desktop, a visible keyboard focus.
- Real `<button>`s and labels; nothing decorative sits on text, numbers or controls.
- No Inter, no purple-gradient-on-white, no emoji as icons, no real brands, logos, characters or art from games and films.
- Respect `prefers-reduced-motion` **and** give a visible motion switch: his own Windows has animation effects off, so
  without the switch he never sees any motion.
- His single-file HTML apps follow the house rules in `references/nelson-taste.md` (multi-scheme colour switcher,
  localStorage, export/import, offline).
