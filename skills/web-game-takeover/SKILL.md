---
name: web-game-takeover
description: Take over a web game or web app when all we have is its public link - capture every file it serves (static crawl plus a hidden headless browser that plays it), recover original source from source maps, make readable copies of minified code, map its backend, saves and the previous owner's traces, then turn it into Nelson's own private repo with a backend he controls. Use when Nelson says a friend handed him a game "just take it from the link", asks to grab / mirror / download / take over a web game or app for further development, or gives a URL and asks what we can recover from it.
---

# Taking over a web game from its public link

Nelson's friend builds small free web games and hands them over without the repo: "you have the link, take what you
can". This skill turns that link into a project we can keep developing. Rule of the house: **we cook with what we get**.
Whatever the site serves is our material; what it does not serve, we rebuild.

Talk to Nelson in Traditional Chinese (書面語); everything written to disk stays English.

## Ground rules

- Only for sites whose owner handed them to Nelson. Never use this to copy someone else's game.
- **Read-only, and the owner never notices us.** The script only makes GET requests to the game's own host and to
  static CDNs. Every POST/PUT/DELETE, every call to a database, auth, realtime or analytics host, and every WebSocket
  is blocked and only written down. Do not "test" the old backend by hand either: no logins, no rooms, no score posts.
  Nelson does not want the owner bothered by our tests or our playing.
- Never contact the owner or use his accounts, keys or projects, even though his client keys are in the shipped code.
- The new repo is private. Never push it anywhere public.
- Silent and invisible: the browser is headless and muted. Never open the app's browser pane or a visible window.

## Step 1. Capture

```
python "%USERPROFILE%\.claude\skills\web-game-takeover\web_takeover.py" https://the-game.example.dev --out "C:\Users\Nelson\Games\<name>"
```

Needs Python 3.11+ and Playwright for Python with Chromium (both installed on this PC; elsewhere:
`pip install playwright && python -m playwright install chromium`). Node.js is optional; it only makes `readable/`.
Default `--out` is `~/Games/<first part of the host>`; the script refuses a folder that is not empty unless `--force`
(it never deletes anything). `--explore 120` taps around longer for big games with many screens.

What it does, in order:
1. **Static crawl** from the home page and the usual PWA files, following every reference in HTML, CSS, JS and JSON.
2. **Hidden browser** (phone size, then desktop) loads the game and taps visible buttons and the canvas at random for
   `--explore` seconds, so files the game only asks for while running are found. Pop-ups and dialogs are closed.
3. **Second crawl** for everything the browser found.
4. **Source maps**: if the site publishes `.map` files with `sourcesContent`, the original source files (often
   TypeScript, Vue or Svelte, with comments) are rebuilt into `recovered-src/`; libraries go to `recovered-src/_deps/`.
5. **Readable copies**: minified JS/CSS reformatted with prettier into `readable/` (reference only, never edited).
6. **Local run check**: serves `site/` on localhost, loads it headless with backends blocked, and records errors and
   files that are missing locally.

Output:

| path | what |
|---|---|
| `site/` | everything the live site served, same paths; runs as a static site |
| `recovered-src/` | original source from source maps (only when published) |
| `readable/` | reformatted minified code, for reading |
| `TAKEOVER.md` | the report: what we have, how it is built, backend calls, gaps, save keys, keys found, owner traces |
| `manifest.json` | the same data, machine-readable |
| `screenshot-live-*.png`, `screenshot-local.png` | the live game and our copy, to compare |

## Step 2. Read the report and decide what kind of takeover this is

Read `TAKEOVER.md` top to bottom, then open the screenshots side by side.

| what the report shows | what we have | how we work |
|---|---|---|
| plain JS, not minified (`readable/` empty) | the real source, minus comments the build stripped (often none) | develop in `site/` directly |
| source maps with content | the real source, usually with comments | make `recovered-src/` the project; recreate the build (Vite/webpack, from the fingerprint) until it rebuilds the same game |
| minified bundle, no maps | working code, unreadable names | keep shipping `site/` as is; read `readable/`; rewrite piece by piece behind tests |
| engine export (Unity WebGL, Godot, Construct, GameMaker) | the exported build only | the project files are gone for good: we can re-host and patch around it, not edit levels or scripts. Tell Nelson early |

Then check the gaps:
- **Missing locally / missing live**: fetch by hand what the report lists; a 404 on the live site is gone for good.
  Grep the code for each 404 first: some are only names in strings (a download file name such as
  `a.download = 'card.png'`), never fetched, and can be ignored.
- **Asset paths built at run time**: compare against `site/`; tap the screens that use them with a longer
  `--explore`, or guess the names from the pattern and fetch them.
- **Backend**: everything under "Calls blocked", "WebSockets" and "Endpoints" is server code we do not have. List
  what each one did (saves, leaderboard, rooms, stats, login) from the calling code.

## Step 3. Make it a project

```
cd C:\Users\Nelson\Games\<name>
git init
git add .
git commit -m "Initial capture of <url> (untouched)"
gh repo create NelsonCCH/<name> --private --source . --push
```

The first commit is the capture exactly as downloaded, so every later change is a diff against what the owner
shipped. Then write `HANDOVER.md` (state, first commands, open items) and `docs/DECISIONS.md` (append-only, D-01 ...).

## Step 4. Replace the backend with one Nelson controls

Default: a Cloudflare Worker on Nelson's free account serving `site/` plus an API, with D1 for saves, leaderboards and
stats and one Durable Object per multiplayer room, and Google sign-in with our own session token. The working
reference is the first takeover, chakei (`C:\Users\Nelson\Games\chakei`): `worker/index.js`, `wrangler.jsonc`,
`migrations/`, `docs/GOOGLE_LOGIN.md`, `docs/CAPACITY.md`, `docs/DECISIONS.md` D-01 to D-04 and D-12. Copy those
patterns; do not re-derive them. Put D1 in Western North America (Nelson plays from Vancouver).
- Lock the API and rooms to our own origin (chakei D-12), never put a login gate in front of the game (anyone opens
  the link and plays).
- Old players' cloud saves stay behind: moving them needs the owner's backend, which would involve him.

## Step 5. Remove every trace of the previous owner

Nelson's standing rule (chakei D-13): "his names, his email, his credentials, his comments, anything that doesn't look
original here will have to be gone". The report's "Previous owner's traces" and "Keys found" sections are the
starting list; also search by hand. Remove or replace:
- contact links and feedback buttons (mailto, forms), credits, social links;
- his domain in share previews (`og:url`, `og:image`), canonical links, share cards, file and cache names;
- his backend config (Firebase/Supabase projects, API keys), analytics beacons and IDs, his host's `robots.txt`;
- code comments quoting his players or naming him; any capture report kept in the repo.
Nothing in the new game may send a request, link or message to him or his accounts. Git history may keep the
original capture (it is private; Nelson chose to keep it, 2026-11-09).

## Step 6. Tests before features

Follow `game-dev-with-agents` and chakei's `docs/TESTING.md`: headless, muted, parallel test files; journey checks for
every customer/entity; a full suite run before every deploy. Then the order Nelson set for chakei: a stable bug-fixed
version first, then a strict TypeScript rewrite using the tests as the answer key, then new features.

## Step 7. Tell Nelson

In Traditional Chinese, short: what we captured (files, MB, source recovered or not), what kind of takeover this is
(step 2 table), what the backend did and what replaces it, what cannot be recovered, and the decisions only he can
make. Send the two screenshots.

## What can never be captured

Server code, databases and their data, secrets, build configs and package lists (unless a source map names them),
source art and audio (PSD, Aseprite, project files), engine project files, files only reachable after a login or a
payment, and files the game never requests while we watch. Source maps are the one big exception: when a site
publishes them, we get the real source back.

## Troubleshooting

- `playwright` missing: `pip install playwright && python -m playwright install chromium`.
- Very few files: the game may load everything from one bundle (normal) or behind a start screen the random taps
  never pass; raise `--explore`, or capture again after adding a selector to `CLICKABLES_JS`.
- `readable/` not made: Node.js is missing; install it or read the minified files with an editor's formatter.
- Local copy shows a blank screen: read "Does the copy run locally?" in the report; usually a blocked backend the
  game waits for at start (stub it in the new backend) or an absolute URL to the old host (rewrite it).
