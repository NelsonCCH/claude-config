---
name: cloudflare
description: How Nelson hosts his personal web apps and games on his Cloudflare account (free plan) - the default stack (one Worker with static assets, wrangler.jsonc, D1 for saves, Durable Objects for live rooms, Access for private apps, PWA caching), how to deploy (dashboard git integration or local wrangler deploy), secrets, local dev and tests, and the pitfalls his projects already hit (wrong Worker name, SPA fallback swallowing the API, stale service workers, Access ordering, free-plan limits, silent Windows deploy failures). Use when building, deploying, hosting, debugging or adding storage, login, sync or real-time features to a web app or game on Cloudflare (Workers, Pages, wrangler, D1, KV, R2, Durable Objects, Access), or when choosing where to host a new web project.
---

# Cloudflare for Nelson's projects

Learned from his projects (2026-12): Project Chess, Poker Tournament Timer (PTT), Project French, Project Scroll,
Poker Play History (PPH), Life OS, chakei (`C:\Users\Nelson\Games\chakei`). Each project's `wrangler.jsonc` and git
log are worked examples. Cloudflare changes fast: check its current docs before relying on a limit or a product choice
below, and update this skill when something has moved.

## Default stack (use unless the project needs otherwise)

- **One Worker with static assets** serving the build folder (`./dist`), not Pages. Config in `wrangler.jsonc` with
  `$schema` and a short "why" comment per setting. Current `compatibility_date` when creating.
- **Single-page app:** `assets.not_found_handling: "single-page-application"`. With an API, also
  `run_worker_first: ["/api/*"]` (scoped as narrowly as the API), or the fallback swallows API calls.
- **Data:** D1 with SQL files in `migrations/` (`wrangler d1 migrations apply`, local and remote). Prefer D1 to KV for
  writes (free plan: about 100k row writes a day vs 1,000 KV writes; check current limits). Durable Objects with
  hibernatable WebSockets for live multiplayer or rooms (free plan needs `new_sqlite_classes`). R2 needs a card on
  file: ask Nelson first.
- **Who may use it:**
  - Private, only Nelson: **Cloudflare Access** with a one-email policy; no auth code in the Worker. Scripts on his
    PC pass Access with a service token kept in a gitignored file.
  - Shared with friends, no accounts: a random save code as a bearer key (send only its hash) or a passphrase on
    writes that fails closed when unset.
  - Real logins: Google ID token checked against Google's keys, then a signed session token (chakei); lock the API
    to the site's own Origin.
- **PWA:** `public/_headers` with hashed assets `immutable` and `sw.js`, the HTML shell and the manifest `no-cache`;
  the service worker's cache name is a build hash over everything that ships; an "update ready" banner.
- **Wrangler pinned** as a devDependency with a lockfile; never unpinned `npx wrangler`.
- Free plan, `*.workers.dev` URL, no custom domain unless Nelson wants one.

## Deploying

- **Default: dashboard git integration** (push to `main` builds and deploys). GitHub Actions only runs tests, so a
  failing suite still ships; if a project needs tests to gate the deploy, deploy from Actions instead and turn the
  git integration off.
- **Local `wrangler deploy`** when the build needs files not in git (private data, gitignored output) or the repo has
  no remote. On Windows scheduled tasks, check the exit code explicitly (see pitfalls).
- **Before deploying anything with user data** (chakei's release steps): note the current version id, back up D1
  before a migration, smoke-test the live site after deploy, know the rollback command (`wrangler rollback`). D1 Time
  Travel can restore the last 7 days (30 on the paid plan).
- **Secrets:** `wrangler secret put` (or the dashboard, then redeploy); locally in gitignored `.dev.vars`. Never in
  `vars` or the repo. Build steps that might bake a key into `dist/` must fail if one is found.

## Local dev and tests

`wrangler dev` runs the Worker, assets, D1 (local) and Durable Objects together. Browser tests (Playwright) run
against `wrangler dev`; for phone-shaped apps, test WebKit at iPhone size. `wrangler dev` reloads and resets Durable
Objects when an asset changes, so tests serve a snapshot copy of the site.

## Pitfalls already paid for

Read `references/pitfalls.md` before deploying a new project, adding a service worker, Access or D1, or when a
deploy "succeeded" but the site did not change.
