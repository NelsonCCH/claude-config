# Native app look: a web app that feels like a good iOS app, not an HTML toy

One of the directions Nelson can pick. **Use it when** he says "iOS app feel", "like a real app", "native", "app 質感", or
complains that a web app looks like an HTML mini-game; and offer it as one candidate for any phone-first app of his with
ordinary content (records, lists, shops, trackers). **Not for** games, posters, TV screens, or an app where he picked a
gallery style. For a desktop work tool (tables, editors), take the principles and use the UI kit's own layout (`app-ux`).

Source: the Sakewa app (`C:/Users/Nelson/Documents/GitHub/Sakewa app`, 2026-12-22), which he called 似樣 for its texture, tabs and screens. He chose it by eye in the
third round. Round 1 (ink wash, sake label, a cartoon frog pond) and round 2 (two flat "clean" styles with grey boxes
where photos should be) were passed over. On his PC, look at `Sakewa app/screens/*.png` before starting: five screens say
more than this page. Elsewhere, look at `assets/native-app/example.png`: a plant app without photos, a test build from this
guide. Apple's Human Interface Guidelines were read on 2026-12-23 for the numbers marked HIG.

## Why it worked (keep these, whatever the app is about)

1. **Known habits, not known decoration.** Tabs, large titles, sheets, grouped lists and segments sit where a phone user
   already expects them, so nothing looks home-made. "iOS" means this behaviour, not copied Apple icons or artwork.
2. **The content is the picture.** Large real photos of the real things, cropped well, carry the colour. The interface
   itself is grey, white and one accent. Never an emoji, a gradient or an empty box in place of the thing itself.
   No photos? In this order: let the user add their own; draw each item as one careful set (same angle, light, palette
   and ground), if the things have a shape worth seeing; otherwise the app's data is the hero (one very large number, a
   map, a chart, a calendar). A list of things people love, shown as text rows only, is too dry (test of 2026-12-23).
3. **One accent colour,** taken from the brand or subject, used only for "you are here", "press this" and progress.
   Red for late or delete is a warning, not a second accent.
4. **One hero a screen,** then quiet rows. Few words: a title, one line, the action. No text explaining the interface.
5. **Screens were approved before code.** Three to five still screens with real content, chosen by eye, became the
   baseline; every later screen followed them. Do the same: this step matters as much as the style.

## Start from the starter

`assets/native-app/native-app.css` (tokens and parts, light and dark) and `demo.html` (three screens with working tabs, a
segment and a sheet; open it in a browser). Copy the CSS, set `--accent`, then build with the project's own framework.
With a component kit, map the tokens onto the kit instead; the kit keeps its keyboard and focus behaviour.

## Measures

| Part | Value |
|---|---|
| Ground, card, text | `#f2f2f7`, `#ffffff`, `#1c1c1e`; second text `#636366`; dark: `#000000`, `#1c1c1e`, `#ffffff`, `#aeaeb2` |
| Text sizes (HIG defaults) | large title 34 bold, section 22 bold, row title 17 semibold, body 17, second line 15, small 13, tab 11; nothing under 11 |
| Font | the system stack (San Francisco and PingFang on Apple devices). Do not ship Apple's fonts or symbols |
| Corners | hero 28, card 24, group and field 20 or 16, photo 18, buttons and chips fully round. Inner corner = outer minus padding |
| Space | 16 at the screen's sides, 12 between cards, 20 above a section's heading row |
| Touch | 44 px or more; main button 54 high; main actions in the lower half |
| Lines and shadow | hairline between rows, inset from the left; no border round cards; shadow only on what floats |

## Parts and their rules

- **Large title** at the top left of each main screen, on the ground, not inside a coloured header bar.
- **Tab bar:** floating, rounded, translucent, icon with one word under it, current one in the accent. It moves between
  sections; it does not run actions (HIG). "Add" is a round button at the top right of the list it adds to. Three to five. A raised centre disc is allowed only for the one task the app
  exists for. It stays visible in every section and is replaced by the action bar on a detail page.
- **Translucent material** only on what floats over content (tab bar, action bar, round buttons on a photo), never on
  cards (HIG).
- **Grouped list:** white rounded group, rows of 60 px or more, a chevron only when the row opens another page.
- **Detail page:** picture to the very top of the screen, round translucent back button on it, content in a panel that
  overlaps the picture by about 38 px, main action fixed at the bottom with its price or result in the label.
  Without a picture: back button, large title, then the item's key figure as the hero. In a wide window the sidebar stays.
- **Bottom sheet** for a short side task; built on `<dialog>` for focus and Esc. One at a time, with a close button. Show
  the small grab handle only if dragging down really closes it. Unsaved input: ask before closing (HIG).
- **Segmented control** for two to four views of the same thing; **round chips** for filters; **shelf** (a sideways row
  that is cut off at the edge) for "more like this".
- **Feedback:** pressed things dim at once; a short toast with undo rather than "are you sure"; the browser's own
  `alert`, `confirm` and unstyled controls never appear.
- **Motion:** a sheet slides up, a detail page comes from the right and leaves the same way, 0.3 to 0.4 s, nothing bounces
  for show. The starter has the sheet's motion only; do page motion with the View Transitions API or the framework's router.
  It honours reduced motion; the app's settings need a motion switch that puts `data-motion="on"` on `<html>` (his
  Windows has motion turned off).
- **Icons:** one line-icon family, one stroke width, about 24 px.

## Things only a web app gets wrong

- `viewport-fit=cover` and `env(safe-area-inset-*)`, or bars sit under the phone's home indicator.
- Form text under 16 px makes an iPhone zoom in on focus.
- `100dvh`, not `100vh`. No sideways page scroll. Tap highlight off; hover effects only under `@media (hover: hover)`.
- Keep the scroll position when he goes back. Give every main screen its own address, so back works. With hash
  addresses write `#/today`, not `#today`, or the browser jumps to the element of that name.
- `theme-color`, an app icon, and a manifest with `display: standalone`, so it opens without the browser's bars.
  (A single-file app cannot carry a manifest: use the `apple-mobile-web-app-*` meta tags.)
- Wide window (he also uses half-width, full-width and a portrait monitor): the tabs become a sidebar and lists become
  columns. A phone column alone in the middle of a wide window is acceptable only for a phone-only demo; say so.

## Signs that it has turned into a toy (look for these in the screenshots)

Emoji or mixed icons. Gradients or glow. A border and a shadow on every card. Everything centred. More than one accent.
A web page's header and footer. Sentences that explain the buttons. A mascot or scene as the interface. Grey boxes where
pictures belong. Uneven gaps at the edges. Small text everywhere at one size, so nothing leads.

## Check

Shoot 390 x 844, 360 wide and a wide window, light and dark, with realistic long content. Lay the shots beside
`Sakewa app/screens/*.png`, or beside `demo.html`. Ask: with the browser frame hidden, would someone take this for an app
from the App Store? Then the usual checks in `verification.md`.

## Brief for an agent that cannot load this skill

> Build this as a phone-first web app that looks and behaves like a well-made native iOS app, not a web page or an HTML
> mini-game. Follow iOS habits: large titles, floating translucent tab bar, grouped lists, bottom sheets, segmented
> controls. System font, light grey ground, white cards without borders, one accent colour. Let real photos of
> the things carry each screen (without photos: one consistent set of drawings, or the app's own data shown large); no
> emoji, gradients, mascot scenes or placeholder boxes. Touch targets 44 px or more, safe
> areas respected, dark mode supported. First show me 3 to 5 still screens with real content; write app code only after I
> choose, and then make every other screen follow them.
