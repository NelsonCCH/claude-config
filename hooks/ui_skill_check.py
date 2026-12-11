"""PostToolUse hook: the first time a session edits a UI file without the app-ux skill loaded, remind once.

Why (Nelson, 2026-12-11): a skill he has to name is a skill that does not exist; screens built without the app-ux
loop (user jobs, baseline actions, component kit, persona walk) cost him days of playtesting in a past project.
The skill's description and the global CLAUDE.md line usually trigger it; this catches the session that starts
straight in the code.

- Fires after Edit/Write/MultiEdit on a UI file (.tsx, .jsx, .vue, .svelte, .html, .css, .scss).
- Silent when the transcript shows the app-ux skill already loaded, or this reminder already given.
- Silent inside the claude-config repo itself.
- Never blocks; always exits 0. Off switch: env CLAUDE_UI_SKILL_CHECK=0.
"""
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, cast

UI_EXT = {".tsx", ".jsx", ".vue", ".svelte", ".html", ".css", ".scss"}
# Built by concatenation so this source file, when written in a session, does not count as the reminder itself.
MARKER = "app-ux-" + "reminder-given"
LOADED = re.compile(r'"skill"\s*:\s*"app-ux"')


def main() -> None:
    if os.environ.get("CLAUDE_UI_SKILL_CHECK") == "0":
        return
    data = cast(dict[str, Any], json.loads(sys.stdin.buffer.read().decode("utf-8")))  # Claude Code sends UTF-8
    tool_input = cast(dict[str, str], data.get("tool_input") or {})
    fp = tool_input.get("file_path", "")
    transcript_path = str(data.get("transcript_path") or "")
    if Path(fp).suffix.lower() not in UI_EXT:
        return
    if "claude-config" in fp.replace("\\", "/"):
        return
    transcript = Path(transcript_path)
    if transcript.is_file():
        text = transcript.read_text(encoding="utf-8", errors="replace")
        if LOADED.search(text) or MARKER in text:
            return
    print(json.dumps({
        "hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": (
            f"[{MARKER}] You are editing a UI file and the app-ux skill is not loaded in this session. If this file "
            "is part of a screen, form, list or flow a person operates, load app-ux now and apply it to this work "
            "(user jobs, baseline actions, component kit, persona walk and layout checks before Nelson sees it). "
            "If it is a document or report page, ignore this.")},
    }))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
