# Baseline: what users expect without asking

Built by default. Skip an item only with a one-line reason in the spec ("papers are never reordered: order is by
date"). Items marked (Bio loc) were missing there and found by Nelson's playtests.

## Every object the user owns (a paper, a question, a list, a class)

- Create, open, edit, save; duplicate ("make a copy to change") when objects are built with effort.
- Delete with protection: move to a bin or offer undo; permanent delete only from the bin, with a count. (Bio loc)
- Rename; reorder where order matters to the user (items in a paper, lists in a sidebar). (Bio loc)
- Favourite or pin when the user meets many objects and returns to a few; user lists ("add to list", like adding a
  song to a playlist) when they collect items over days for a later job. (Bio loc)
- A short human id the user can say aloud ("Q280"), not only a name or an internal key. (Bio loc)
- A link from wherever the object is mentioned to its own page; back returns to the same place.

## Every list or table

- Ask "what if this holds 10 times more?". At more than about 15 rows: sort, filter, search; group or collapse
  sections; show the count. (Bio loc: recent papers, generation results, background jobs.)
- Natural order by default (chapter order, newest first), never database order. (Bio loc)
- Empty state that says what to do next; loading state; an error state with a way out.
- Remember sort, filter, scroll and selection when the user goes away and comes back.
- Bulk actions when users act on many rows (approve, delete, move).
- Table for many similar rows compared by columns; cards for few rich items seen one by one; a plain list for names
  and links. Long text never in a narrow column: truncate with the full text on hover or in an expand row.

## Every form or editor

- Inputs in the order the user thinks; the primary action after the last input, where the eye ends. (Bio loc)
- Sensible defaults from what the user did last or from context (the chosen class's progress). (Bio loc)
- Choices as checkboxes or chips when there are fewer than about 15; a searchable picker beyond that; never a
  multi-select needing Ctrl. Offer ways to choose the user actually has (favourites, recent, "let the AI pick"),
  not only typing a keyword he cannot remember. (Bio loc)
- Text boxes sized to the expected answer; long fields grow, short ones stay short. (Bio loc)
- Unsaved-changes warning; autosave where losing work hurts; validation next to the field, in plain words.
- A preview shows the thing as it will really look (the printed page), not its raw fields. (Bio loc)

## Every long-running job

- Say what it is doing now, how far it is, roughly how long and what it costs (time, AI tokens), before and during.
  (Bio loc)
- Cancel, retry, and a list of all jobs with filter and status; nothing waits unexplained in a queue. (Bio loc)
- Tell the user when it finishes and where the result is.

## Navigation and layout

- Left rail for apps with more than about 5 areas that users switch between all day; top bar for 3-5 areas or
  content sites. The current place is always visible.
- Home answers "what needs me now?" (items waiting for a decision, unfinished work), each with a link to act.
- Messages that concern one screen stay on that screen; nothing repeats on every page. (Bio loc)
- Each screen opens in under a second on real data; if not, measure and fix before polishing. (Bio loc)
- Consistent spacing and sizes come from the kit's scale; same kind of control, same look, everywhere. (Bio loc)

## Text on screen

- No internal names: no snake_case, ids, check names, hashes, English codes in a Chinese UI, file paths. (Bio loc)
- No line the user cannot interpret ("Ch.1 · Ch.2 · ... · 30 條"): every label answers "what is this, for me?".
  (Bio loc)
- No repeated prefixes the context already gives (every option starting "4." under chapter 4). (Bio loc)
- Status as a symbol plus a word (✓ 通過, ✗ 未通過); the detail on hover or expand, not in the row. (Bio loc)
- Every unclear term gets a short hover explanation in the user's language. (Bio loc)
