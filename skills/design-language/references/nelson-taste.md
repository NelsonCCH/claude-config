# Nelson's taste, his apps, and the house conventions

## Taste (from his picks, 2026-11-04: 50 of 81 lookbook styles liked; second pass the same day: 52 of 84, list in
`Design style/style-library/liked-2026-11-04b.txt`. The second pass added black-cat, metro, ink wash, Swiss, Pop Art,
Fauvism, Baroque, Japandi, cyberpunk, Mirror's Edge, Disco Elysium, Hades and Hollow Knight, and dropped 7 of the 10
previously liked styles that had been given a header poster)

- **Likes:** cute, warm, hand-drawn and animal styles (the colour kits with a mascot are his strongest result: cat,
  shiba, Java sparrow, mochi bunny, leaf spirit, journal sparrow); 1920s-60s glamour and craft (Art Deco, Wes Anderson,
  mid-century); Chinese and Japanese heritage (blue-and-white porcelain, gongbi, ukiyo-e, shanshui); painterly storybook;
  tactile materials (wood and brass, paper); Hong Kong neon; calm geometric modernism.
- **Passes on:** loud or chaotic styles, heavy gothic darkness, cold sterile minimalism.
- **Native app look** (2026-12-22, the Sakewa app): chosen by eye over three illustrated and two flat clean versions, and
  praised a day later for its texture, tabs and screens. It works through real photos, one accent and phone habits, so it
  is not the "cold sterile minimalism" he passes on. See `native-app-look.md`.
- **Ornament:** accent by default; full only for light geometric ornament.
- **Motion:** wants it visible ("too subtle; I only notice it if I stare") but calm ("subtle but beautiful and smooth so
  the app feels alive but not too disturbing").
- **Pictures:** loved full-screen paintings behind see-through cards (Hollow-Knight-like, Monument-Valley-like, Wong
  Kar-wai-like); disliked a picture over an unrelated colour block, and a zoomed painting hidden behind solid cards.
- **How he decides:** by eye, from real screens side by side, with a short name and one plain sentence per option.
  He wants the most valuable options first.

## His apps and their surfaces

| App | Surfaces | Notes |
|---|---|---|
| Life OS (Today view) | portrait monitor, always on; desktop browser; phone | glance view; everything needed to start an item on screen |
| Poker Tournament Timer | big TV in a room, laptop | 10-foot UI; clock is the hero; calm all night |
| Project Karaoke (remote) | phone | the song playing is the hero |
| Cat Cam | phone, desktop | the live feed is the hero; pictures go in band mode |
| Financial planning | desktop, phone | less ornament; stacked bars over donuts |
| Project Baby, Project French, Project Go | phone and desktop | single-file HTML apps |

## House conventions for his single-file HTML apps (apply by default, don't ask)

- **Multi-scheme colour switcher**, not a bare light/dark toggle. Canonical code: `Project Baby/app/ProjectBaby.html`
  (`data-scheme` CSS block, `applyScheme` / `buildThemeMenu`). Light: `paper` (default), `sage`, `blue`, `blush`, `slate`,
  `creme`, `cafe`, `menthe`; dark: `nuit`, `ocean`, `bordeaux`; plus `auto` following `prefers-color-scheme` live.
  Schemes override only the brand and neutral layer; semantic colours stay fixed. Persist in localStorage under an
  app-specific key; a no-flash inline `<script>` in `<head>` sets `data-scheme` before first paint; dark schemes also add
  `documentElement.classList.add("dark")`; the menu shows three colour dots, a name and a subtitle per scheme.
- When a gallery style is applied to one of these apps, the style becomes an extra set of schemes (or the default),
  and the switcher stays.
- Single file, no build step, no backend, works offline; vanilla JS and CSS custom properties.
- State in localStorage under a namespaced key, plus JSON export/import for anything precious.
- A motion on/off switch (his Windows reports reduced motion).
- Code lines up to ~120 characters; no 80-column wrapping.

## Communication

- Talk to him in Traditional Chinese (written register). Files, code and docs in English.
- Never ask him to describe a font or colour; show options.
