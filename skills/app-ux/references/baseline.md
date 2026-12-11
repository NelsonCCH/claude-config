# Baseline: what users expect without asking

Built by default. Skip an item only with a one-line reason in the spec ("orders are never reordered: they sort by
date"). Every item below was once missing in a real project and found only when the owner tried the app by hand.

## Every object the user owns (a document, a record, a list, a project)

- Create, open, edit, save; duplicate ("make a copy to change") when objects take effort to build.
- Delete with protection: move to a bin or offer undo; permanent delete only from the bin, with a count.
- Rename; reorder where order matters to the user (items inside a document, lists in a sidebar).
- Favourite or pin when the user meets many objects and returns to a few; user lists ("add to list", like adding a
  song to a playlist) when they collect items over days for a later job.
- A short human id the user can say aloud ("#280"), not only a name or an internal key.
- A link from wherever the object is mentioned to its own page; back returns to the same place.

## Every list or table

- Ask "what if this holds 10 times more?". At more than about 15 rows: sort, filter, search; group or collapse
  sections; show the count. Lists that grow with use (history, results, jobs) need this from day one.
- Natural order by default (the order the user thinks in, newest first), never database order.
- Empty state that says what to do next; loading state; an error state with a way out.
- Remember sort, filter, scroll and selection when the user goes away and comes back.
- Bulk actions when users act on many rows (approve, delete, move).
- Table for many similar rows compared by columns; cards for few rich items seen one by one; a plain list for names
  and links. Long text never in a narrow column: truncate with the full text on hover or in an expand row.

## Every form or editor

- Inputs in the order the user thinks; the primary action after the last input, where the eye ends.
- Sensible defaults from what the user did last or from the context already chosen.
- Choices as checkboxes or chips when there are fewer than about 15; a searchable picker beyond that; never a
  multi-select needing Ctrl. Offer the ways of choosing the user actually has (favourites, recent, "let the AI
  pick", filters by category), not only typing a keyword they cannot remember.
- Text boxes and pop-ups sized to the expected content; never covering the work they belong to.
- Unsaved-changes warning; autosave where losing work hurts; validation next to the field, in plain words.
- A preview shows the thing as it will really look (the printed page, the sent email), not its raw fields.

## Every long-running job

- Say what it is doing now, how far it is, roughly how long and what it costs (time, AI tokens), before and during.
- Cancel, retry, and a list of all jobs with filter and status; nothing waits unexplained in a queue.
- Tell the user when it finishes and where the result is.

## Navigation and layout

- Left rail for apps with more than about 5 areas that users switch between all day; top bar for 3-5 areas or
  content sites. The current place is always visible.
- Home answers "what needs me now?" (items waiting for a decision, unfinished work), each with a link to act.
- Messages that concern one screen stay on that screen; nothing repeats on every page.
- Each screen opens in under a second on real data; if not, measure and fix before polishing.
- Consistent spacing and sizes come from the kit's scale; same kind of control, same look, everywhere.

## Text on screen

- No internal names: no snake_case, ids, check or field names, hashes, codes in another language, file paths.
- No line the user cannot interpret (a run of codes, counts and dates with no label): every label answers "what is
  this, for me?".
- No repeated prefixes the context already gives (every option starting "4." inside section 4).
- Status as a symbol plus a word (✓ passed, ✗ failed); the detail on hover or expand, not in the row.
- Every unclear term gets a short hover explanation in the user's language.
