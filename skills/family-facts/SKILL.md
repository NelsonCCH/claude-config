---
name: family-facts
description: Look up, answer from, add to or check Nelson's family records - for him, his wife and his mother - kept on his PC (vault `Household/` notes plus raw files in Google Drive `Family Docs`). Use whenever a question or decision depends on their own facts or papers - the home and its strata bylaws, rules, renovation approvals, fees or drawings; insurance; job, pay or employment contract; citizenship, immigration, passports, PR or ID documents; medical records; the car; Telus or other phone/internet plans, utilities, bills and subscriptions; travel history; renewals, expiry and deadlines - and before advice on a purchase, switch, renewal or claim that turns on them ("should we switch mobile provider", "can I change the flooring", "when does X expire"). Also when Nelson hands over a document, bill, contract, scan or PDF to file ("save this", "add this to Jarvis", "file this"), and for the monthly records check.
---

# Family facts

Nelson's household records: one store, found through one router, so an agent answers from the family's own papers
with a source and a date instead of from memory. Design and why: vault `_system/household-design.md`.

**Where:** vault `C:\Users\Nelson\Documents\GitHub\Vault\Household\`; raw files in
`C:\Users\Nelson\My Drive\Family Docs\`. Money and personal insurance have their own golden copy, the
`C:\Users\Nelson\Documents\GitHub\Financial planning` repo; the router points there. These exist only on Nelson's PC:
in a cloud session, say the records are not reachable from here instead of guessing.

## Answering a question

1. Read `Household/_router.md`. Pick the one row the question needs; open only that note (or golden copy). Open a
   second only if the question truly spans both. Do not read the whole folder: the point is a clean context.
2. Answer with the **source** (file and page, or "Nelson's statement, date") and the **verified date** of each fact.
   Flag facts older than 12 months.
3. Nothing on file: say so plainly. Then use the row's fetch-at-question-time source (for bills and subscription
   charges: search Gmail, newest first, and quote the bill's date). Never fill the gap from general knowledge.
4. If the answer needs a document's exact wording, read the raw file the note points to.
5. If what Nelson tells you in the conversation is a durable new fact, write it into the note (source: "Nelson's
   statement, <date>") before ending the turn.

## Filing a new document (ingest): done means all five steps

1. **File the raw file** in `Family Docs\<domain>\<person or asset>\<date> <what> (<who>).<ext>` (rule in the vault's `_system/schema.md`: the name alone must say what the file is; no ID numbers), the date being
   the document's own date. Folders match the router's Raw files column (Identity, Immigration, Education, Employment, Finance, Tax, Home, Insurance, Medical, Vehicles, Relatives;
   travel photos in `My Drive\Memories\`). Never put the raw file in the vault. Move rather than copy when it came from Downloads or a loose
   Drive location, so there is one copy.
2. **Extract the facts** into that domain's note: each fact with its source (file, page) and today as verified date;
   bump the note's `updated` and `verified`. Read scanned PDFs by rendering pages with PyMuPDF (`fitz`) and reading
   the images. Insurance and money go to the `Financial planning` repo instead (its `CLAUDE.md` says how).
3. **New domain?** Create the note (copy a sibling's frontmatter: `form: record`, `aliases`, `use_when`, `tags`,
   `verified`) and add its row to `_router.md`.
4. **Dates:** copy every date to act on (expiry, renewal, conversion, cancellation window) into `Household/Deadlines.md`.
5. **Run the check:** `python _system/tools/lint.py` from the vault root; fix what it reports. The session-end hook
   commits the vault; commit yourself if you made several steps' worth of change.

Write service account numbers (utilities, telecom, strata, rates) into notes; never write passwords, PINs, or identity and money numbers (SIN, passport, ID card, bank account, card), which stay in the source documents and Nelson's private accounts sheet (path in the vault router); record what the document
is, its dates and where it is filed.

## The monthly check

A scheduled task runs `lint.py` and then reviews the notes for content that is stale or contradictory (a contract
noted as active past its end date, two notes disagreeing). It writes `Household/_lint-report.md` and tells Nelson
only what needs him. Fix mechanical findings directly; facts only Nelson can confirm go in the report as questions.

## Scale down

A quick lookup is steps 1–2 of answering. A one-fact update from conversation needs no lint run unless you created
or renamed a file or a note.
