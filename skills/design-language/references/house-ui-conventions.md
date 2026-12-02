# House UI conventions for Nelson's single-file HTML apps

Moved here from the global `CLAUDE.md` on 2026-12-01.

Nelson builds a family of self-contained, offline, single-file HTML apps (Project Baby, Project French, Poker
Tournament Timer, Project Go, Financial planning, ...). They share a house style. **Apply it by default on any new or
existing app of his — do not ask which project to copy from, and do not wait to be told.**

## Colour schemes (the thing he most often has to re-ask for)

Every app gets a **multi-scheme colour switcher**, not a bare light/dark toggle. The canonical implementation is
`Project Baby/app/ProjectBaby.html` — read the `data-scheme` CSS block and the `applyScheme` / `buildThemeMenu` JS.
Copy that pattern rather than inventing a new one.

Required properties:

- **Named schemes grouped light / dark.** The house set is light: `paper` (Warm Paper, the `:root` default), `sage`,
  `blue`, `blush`, `slate`, `creme`, `cafe`, `menthe` — dark: `nuit`, `ocean`, `bordeaux`. Reuse these palettes
  verbatim so his apps look like one family.
- **`:root[data-scheme="..."]` overrides only the brand/neutral layer** (`--paper --card --ink --muted --line --accent
  --accent-soft`). Semantic colours (danger / warn / ok, and any domain colours) stay fixed across schemes so a warning
  always reads as a warning; dark schemes re-brighten the semantic set in one shared block.
- **An `auto` option** that follows `prefers-color-scheme` and live-updates via a `matchMedia` `change` listener.
- **Persist to `localStorage`** under an app-specific key (`pb_scheme`, `ptt_scheme`, ...).
- **A no-flash inline `<script>` in `<head>`** that reads localStorage and sets `data-scheme` on `documentElement`
  *before* first paint, wrapped in `try/catch`.
- **A dot-swatch menu**: each entry shows three colour dots (paper, accent-soft, accent) plus a name and a short
  subtitle.
- Dark schemes also get `documentElement.classList.add("dark")` for any CSS that needs a coarse dark hook.

## The rest of the house style

- The delivered app is a single self-contained HTML file: no backend, no CDN dependency that breaks offline.
- Written in **TypeScript (strict)**, compiled into that single file (Nelson's decision, 2026-12-01: the agent writes
  the code, so strict types are cheap guardrails). Existing vanilla-JS apps are not converted unless he asks.
- No frameworks unless he asks; CSS custom properties for theming.
- State in `localStorage` under a namespaced key; anything precious also gets a JSON export/import path, because
  localStorage is per-browser and disposable.
