#!/usr/bin/env python3
"""Copy everything a public web game serves into a local folder an agent can develop from.

Only reads: GET requests to the game's own host, plus static files from CDNs. Every write (POST/PUT/...), every call
to a known backend or analytics host and every WebSocket is blocked and only recorded, so the owner's database,
rooms and stats never see us.

Phases: static crawl -> hidden headless browser plays the page (finds files loaded at run time) -> crawl again ->
source maps (original source, if published) -> readable copies of minified code -> fingerprint (engine, framework,
backend, keys, owner traces) -> local run check -> TAKEOVER.md + manifest.json.

Usage:  python web_takeover.py https://some-game.example.dev [--out DIR] [--explore 60] [--force]
"""
from __future__ import annotations

import argparse
import base64
import http.server
import io
import json
import random
import re
import shutil
import socketserver
import subprocess
import sys
import threading
import time
from dataclasses import dataclass, field
from functools import partial
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import unquote, urljoin, urlsplit
from urllib.request import Request, urlopen

from playwright.sync_api import BrowserContext, Page, Route, WebSocketRoute, sync_playwright
from playwright.sync_api import Error as PWError

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36"
IPHONE_UA = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1"
ASSET_EXT = set(
    "html htm js mjs cjs css json webmanifest map txt xml svg png jpg jpeg gif webp avif ico bmp mp3 ogg oga wav m4a "
    "aac flac mp4 webm woff woff2 ttf otf eot wasm glb gltf bin atlas fnt csv md pck data unityweb br gz glsl frag vert "
    "tmx tsx ldtk fbx obj mtl ktx2 basis dds".split()
)
TEXT_EXT = set("html htm js mjs cjs css json webmanifest map txt xml svg csv md glsl frag vert tmx tsx ldtk atlas fnt".split())
EXT_ALT = "|".join(sorted(ASSET_EXT, key=len, reverse=True))
# hosts we never call: databases, auth, realtime, analytics (recorded as "backend seen" instead)
BACKEND_HOSTS = re.compile(
    r"firebaseio\.com|firestore\.googleapis|identitytoolkit|securetoken|firebaseinstallations|firebaselogging|"
    r"supabase\.co|pocketbase|appwrite|playfab|colyseus|pusher|ably\.io|google-analytics|googletagmanager|"
    r"analytics|cloudflareinsights|plausible|clarity\.ms|sentry\.io|hotjar|mixpanel|segment\.(io|com)|doubleclick|"
    r"facebook\.(com|net)|accounts\.google\.com|apis\.google\.com",
    re.I,
)
RX_QUOTED = re.compile(r"""["'`]((?:https?:)?(?:\.{0,2}/)?[A-Za-z0-9_\-./%~@+]+?\.(?:""" + EXT_ALT + r"""))(?:\?[^"'`\s]*)?["'`]""")
RX_CSS_URL = re.compile(r"""url\(\s*["']?([^"')\s]+)["']?\s*\)""")
RX_SRCMAP = re.compile(r"""[#@]\s*sourceMappingURL=([^\s*'"]+)""")
RX_HTML_ATTR = re.compile(r"""(?:src|href|data-src|poster)\s*=\s*["']([^"'#]+)""")
RX_SRCSET = re.compile(r"""srcset\s*=\s*["']([^"']+)""")
RX_DYNAMIC = re.compile(r"""(?:`[^`\s<>]*\$\{[^`\s<>]*\.(?:""" + EXT_ALT + r""")`|["'][^"'\s<>]*["']\s*\+\s*\w+\s*\+\s*["']\.(?:""" + EXT_ALT + r""")["'])""")
RX_ENDPOINTS = [
    re.compile(r"""fetch\(\s*([^,)]{1,160})"""),
    re.compile(r"""new\s+WebSocket\(\s*([^,)]{1,160})"""),
    re.compile(r"""EventSource\(\s*([^,)]{1,160})"""),
    re.compile(r"""["'`](/api/[^"'`\s]*)"""),
    re.compile(r"""(wss?://[^"'`\s]+)"""),
]
RX_STORE = re.compile(r"""(?:localStorage|sessionStorage)\.(?:getItem|setItem|removeItem)\(\s*["'`]([^"'`]+)""")
FINGERPRINTS: list[tuple[str, str, str]] = [
    ("engine", "Phaser", r"Phaser\.(Game|Scene)|phaser(\.min)?\.js"),
    ("engine", "PixiJS", r"PIXI\.(Application|Sprite)|pixi(\.min)?\.js"),
    ("engine", "Three.js", r"THREE\.(Scene|WebGLRenderer)|three(\.module)?(\.min)?\.js"),
    ("engine", "Babylon.js", r"BABYLON\.Engine"),
    ("engine", "PlayCanvas", r"pc\.Application|playcanvas"),
    ("engine", "Unity WebGL", r"createUnityInstance|UnityLoader|\.loader\.js"),
    ("engine", "Godot", r"new Engine\(|godot|\.pck\b"),
    ("engine", "Construct 3", r"c3runtime|C3\.Plugins"),
    ("engine", "GameMaker", r"GameMaker|GMS2|runner\.js"),
    ("engine", "Cocos", r"cc\.game|cocos2d"),
    ("engine", "Kaboom/Kaplay", r"kaboom\(|kaplay\("),
    ("engine", "plain canvas 2D", r"getContext\(\s*['\"]2d['\"]"),
    ("engine", "WebGL (direct)", r"getContext\(\s*['\"](webgl2?|experimental-webgl)['\"]"),
    ("framework", "React", r"react-dom|__REACT_DEVTOOLS|createRoot\(|React\.createElement"),
    ("framework", "Vue", r"createApp\(|__VUE__|vue(\.runtime)?(\.global)?(\.prod)?\.js"),
    ("framework", "Svelte", r"svelte|SvelteComponent"),
    ("framework", "Preact", r"preact"),
    ("framework", "Next.js", r"/_next/|__NEXT_DATA__"),
    ("framework", "Nuxt", r"/_nuxt/|__NUXT__"),
    ("bundler", "webpack", r"webpackChunk|__webpack_require__"),
    ("bundler", "Vite", r"/assets/index-[A-Za-z0-9_-]{6,}\.js|import\.meta\.env|vite"),
    ("bundler", "Parcel", r"parcelRequire"),
    ("backend", "Firebase", r"initializeApp\(|firebaseConfig|firebase(-app)?(-compat)?\.js|firebaseio\.com"),
    ("backend", "Supabase", r"supabase\.co|createClient\(\s*['\"]https://[a-z0-9]+\.supabase"),
    ("backend", "Cloudflare Worker / own API", r"['\"`]/api/"),
    ("backend", "Socket.IO", r"socket\.io"),
    ("backend", "PeerJS / WebRTC", r"new Peer\(|RTCPeerConnection"),
    ("backend", "Google sign-in", r"accounts\.google\.com/gsi|google\.accounts\.id"),
    ("backend", "Service worker", r"serviceWorker\.register"),
    ("analytics", "Google Analytics", r"gtag\(|googletagmanager|G-[A-Z0-9]{6,}"),
    ("analytics", "Cloudflare Web Analytics", r"cloudflareinsights|beacon\.min\.js"),
    ("analytics", "Plausible / other", r"plausible\.io|umami|clarity\.ms"),
]
SECRETS: list[tuple[str, str]] = [
    ("Google / Firebase API key (client key, public by design)", r"AIza[0-9A-Za-z_\-]{35}"),
    ("Stripe key", r"(?:pk|sk|rk)_(?:live|test)_[0-9A-Za-z]{10,}"),
    ("JWT (e.g. Supabase anon key)", r"eyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"),
    ("named secret / token", r"""(?i)(?:api[_-]?key|secret|token|password)\s*[:=]\s*["'][^"'\s]{12,}["']"""),
]
OWNER_TRACES: list[tuple[str, str]] = [
    ("contact link (mailto)", r"""mailto:([^"'?\s>]+)"""),
    ("email", r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
    ("Firebase project", r"""projectId\s*:\s*["']([^"']+)"""),
    ("social link", r"(?:instagram|facebook|threads|twitter|x|youtube|tiktok|patreon|ko-fi|buymeacoffee|discord)\.(?:com|net|gg)/[A-Za-z0-9_./-]+"),
    ("share / canonical URL", r"""(?:og:url|canonical)["'][^>]*?(?:content|href)=["']([^"']+)"""),
    ("credit text", r"(?i)(?:made by|created by|©|copyright|作者|製作|鳴謝)[^<\n]{0,60}"),
]
CLICKABLES_JS = """() => {
  const sel = 'button,[role=button],a[href],input[type=button],input[type=submit],[onclick],canvas,.btn,[data-action]';
  const out = [];
  for (const e of document.querySelectorAll(sel)) {
    if (e.disabled) continue;
    if (e.tagName === 'A') { try { if (new URL(e.href, location.href).origin !== location.origin) continue; } catch (x) { continue; } }
    const r = e.getBoundingClientRect(), s = getComputedStyle(e);
    if (r.width < 4 || r.height < 4 || s.visibility === 'hidden' || s.display === 'none' || r.bottom < 0 || r.top > innerHeight) continue;
    out.push([r.left + r.width * (0.2 + 0.6 * Math.random()), r.top + r.height * (0.2 + 0.6 * Math.random()), e.tagName]);
  }
  return out;
}"""


def ext_of(path: str) -> str:
    name = path.rsplit("/", 1)[-1]
    return name.rsplit(".", 1)[-1].lower() if "." in name else ""


def local_rel(path: str) -> str:
    p = unquote(path)
    if p.endswith("/"):
        p += "index.html"
    p = re.sub(r'[<>:"|?*\x00-\x1f]', "_", p)
    parts = [x for x in p.split("/") if x not in ("", ".", "..")]
    return "/".join(parts) or "index.html"


def http_get(url: str, timeout: float = 30) -> tuple[int, str, bytes]:
    req = Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    try:
        with urlopen(req, timeout=timeout) as r:
            return int(r.status), str(r.headers.get("Content-Type", "")), bytes(r.read())
    except HTTPError as e:
        return int(e.code), "", b""
    except (URLError, TimeoutError, OSError):
        return 0, "", b""


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    """Static file server for the local run check, without a log line per request."""

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002 (name fixed by the base class)
        return


def mask(s: str) -> str:
    return s[:6] + "…" + f"({len(s)} chars)"


@dataclass
class Takeover:
    base: str
    out: Path
    max_files: int = 5000
    delay: float = 0.05
    host: str = ""
    site: Path = field(init=False)
    queue: list[str] = field(default_factory=lambda: [])
    seen: set[str] = field(default_factory=lambda: set())
    files: dict[str, dict[str, Any]] = field(default_factory=lambda: {})
    locals: set[str] = field(default_factory=lambda: set())   # local paths already written
    missing: dict[str, int] = field(default_factory=lambda: {})
    endpoints: set[str] = field(default_factory=lambda: set())
    blocked: set[str] = field(default_factory=lambda: set())
    websockets: set[str] = field(default_factory=lambda: set())
    dynamic: set[str] = field(default_factory=lambda: set())
    store_keys: set[str] = field(default_factory=lambda: set())
    external: dict[str, str] = field(default_factory=lambda: {})
    notes: list[str] = field(default_factory=lambda: [])
    recovered: dict[str, int] = field(default_factory=lambda: {})
    readable: list[str] = field(default_factory=lambda: [])
    local_check: dict[str, Any] = field(default_factory=lambda: {})

    def __post_init__(self) -> None:
        self.host = urlsplit(self.base).netloc
        self.site = self.out / "site"
        self.site.mkdir(parents=True, exist_ok=True)

    # ---------- static crawl ----------
    def add_ref(self, from_url: str, ref: str) -> None:
        ref = ref.strip()
        if not ref or re.match(r"^(data:|blob:|mailto:|tel:|javascript:|#|about:)", ref):
            return
        try:
            u = urlsplit(urljoin(from_url, ref))
        except ValueError:
            return
        if u.scheme not in ("http", "https"):
            return
        if u.netloc != self.host:
            self.external.setdefault(f"{u.scheme}://{u.netloc}{u.path}", "referenced")
            return
        path = u.path or "/"
        if path in self.seen:
            return
        e = ext_of(path)
        if path.endswith("/") or e in ASSET_EXT:
            self.seen.add(path)
            self.queue.append(path)
        elif e == "":
            self.endpoints.add(f"{path}   (referenced in code)")

    def scan_text(self, path: str, text: str) -> None:
        url = f"{urlsplit(self.base).scheme}://{self.host}{path}"
        # a path string in a script is resolved by the page that runs it, not by the script's own folder
        quoted_from = self.base if ext_of(path) in ("js", "mjs", "cjs") else url
        for m in RX_QUOTED.finditer(text):
            self.add_ref(quoted_from, m.group(1))
        for rx in (RX_CSS_URL, RX_SRCMAP):
            for m in rx.finditer(text):
                self.add_ref(url, m.group(1))
        if ext_of(path) in ("html", "htm") or path.endswith("/"):
            for m in RX_HTML_ATTR.finditer(text):
                self.add_ref(url, m.group(1))
            for m in RX_SRCSET.finditer(text):
                for part in m.group(1).split(","):
                    self.add_ref(url, part.strip().split(" ")[0])
        for m in RX_DYNAMIC.finditer(text):
            self.dynamic.add(f"{path}  ->  {m.group(0)[:160]}")
        for rx in RX_ENDPOINTS:
            for m in rx.finditer(text):
                ep = m.group(1).strip()
                if re.fullmatch(r"[\w$.]+", ep):   # fetch(req): a variable, nothing to learn from it
                    continue
                self.endpoints.add(f"{ep[:160]}   (in {path})")
        for m in RX_STORE.finditer(text):
            self.store_keys.add(m.group(1))

    def save(self, path: str, body: bytes, ctype: str, via: str) -> Path:
        rel = local_rel(path)
        if ext_of(rel) == "" and "html" in ctype:
            rel += "/index.html"
        dest = self.site / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(body)
        self.locals.add(rel)
        self.files[path] = {"local": rel, "bytes": len(body), "type": ctype.split(";")[0], "via": via}
        return dest

    def crawl(self, via: str) -> None:
        origin = f"{urlsplit(self.base).scheme}://{self.host}"
        while self.queue and len(self.files) < self.max_files:
            path = self.queue.pop(0)
            if path in self.files or local_rel(path) in self.locals:   # "/" and "/index.html" are one file
                continue
            status, ctype, body = http_get(origin + path)
            time.sleep(self.delay)
            if status != 200:
                self.missing[path] = status
                continue
            self.missing.pop(path, None)
            self.save(path, body, ctype, via)
            if ext_of(path) in TEXT_EXT or path.endswith("/") or "text" in ctype or "javascript" in ctype or "json" in ctype:
                self.scan_text(path, body.decode("utf-8", "replace"))
        if self.queue:
            self.notes.append(f"Stopped at --max-files {self.max_files}; {len(self.queue)} paths still queued.")

    # ---------- headless browser ----------
    def on_route(self, route: Route) -> None:
        req = route.request
        u = urlsplit(req.url)
        if req.method != "GET" or BACKEND_HOSTS.search(u.netloc):
            self.blocked.add(f"{req.method} {u.netloc}{u.path}")
            route.abort()
            return
        if u.netloc == self.host:
            if req.resource_type in ("xhr", "fetch") and ext_of(u.path) not in ASSET_EXT:
                self.endpoints.add(f"GET {u.path}   (called at run time)")
            elif u.path not in self.seen:
                self.seen.add(u.path)
                self.queue.append(u.path)
        elif req.resource_type in ("script", "stylesheet", "font", "image", "media"):
            self.external[f"{u.scheme}://{u.netloc}{u.path}"] = req.resource_type
        route.continue_()

    def on_ws(self, ws: WebSocketRoute) -> None:
        self.websockets.add(ws.url)   # never connected to the real server

    def explore(self, page: Page, seconds: float, rng: random.Random) -> int:
        clicks, end = 0, time.time() + seconds
        while time.time() < end:
            try:
                targets: list[list[Any]] = page.evaluate(CLICKABLES_JS)
                if targets and rng.random() < 0.85:
                    x, y, _tag = rng.choice(targets)
                    page.mouse.click(float(x), float(y))
                else:
                    page.mouse.click(rng.uniform(10, 380), rng.uniform(60, 800))
                clicks += 1
                if rng.random() < 0.05:
                    page.keyboard.press("Escape")
                page.wait_for_timeout(rng.uniform(150, 450))
                if urlsplit(page.url).netloc != self.host:
                    page.goto(self.base, wait_until="load", timeout=30000)
            except PWError:
                try:
                    page.goto(self.base, wait_until="load", timeout=30000)
                except PWError:
                    break
        return clicks

    def browse(self, seconds: float) -> None:
        rng = random.Random(1)
        with sync_playwright() as pw:
            browser = pw.chromium.launch(headless=True, args=["--mute-audio", "--autoplay-policy=no-user-gesture-required"])
            phone: dict[str, Any] = {"viewport": {"width": 390, "height": 844}, "device_scale_factor": 2, "is_mobile": True, "has_touch": True}
            runs: list[tuple[str, dict[str, Any], float]] = [
                ("phone", {**phone, "user_agent": IPHONE_UA}, seconds),
                ("desktop", {"viewport": {"width": 1440, "height": 900}, "user_agent": UA}, min(15.0, seconds / 3)),
            ]
            for name, opts, secs in runs:
                ctx: BrowserContext = browser.new_context(service_workers="block", **opts)
                ctx.route("**/*", self.on_route)
                ctx.route_web_socket(re.compile(".*"), self.on_ws)
                ctx.on("page", lambda p: p.close() if p.opener() else None)   # pop-ups (sign-in, share) are closed at once
                page = ctx.new_page()
                page.on("dialog", lambda d: d.dismiss())
                errors: list[str] = []
                page.on("pageerror", lambda e, errs=errors: errs.append(str(e)[:200]))
                try:
                    page.goto(self.base, wait_until="load", timeout=45000)
                    try:
                        page.wait_for_load_state("networkidle", timeout=15000)
                    except PWError:
                        pass
                    page.screenshot(path=str(self.out / f"screenshot-live-{name}.png"))
                    clicks = self.explore(page, secs, rng)
                    keys: list[str] = page.evaluate("() => [...Object.keys(localStorage), ...Object.keys(sessionStorage)]")
                    self.store_keys.update(keys)
                    self.notes.append(f"Browser ({name}): {clicks} taps in {secs:.0f} s; {len(errors)} page errors while backends were blocked.")
                except PWError as e:
                    self.notes.append(f"Browser ({name}) failed: {str(e)[:200]}")
                ctx.close()
            browser.close()

    # ---------- source maps ----------
    def sourcemaps(self) -> None:
        origin = f"{urlsplit(self.base).scheme}://{self.host}"
        rec = self.out / "recovered-src"
        for path, info in list(self.files.items()):
            if ext_of(path) not in ("js", "mjs", "cjs", "css"):
                continue
            text = (self.site / info["local"]).read_text("utf-8", "replace")
            m = list(RX_SRCMAP.finditer(text[-4000:]))
            raw: str | None = None
            if m and m[-1].group(1).startswith("data:"):
                try:
                    raw = base64.b64decode(m[-1].group(1).split(",", 1)[1]).decode("utf-8", "replace")
                except ValueError:
                    raw = None
            else:
                map_path = urlsplit(urljoin(origin + path, m[-1].group(1))).path if m else path + ".map"
                if map_path in self.files:
                    raw = (self.site / self.files[map_path]["local"]).read_text("utf-8", "replace")
                elif urlsplit(urljoin(origin + path, map_path)).netloc in ("", self.host):
                    status, ctype, body = http_get(origin + map_path)
                    time.sleep(self.delay)
                    if status == 200 and body[:1] in (b"{", b")"):
                        self.save(map_path, body, ctype or "application/json", "source map")
                        raw = body.decode("utf-8", "replace")
            if not raw:
                continue
            try:
                sm: dict[str, Any] = json.loads(raw.lstrip(")]}'\n"))
            except json.JSONDecodeError:
                continue
            sources: list[str] = sm.get("sources") or []
            contents: list[str | None] = sm.get("sourcesContent") or []
            n = 0
            for src, content in zip(sources, contents, strict=False):
                if content is None:
                    continue
                name = re.sub(r"^[a-z]+:/*", "", src)
                parts = [p for p in name.split("/") if p not in ("", ".", "..")]
                if not parts:
                    continue
                if "node_modules" in parts:
                    parts = ["_deps", *parts[parts.index("node_modules") + 1 :]]
                dest = rec.joinpath(*[re.sub(r'[<>:"|?*]', "_", p) for p in parts])
                if dest.exists() and dest.read_text("utf-8", "replace") != content:
                    dest = dest.with_name(dest.stem + "." + Path(info["local"]).stem + dest.suffix)
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_text(content, "utf-8")
                n += 1
            if n:
                self.recovered[path] = n

    # ---------- readable copies of minified code ----------
    def make_readable(self) -> None:
        minified: list[tuple[str, str]] = []
        for path, info in self.files.items():
            if ext_of(info["local"]) not in ("js", "mjs", "css"):
                continue
            text = (self.site / info["local"]).read_text("utf-8", "replace")
            lines = text.splitlines() or [""]
            if len(text) > 4000 and (len(text) / len(lines) > 400 or max(len(x) for x in lines) > 5000):
                minified.append((path, info["local"]))
        if not minified:
            return
        npx = shutil.which("npx")
        rd = self.out / "readable"
        for _path, rel in minified:
            (rd / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(self.site / rel, rd / rel)
        if not npx:
            self.notes.append("Minified files copied to readable/ but not reformatted: npx (Node.js) not found.")
            return
        r = subprocess.run([npx, "--yes", "prettier@3.3.3", "--no-config", "--ignore-path", "", "--log-level", "warn", "--write", "."],
                           cwd=rd, capture_output=True, text=True, encoding="utf-8", timeout=900)
        self.readable = [rel for _p, rel in minified]
        if r.returncode != 0:
            self.notes.append(f"prettier reported problems (some readable/ files may still be minified): {(r.stderr or r.stdout)[:300]}")

    # ---------- fingerprint ----------
    def fingerprint(self) -> tuple[dict[str, dict[str, list[str]]], list[str], dict[str, set[str]]]:
        found: dict[str, dict[str, list[str]]] = {}
        secrets: list[str] = []
        traces: dict[str, set[str]] = {}
        for path, info in self.files.items():
            if ext_of(info["local"]) not in TEXT_EXT or ext_of(info["local"]) == "map":
                continue
            text = (self.site / info["local"]).read_text("utf-8", "replace")
            for cat, label, rx in FINGERPRINTS:
                if re.search(rx, text):
                    found.setdefault(cat, {}).setdefault(label, []).append(path)
            for label, rx in SECRETS:
                for m in re.finditer(rx, text):
                    secrets.append(f"{label}: {mask(m.group(0))} in {path}")
            for label, rx in OWNER_TRACES:
                for m in re.finditer(rx, text):
                    v = (m.group(1) if m.groups() else m.group(0)).strip()
                    if label == "email" and re.search(r"\.(png|jpg|webp|js|css)$|@\d|example\.", v):
                        continue
                    traces.setdefault(label, set()).add(f"{v[:120]}   ({path})")
        traces.setdefault("site host", set()).add(self.host)
        return found, sorted(set(secrets)), traces

    # ---------- does the copy run locally? ----------
    def run_local(self) -> None:
        handler = partial(QuietHandler, directory=str(self.site))
        handler_cls: Any = handler
        with socketserver.ThreadingTCPServer(("127.0.0.1", 0), handler_cls) as srv:
            srv.allow_reuse_address = True
            port = srv.server_address[1]
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            local = f"http://127.0.0.1:{port}/"
            errors: list[str] = []
            broken: list[str] = []
            with sync_playwright() as pw:
                browser = pw.chromium.launch(headless=True, args=["--mute-audio"])
                ctx = browser.new_context(service_workers="block", viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, user_agent=IPHONE_UA)

                def guard(route: Route) -> None:
                    u = urlsplit(route.request.url)
                    if route.request.method != "GET" or BACKEND_HOSTS.search(u.netloc):
                        route.abort()
                    else:
                        route.continue_()

                ctx.route("**/*", guard)
                ctx.route_web_socket(re.compile(".*"), lambda ws: None)
                page = ctx.new_page()
                page.on("pageerror", lambda e: errors.append(str(e)[:200]))
                page.on("console", lambda m: errors.append("console: " + m.text[:200]) if m.type == "error" else None)
                page.on("response", lambda r: broken.append(f"{r.status} {urlsplit(r.url).path}") if r.status >= 400 and "127.0.0.1" in r.url else None)
                try:
                    page.goto(local, wait_until="load", timeout=30000)
                    page.wait_for_timeout(6000)
                    page.screenshot(path=str(self.out / "screenshot-local.png"))
                except PWError as e:
                    errors.append("load failed: " + str(e)[:200])
                browser.close()
            srv.shutdown()
        self.local_check = {"errors": errors[:40], "missing_locally": sorted(set(broken))[:60]}

    # ---------- report ----------
    def report(self, started: float) -> Path:
        found, secrets, traces = self.fingerprint()
        by_type: dict[str, int] = {}
        for info in self.files.values():
            k = ext_of(info["local"]) or "other"
            by_type[k] = by_type.get(k, 0) + 1
        total_mb = sum(int(i["bytes"]) for i in self.files.values()) / 1e6
        took = time.time() - started
        md: list[str] = [f"# Takeover report: {self.base}", "", f"Captured {time.strftime('%Y-%m-%d %H:%M')} in {took:.0f} s by web_takeover.py.", ""]
        src_from = " (from " + ", ".join(self.recovered) + ")" if self.recovered else " (none published: we work from the shipped code)."
        md +=["## What we have", "", f"- **{len(self.files)} files, {total_mb:.1f} MB** in `site/` (runnable as a static site).",
              "- By type: " + ", ".join(f"{k} {v}" for k, v in sorted(by_type.items(), key=lambda kv: -kv[1])),
              f"- Original source recovered from source maps: **{sum(self.recovered.values())} files** in `recovered-src/`" + src_from,
              f"- Minified files with a reformatted copy in `readable/`: {len(self.readable)}."
              if self.readable else "- No minified files found: `site/` is already readable.",
              "- Screenshots: `screenshot-live-phone.png`, `screenshot-live-desktop.png`, `screenshot-local.png`.", ""]
        md +=["## What it is built with", ""]
        for cat in ("engine", "framework", "bundler", "backend", "analytics"):
            items = found.get(cat, {})
            shown = "; ".join(f"{k} ({len(v)} file{'s' if len(v) > 1 else ''}, e.g. `{v[0]}`)" for k, v in items.items())
            md.append(f"- **{cat}**: " + (shown or "none detected"))
        md +=["", "## Does the copy run locally?", ""]
        lc = self.local_check
        n_err, n_miss = len(lc.get("errors", [])), len(lc.get("missing_locally", []))
        md.append(f"- Loaded `site/` from a local server with backends blocked: {n_err} errors, {n_miss} missing files.")
        md +=[f"  - {x}" for x in lc.get("errors", [])[:20]]
        md +=[f"  - missing: {x}" for x in lc.get("missing_locally", [])[:30]]
        md +=["", "## Backend: what the game talks to (none of it was called)", ""]
        md +=["### Calls blocked during play"] + [f"- {x}" for x in sorted(self.blocked)] + [""]
        md +=["### WebSockets opened (never connected)"] + [f"- {x}" for x in sorted(self.websockets)] + [""]
        md +=["### Endpoints / routes found in code or at run time"] + [f"- {x}" for x in sorted(self.endpoints)] + [""]
        md +=["## Gaps", "", "### Missing on the live site (status path)"] + [f"- {s} {p}" for p, s in sorted(self.missing.items())] + [""]
        md +=["### Asset paths built at run time (check they were all captured)"] + [f"- {x}" for x in sorted(self.dynamic)] + [""]
        md +=["## Saves: localStorage / sessionStorage keys", ""] + [f"- `{x}`" for x in sorted(self.store_keys)] + [""]
        md +=["## Keys found in the shipped code (masked)", ""] + ([f"- {x}" for x in secrets] or ["- none"]) + [""]
        md +=["## Previous owner's traces to remove (names, contacts, domains, accounts)", ""]
        for label, vals in sorted(traces.items()):
            md +=[f"- **{label}**"] + [f"  - {v}" for v in sorted(vals)[:25]]
        md +=["", "## External hosts", ""] + [f"- {u} ({t})" for u, t in sorted(self.external.items())][:200] + [""]
        md +=["## Notes", ""] + [f"- {x}" for x in self.notes] + [""]
        path = self.out / "TAKEOVER.md"
        path.write_text("\n".join(md), "utf-8")
        manifest = {"base": self.base, "files": self.files, "missing": self.missing, "endpoints": sorted(self.endpoints), "blocked": sorted(self.blocked),
                    "websockets": sorted(self.websockets), "dynamic": sorted(self.dynamic), "storage_keys": sorted(self.store_keys),
                    "external": self.external, "recovered": self.recovered, "readable": self.readable, "fingerprints": found,
                    "local_check": self.local_check, "notes": self.notes}
        (self.out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), "utf-8")
        return path


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url")
    ap.add_argument("--out", type=Path, help="output folder (default ~/Games/<host name>)")
    ap.add_argument("--explore", type=float, default=60, help="seconds the hidden browser taps around the game (default 60)")
    ap.add_argument("--max-files", type=int, default=5000)
    ap.add_argument("--force", action="store_true", help="write into a folder that is not empty")
    a = ap.parse_args()
    # Chinese folder names on a cp1252 console
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace", line_buffering=True)
    url: str = a.url
    out_arg: Path | None = a.out
    explore: float = a.explore
    max_files: int = a.max_files
    force: bool = a.force
    base = url if re.match(r"^https?://", url) else "https://" + url
    sp = urlsplit(base)
    base = f"{sp.scheme}://{sp.netloc}{sp.path or '/'}"
    out = out_arg or Path.home() / "Games" / re.sub(r"[^a-z0-9]+", "-", sp.netloc.split(".")[0].lower())
    if out.exists() and any(out.iterdir()) and not force:
        print(f"{out} is not empty. Pick another --out, or --force to write into it (it never deletes files).")
        return 2
    started = time.time()
    t = Takeover(base=base, out=out, max_files=max_files)
    seeds = ("/", "/index.html", "/manifest.json", "/manifest.webmanifest", "/site.webmanifest", "/sw.js", "/service-worker.js", "/robots.txt", "/favicon.ico")
    for seed in seeds:
        t.add_ref(base, seed)
    t.add_ref(base, sp.path or "/")
    print("1/6 static crawl ..."); t.crawl("static")
    for seed in seeds[2:]:
        t.missing.pop(seed, None)   # guessed PWA files: a 404 there is not a gap
    print(f"2/6 hidden browser, {explore:.0f} s of tapping (muted, backends blocked) ..."); t.browse(explore)
    print("3/6 fetching what the browser found ..."); t.crawl("browser")
    print("4/6 source maps ..."); t.sourcemaps()
    print("5/6 readable copies of minified code ..."); t.make_readable()
    print("6/6 local run check ..."); t.run_local()
    rep = t.report(started)
    print(f"\nDone: {len(t.files)} files, {len(t.missing)} missing, {sum(t.recovered.values())} source files recovered.\nReport: {rep}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
