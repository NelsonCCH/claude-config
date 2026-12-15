"""SessionStart hook: inject the project's STATUS.md so every session, and every session after a compaction, starts
knowing where the project stands (project-method skill; Anthropic's long-running-agent guidance: a progress file read
first). Silent when the repo has no STATUS.md. Off switch: env CLAUDE_SESSION_STATUS=0.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

MAX_CHARS = 12000  # STATUS.md is meant to be one page; never flood the context if it has grown


def main() -> None:
    if os.environ.get("CLAUDE_SESSION_STATUS") == "0":
        return
    data = json.loads(sys.stdin.buffer.read().decode("utf-8"))  # Claude Code sends UTF-8; Windows Python would assume cp1252
    cwd = Path(data.get("cwd") or os.getcwd())
    r = subprocess.run(["git", "-C", str(cwd), "rev-parse", "--show-toplevel"], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=15)
    root = Path(r.stdout.strip()) if r.returncode == 0 and r.stdout.strip() else cwd
    status = root / "STATUS.md"
    if not status.is_file():
        return
    text = status.read_text(encoding="utf-8", errors="replace")
    note = ""
    if len(text) > MAX_CHARS:
        text = text[:MAX_CHARS]
        note = "\n[STATUS.md is longer than one page and was cut here; shorten it: rewrite, do not append.]"
    context = (f"Project status ({status}), injected by the session_status hook ({data.get('source', '')}). "
               f"Read the documents the must-read index in AGENTS.md lists for your task.\n\n{text}{note}")
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": context}}))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
