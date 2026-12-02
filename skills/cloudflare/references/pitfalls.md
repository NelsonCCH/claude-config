# Pitfalls from Nelson's Cloudflare projects

Each cost real time once. Commit ids point at the fix in that project's repo.

## Config and deploy
- **`name` in `wrangler.jsonc` must match the Worker the dashboard created**, or deploys and `wrangler secret put`
  silently create a second Worker (PTT `de23f77`).
- **A secret added in the dashboard takes effect only after a redeploy** (PTT handoff notes).
- **The SPA fallback swallows the API** without `run_worker_first`; scope it narrowly when the client handles some
  `/api` paths itself (Life OS `178fa8b`).
- **The SPA fallback answers a missing data file with `index.html` and status 200.** Clients must reject a body that
  is HTML (starts with `<`) where JSON was expected (Chess, Life OS).
- **Free-plan asset limits:** about 20,000 files and 25 MiB per file. Pack many small files, split large ones
  (PPH `7b7d508`, `f9f5a34`).
- **D1's location is fixed at creation**; pick it deliberately (chakei recreated its database in `wnam`). Delete unused
  databases.
- **Cloudflare's build image may run an old Node:** set the *build* variable `NODE_VERSION`, not a runtime variable
  (Chess `README-DEPLOY.md`).

## Windows deploy scripts
- PowerShell `$ErrorActionPreference = 'Stop'` turns npx's harmless stderr notices into failures; the nightly deploy
  failed silently for weeks (Life OS `f956bea`). Check `$LASTEXITCODE` instead, and report failures somewhere Nelson
  sees.
- Never pipe a build or deploy through `| tail` or similar: it hides the exit code.
- pnpm: `pnpm run deploy`, not `pnpm deploy` (a different built-in command).

## Deploys that never reach the device
- `sw.js`, the HTML shell and the manifest need `no-cache` in `_headers`; every new path needs its rule (Chess
  `288c252`).
- An iOS home-screen app can stay alive for days: do not memoise the manifest for the app's lifetime (`3302c32`).
- The build hash must cover everything that ships (PPH `8f41ef9`).
- Script `fetch` ignores Ctrl+F5; cache-bust explicitly (Life OS `36f0f97`).
- Cloudflare answers `/index.html` with a 307 to `/`. A service worker that precaches `/index.html` bricks the app
  from its second launch: precache `/` (Chess `ca47f66`).
- The service worker must never cache `/api/*` (PTT `42b697a`).

## Access
- Deploy first, then gate: the Access application needs an existing Worker ("+ Add Workers") (PPH `4381909`). Then
  check in a private window that it really asks for login. Do not use the account-wide Access toggle.
- Sessions last 24 hours by default; after expiry every request goes to the login page, so background update checks
  fail silently. Detect the login page and say so (`33883b0`).
- Scripts: Python's default User-Agent gets error 1010; set one, and do not follow redirects to the login page
  (`1b9f9b2`).
