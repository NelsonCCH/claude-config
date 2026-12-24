# Verification: look before you claim

An agent cannot judge beauty, but it can catch almost every last-mile flaw by looking. Never call a visual change done
from the code alone.

## 1. Shoot every changed screen at real size

- Playwright's own headless shell, the newest `%LOCALAPPDATA%/ms-playwright/chromium_headless_shell-*/
  chrome-headless-shell-win64/chrome-headless-shell.exe`, with `--headless --disable-gpu --hide-scrollbars
  --virtual-time-budget=6000 --window-size=W,H --screenshot=out.png --user-data-dir=<unique dir> <url>`. Never the
  installed Chrome or Edge: each fresh profile costs a failed Windows logon, and ten lock his account (2026-12-24).
- Shoot each target surface: phone 390x844 (plus 360 and 430 when layout is tight), desktop 1280/1440/1920 and a narrow
  window, TV 1920x1080 (and look at it scaled down to the visual angle from the sofa), poster at output size.
- Run at most two headless browsers at once and retry missing shots; parallel runs come back blank or missing.
  Kill leftover headless processes before a new batch. Escape URL parameters once, not twice.
- Motion: force it on, pause all animations and seek to a known time so shots are comparable.

## 1b. Automate the measurable part of the checklist (untested baseline, 2026-11-12)

Before reading shots by eye, let a script catch what geometry can prove. In Playwright, for every visible element on
each shot screen, read `getBoundingClientRect()` and computed styles, and assert:
- text box inside its container (no overflow, no clipped line), and a minimum padding to the container edge;
- no unintended overlap between visible elements of the same layer (allow-list intended overlaps);
- contrast >= 4.5:1 for body text against the **worst** background pixel under it (sample the screenshot inside the
  text box), in **every** colour scheme;
- touch targets >= 44 px.
Report failures with the element, the screen and the scheme. Optionally shoot a debug-overlay variant (containers
red, text boxes green, screen centre dashed) for the eye or a VLM. This came from a community baseline doc and has not
been run on one of Nelson's apps yet: whoever runs it first records here what it caught and what it missed.

## 2. Tile shots into a compare sheet and read it

- One sheet per question (before/after, style A vs B, the same style on 3 apps). Number the cells; keep names off when
  testing recognition.
- Read the sheet yourself and list misfits. Then fix and re-shoot. Two or three rounds is normal.

## 3. The last-mile checklist

For every screen, at real size:
- [ ] Nothing decorative over text, numbers or controls (ornaments, mascots, posters under headers, particles).
- [ ] Header and poster don't collide: a poster with type at its top edge starts below the app header.
- [ ] Ornaments fit the radius and aspect of what they sit on.
- [ ] Baselines, left edges, icon-label spacing, numbers centred in their tiles.
- [ ] Contrast 4.5:1 for body text, measured over the worst part of any picture.
- [ ] Contrast checked in **every** colour scheme, from computed styles, not just the default. Accent text on
      `--accent-soft` (tag chips) fails in several house palettes; mix the text toward ink. Canvas `fillStyle` cannot
      parse `color(srgb ...)` from `color-mix`, so parse it yourself or the ratio comes out wrong.
- [ ] Subset fonts re-run after the **last** text edit, then checked: every CJK character in the page is in the
      font's cmap (Cat Cam missed four, so those words fell back to the system font).
- [ ] Touch targets 44 px; focus visible (desktop and TV); hover on desktop.
- [ ] The picture's subject is in view on this surface; below a band, no unrelated colour block.
- [ ] Icons, images and fonts loaded (no blank circles, no fallback serif where a display face was meant).
- [ ] Console clean: no JS errors, no 404s for local files. External timeouts (fonts) noted, and the page still works
      offline.
- [ ] Motion: within the surface's budget; reduced motion respected; switch present.
- [ ] The screen's job is obvious in one glance: the hero reads first.

## 4. Blind recognition test (for styles)

- Shuffle the styles, hide names, shoot them on real screens, tile into sheets of about 11.
- Hide subject pictures too (header art, mascot banners), or the test rewards labels instead of design: a viewer
  names a picture of a ticket instantly, which says nothing about the interface.
- Give the sheets to two or more fresh agents (different models help), open naming, with confidence and the cue that
  decided it, plus look-alike pairs. Tell them not to open the key.
- Score: named by both = pass; one or partial = weak; neither = fail. Fix weak and failed styles by putting the
  style's traits into the elements (`style-and-identity.md` §2), never by adding a picture, then re-test only those.
- The score is a proxy. Show the result to Nelson; his likes are the real test.

## 5. Get Nelson's eye on it

He judges by eye. Send the compare sheet or open the page for him, say in one line what changed and what is still weak,
and let him pick. His reactions ("too subtle", "two halves", "random") become rules: write them into this skill.
