"""Stop hook: before Claude ends its turn, check for leftovers and for code edited but never tested.

Why (Nelson, 2026-12-02): "clean up after yourself" and "run the tests before saying done" were prose rules agents
forgot. This makes them mechanical, without trapping the agent: it blocks the stop once with a list; on the retry
(`stop_hook_active`) it always lets go, so the agent can answer "left running on purpose" or "a typo, no test needed".

Checks, in the session's working directory:
1. Processes still running whose command line contains the project folder and whose program is a dev runtime (node,
   python, deno, bun, godot, ...). Other projects' background processes (e.g. Wyze) never match.
2. New untracked files in the git repo, created since the session started (stray scratch files belong in the
   scratchpad; files that belong to the work should be committed).
3. Commits made this session in a repo with a STATUS.md that was not updated (see the project-method skill).
4. New documents (under docs/ or root .md) missing from the AGENTS.md must-read index, in repos with a STATUS.md.
0. The turn's final reply is mostly English (any folder), unless Nelson asked for English in his last prompt.
5. Code files in the project edited in this turn with no test, lint or type-check command run after the last edit.
6. Living documents (AGENTS, BRIEF, ARCHITECTURE, SPEC, DECISIONS, STATUS) over their character cap, if touched this session.
7. Decision, spec, architecture, steering or trial files changed in this turn but not the design-rationale document.
Off switch: env CLAUDE_STOP_CHECK=0.
"""
import json
import math
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

RUNTIMES = re.compile(r"^(node|python\d*(\.\d+)?|pythonw|py|deno|bun|godot.*|java|dotnet|ruby|php|uvicorn|gunicorn|vite|esbuild|wrangler|workerd)(\.exe)?$", re.I)
CODE_EXT = {".py", ".pyi", ".ts", ".tsx", ".mts", ".cts", ".js", ".jsx", ".mjs", ".cjs", ".gd", ".cs", ".go", ".rs", ".html", ".css", ".vue", ".svelte", ".sql"}
EDIT_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
# Substring match on purpose (catches run_tests.py, verify_gate.py): a missed nag costs less than a false one.
CHECK_CMD = re.compile(r"(test|verify|tsc|mypy|pyright|ruff|eslint|biome|lint|check|cargo|godot|playwright|npm\s+run|pnpm|yarn)", re.I)
MAX_ITEMS = 10


def norm(p: str) -> str:
    return p.replace("\\", "/").rstrip("/").lower()


def processes() -> list[tuple[int, int, str, str]]:
    """(pid, parent pid, program name, command line) for every process."""
    rows: list[tuple[int, int, str, str]] = []
    if os.name == "nt":
        ps = ("Get-CimInstance Win32_Process | Select-Object ProcessId,ParentProcessId,Name,CommandLine "
              "| ConvertTo-Json -Compress")
        r = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", ps], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=30)
        for p in json.loads(r.stdout or "[]"):
            rows.append((int(p["ProcessId"]), int(p["ParentProcessId"] or 0), p["Name"] or "", p["CommandLine"] or ""))
    else:
        r = subprocess.run(["ps", "-eo", "pid=,ppid=,comm=,args="], capture_output=True, text=True, timeout=30)
        for line in r.stdout.splitlines():
            parts = line.split(None, 3)
            if len(parts) == 4:
                rows.append((int(parts[0]), int(parts[1]), parts[2], parts[3]))
    return rows


def leftover_processes(project: str) -> list[str]:
    rows = processes()
    parent = {pid: ppid for pid, ppid, _, _ in rows}
    mine: set[int] = set()
    pid = os.getpid()
    while pid and pid not in mine:  # this hook and the Claude process tree above it
        mine.add(pid)
        pid = parent.get(pid, 0)
    found = []
    for pid, _, name, cmd in rows:
        # The folder must end at a separator or quote: "bio loc" must not match "bio loc app" (a real false alarm).
        inside = re.search(re.escape(project) + r"(?=[/\"']|$)", norm(cmd))
        if pid in mine or not RUNTIMES.match(Path(name).name) or not inside:
            continue
        cmd = cmd.strip()
        found.append(f"pid {pid} {name}: {cmd if len(cmd) <= 160 else '...' + cmd[-157:]}")  # the tail names the script
    return found


def session_start(transcript: Path) -> float:
    with transcript.open(encoding="utf-8") as f:
        for line in f:
            stamp = json.loads(line).get("timestamp")
            if stamp:
                return datetime.fromisoformat(stamp.replace("Z", "+00:00")).timestamp()
    return transcript.stat().st_mtime


def new_untracked(cwd: Path, since: float) -> list[str]:
    r = subprocess.run(["git", "-C", str(cwd), "status", "--porcelain", "--untracked-files=all"], capture_output=True,
                       text=True, encoding="utf-8", errors="replace", timeout=30)
    if r.returncode != 0:
        return []
    found = []
    for line in r.stdout.splitlines():
        if line.startswith("?? "):
            rel = line[3:].strip('"')
            p = cwd / rel
            try:
                if p.stat().st_mtime >= since:
                    found.append(rel)
            except OSError:
                continue
    return found


def status_not_updated(cwd: Path, since: float) -> bool:
    """True when this session committed in a repo that has a STATUS.md but never touched it (project-method skill)."""
    def git(*args: str) -> str:
        r = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=30)
        return r.stdout.strip() if r.returncode == 0 else ""
    root = git("rev-parse", "--show-toplevel")
    if not root or not (Path(root) / "STATUS.md").is_file():
        return False
    commits = git("log", f"--since=@{int(since)}", "--format=%H")
    if not commits:
        return False
    touched = git("log", f"--since=@{int(since)}", "--format=", "--name-only", "--", "STATUS.md")
    dirty = git("status", "--porcelain", "--", "STATUS.md")
    return not touched and not dirty


def unindexed_docs(cwd: Path, since: float) -> list[str]:
    """Documents added this session that the AGENTS.md must-read index does not mention (project-method skill).
    Only in repos that follow the skill (they have STATUS.md), so older projects are not nagged."""
    def git(*args: str) -> list[str]:
        r = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=30)
        return [x.strip().strip('"') for x in r.stdout.splitlines() if x.strip()] if r.returncode == 0 else []
    top = git("rev-parse", "--show-toplevel")
    if not top:
        return []
    root = Path(top[0])
    index = root / "AGENTS.md"
    if not (root / "STATUS.md").is_file() or not index.is_file():
        return []
    added = git("log", f"--since=@{int(since)}", "--diff-filter=A", "--format=", "--name-only")
    added += [line[3:] for line in git("status", "--porcelain", "--untracked-files=all") if line.startswith("?? ")]
    text = index.read_text(encoding="utf-8", errors="replace").replace("\\", "/")
    missing = []
    for rel in dict.fromkeys(a.replace("\\", "/") for a in added):
        is_doc = rel.startswith("docs/") or ("/" not in rel and rel.endswith(".md"))
        if not is_doc or rel in {"AGENTS.md", "CLAUDE.md", "README.md", "STATUS.md"} or not (root / rel).exists():
            continue
        parts = rel.split("/")
        folders = ["/".join(parts[:i]) + "/" for i in range(1, len(parts))]
        if Path(rel).name not in text and not any(f in text for f in folders if f != "docs/"):
            missing.append(rel)
    return missing


# Living documents and their character caps (project-method references/documents.md). A cap is where to cut or
# split. Characters, not lines: a line cap taught agents to squeeze several facts into one very long line.
DOC_CAPS = {"AGENTS.md": 12_000, "BRIEF.md": 6_000, "ARCHITECTURE.md": 22_000, "SPEC.md": 30_000,
            "DECISIONS.md": 15_000, "STATUS.md": 10_000}


def oversize_docs(cwd: Path, since: float) -> list[str]:
    """Living documents over their cap that this session changed (committed or uncommitted). Only in repos that follow
    the skill (they have STATUS.md), and only when touched, so an old oversize file nags the session that grows it."""
    def git(*args: str) -> str:
        r = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=30)
        return r.stdout if r.returncode == 0 else ""
    top = git("rev-parse", "--show-toplevel").strip()
    if not top or not (Path(top) / "STATUS.md").is_file():
        return []
    root = Path(top)
    touched = set(git("log", f"--since=@{int(since)}", "--format=", "--name-only").split())
    touched |= {line[3:].strip('"') for line in git("status", "--porcelain").splitlines()}
    found = []
    for name, cap in DOC_CAPS.items():
        path = root / name
        if name in touched and path.is_file():
            chars = len(path.read_text(encoding="utf-8", errors="replace"))
            if chars > cap:
                found.append(f"{name}: {chars:,} characters (cap {cap:,})")
    return found


RATIONALE_DOC = "docs/design-philosophy-and-rationale.md"  # design-rationale skill's default location
# Files whose change usually means a decision, a design turn or an experiment result settled this turn.
DESIGN_FILES = re.compile(r"^(DECISIONS|SPEC|ARCHITECTURE|BRIEF)\.md$|(^|/)(steering|prompts?|trials)/", re.I)


def turn_start(transcript: Path) -> float:
    """Timestamp of Nelson's last prompt, so the rationale check looks at this turn only and fires once per turn."""
    stamp = 0.0
    for line in transcript.read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            if is_prompt(row) and row.get("timestamp"):
                stamp = datetime.fromisoformat(row["timestamp"].replace("Z", "+00:00")).timestamp()
    return stamp


def rationale_not_updated(cwd: Path, since: float) -> str:
    """A reminder when this turn changed decision, spec, architecture, steering or trial files but not the design
    rationale document (design-rationale skill; Nelson, 2026-12-16: the reasoning behind decisions was lost in chat).
    Projects without the document are reminded only if they follow project-method (they have STATUS.md)."""
    def git(*args: str) -> list[str]:
        r = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=30)
        return [x.strip().strip('"') for x in r.stdout.splitlines() if x.strip()] if r.returncode == 0 else []
    top = git("rev-parse", "--show-toplevel")
    if not top or since <= 0:
        return ""
    root = Path(top[0])
    has_doc = (root / RATIONALE_DOC).is_file()
    if not has_doc and not (root / "STATUS.md").is_file():
        return ""
    # Round up: git compares whole seconds, and rounding down let a commit from just before the prompt count.
    changed = set(git("log", f"--since=@{math.ceil(since)}", "--format=", "--name-only"))
    for line in git("status", "--porcelain", "--untracked-files=all"):
        rel = line[3:].strip('"')
        try:
            if (root / rel).stat().st_mtime >= since:  # uncommitted edits from earlier turns do not count
                changed.add(rel)
        except OSError:
            continue
    changed = {c.replace("\\", "/") for c in changed}
    if RATIONALE_DOC in changed:
        return ""
    design = sorted(c for c in changed if DESIGN_FILES.search(c))
    if not design:
        return ""
    files = ", ".join(design[:5])
    if has_doc:
        return (f"This turn changed {files} but not {RATIONALE_DOC}. If the reasoning behind it (Nelson's questions, "
                "examples, pushback, options weighed, evidence, what overturned an assumption) passes the six-month "
                "test, fold it into the section that owns the question now (design-rationale skill); otherwise say in "
                "one line why nothing needs recording.")
    return (f"This turn changed {files}, and the project has no {RATIONALE_DOC}. If the reasoning behind it is worth "
            "keeping, propose starting the document to Nelson (design-rationale skill); otherwise ignore this.")


def is_prompt(row: dict) -> bool:
    if row.get("type") != "user" or row.get("isMeta"):
        return False
    content = (row.get("message") or {}).get("content")
    if isinstance(content, str):
        return True
    return isinstance(content, list) and any(b.get("type") == "text" for b in content) and not any(
        b.get("type") == "tool_result" for b in content)


CODE_BLOCK = re.compile(r"```.*?```", re.S)
NOT_PROSE = re.compile(r"`[^`\n]*`|https?://\S+|\]\([^)]*\)|\S*[/\\]\S*")  # inline code, URLs, link targets, paths
CJK = re.compile(r"[㐀-䶿一-鿿豈-﫿]")
LATIN = re.compile(r"[A-Za-z]")
ENGLISH_ASKED = re.compile(r"\benglish\b|英文", re.I)


def text_of(row: dict) -> str:
    content = (row.get("message") or {}).get("content")
    if isinstance(content, str):
        return content
    return "\n".join(b.get("text", "") for b in content or [] if b.get("type") == "text")


def mostly_english(text: str) -> bool:
    prose = NOT_PROSE.sub(" ", CODE_BLOCK.sub(" ", text))
    cjk, latin = len(CJK.findall(prose)), len(LATIN.findall(prose))
    return cjk + latin >= 60 and cjk / (cjk + latin) < 0.3


def language_problems(data: dict, transcript: Path) -> tuple[bool, bool]:
    """(final reply mostly English, progress notes mostly English) for this turn. Global CLAUDE.md: everything Nelson
    reads is Traditional Chinese. Calibrated 2026-12-02 on 114 real texts: Chinese ones scored >= 0.51 CJK share,
    English ones 0.00, so the 0.3 line has room on both sides."""
    if os.environ.get("CLAUDE_CODE_ENTRYPOINT", "").startswith("sdk"):
        return False, False  # claude -p and SDK runs are scripts, not Nelson: output language is the script's business
    rows = [json.loads(line) for line in transcript.read_text(encoding="utf-8").splitlines() if line.strip()] if transcript.is_file() else []
    start = max((i for i, r in enumerate(rows) if is_prompt(r)), default=-1)
    if start >= 0 and ENGLISH_ASKED.search(text_of(rows[start])):
        return False, False  # Nelson asked for English in this prompt
    reply, notes = "", ""
    for r in rows[start + 1:]:
        if r.get("type") != "assistant":
            continue
        blocks = (r.get("message") or {}).get("content") or []
        text = "\n".join(b.get("text", "") for b in blocks if b.get("type") == "text")
        if any(b.get("type") == "tool_use" for b in blocks):
            notes += "\n" + reply + "\n" + text  # text with or before a tool call is a progress note
            reply = ""
        else:
            reply += "\n" + text
    return mostly_english(data.get("last_assistant_message") or reply), mostly_english(notes)


def untested_edits(transcript: Path, project: str) -> list[str]:
    rows = [json.loads(line) for line in transcript.read_text(encoding="utf-8").splitlines() if line.strip()]
    start = max((i for i, r in enumerate(rows) if is_prompt(r)), default=0)
    edited: list[str] = []
    for r in rows[start:]:
        if r.get("type") != "assistant":
            continue
        for block in (r.get("message") or {}).get("content") or []:
            if block.get("type") != "tool_use":
                continue
            inp = block.get("input") or {}
            if block.get("name") in EDIT_TOOLS:
                fp = inp.get("file_path") or inp.get("notebook_path") or ""
                if Path(fp).suffix.lower() in CODE_EXT and norm(fp).startswith(project):
                    edited.append(fp)
            elif block.get("name") in {"Bash", "PowerShell"} and CHECK_CMD.search(inp.get("command") or ""):
                edited.clear()  # a check ran after these edits
    return list(dict.fromkeys(edited))


def main() -> None:
    if os.environ.get("CLAUDE_STOP_CHECK") == "0":
        return
    data = json.loads(sys.stdin.buffer.read().decode("utf-8"))  # Claude Code sends UTF-8; Windows Python would assume cp1252
    if data.get("stop_hook_active"):
        return  # already reminded once this stop; never trap the agent
    cwd = Path(data.get("cwd") or os.getcwd())
    project = norm(str(cwd))
    transcript = Path(data.get("transcript_path") or "")
    sections = []
    reply_en, notes_en = language_problems(data, transcript)
    if reply_en:
        sections.append("Your reply to Nelson is mostly English. Rewrite it in Traditional Chinese, written register "
                        "(書面語), keeping technical terms, identifiers, paths, code and numbers as they are.")
    if notes_en:
        sections.append("Your progress notes in this turn were mostly English; Nelson reads them too. Write them in "
                        "Traditional Chinese from now on (no need to repeat them).")
    if project in {norm(str(Path.home())), "", "/"}:
        if sections:
            print(json.dumps({"decision": "block", "reason": "stop_check hook:\n\n" + sections[0]}))
        return
    procs = leftover_processes(project)
    if procs:
        sections.append("Processes still running from this project (stop them unless Nelson asked to keep them; "
                        "if kept, say so and how to stop them):\n" + "\n".join(f"- {p}" for p in procs[:MAX_ITEMS]))
    if transcript.is_file():
        start = session_start(transcript)
        if status_not_updated(cwd, start):
            sections.append("This session made commits but STATUS.md was not updated. Rewrite it (where we are, next "
                            "three steps, open questions) and commit, or say why the status did not change.")
        docs = unindexed_docs(cwd, start)
        if docs:
            sections.append("New documents not in the AGENTS.md must-read index (add a line saying when to read each, "
                            "or delete the document if nobody needs it):\n" + "\n".join(f"- {d}" for d in docs[:MAX_ITEMS]))
        big = oversize_docs(cwd, start)
        if big:
            sections.append("Living documents over their size cap (cut what is done, stale or stated elsewhere, never an "
                            "item that is open, unbuilt or waiting for Nelson; settle "
                            "DECISIONS \"Current\" into tests, code comments or SPEC; move reports to "
                            "docs/frozen-records-do-not-edit/; never squeeze lines; see project-method "
                            "references/documents.md \"Consolidation\"):\n" + "\n".join(f"- {b}" for b in big))
        why = rationale_not_updated(cwd, turn_start(transcript))
        if why:
            sections.append(why)
        files = new_untracked(cwd, start)
        if files:
            sections.append("New untracked files since this session started (commit them if they belong to the work, "
                            "delete them if they are scratch; if another session made them, leave them and say so):\n" + "\n".join(f"- {f}" for f in files[:MAX_ITEMS]))
        edits = untested_edits(transcript, project)
        if edits:
            sections.append("Code edited in this turn with no test, lint or type-check run afterwards (run the related "
                            "checks, or say in your reply why none are needed):\n"
                            + "\n".join(f"- {e}" for e in edits[:MAX_ITEMS]))
    if sections:
        reason = "stop_check hook, before you finish:\n\n" + "\n\n".join(sections) + (
            "\n\nDeal with these or state plainly in your reply why not. This reminder fires once per stop.")
        print(json.dumps({"decision": "block", "reason": reason}))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
