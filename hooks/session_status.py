"""SessionStart hook: inject the project's STATUS.md so every session, and every session after a compaction, starts
knowing where the project stands (project-method skill; Anthropic's long-running-agent guidance: a progress file read
first). Also points to the design-rationale document when there is one (after a compaction, with a reminder to save
unrecorded reasoning), or notes at startup that a project with STATUS.md lacks one. Silent when the repo has neither.
Off switch: env CLAUDE_SESSION_STATUS=0.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

MAX_CHARS = 12000  # STATUS.md is meant to be one page; never flood the context if it has grown
# design-rationale skill (Nelson, 2026-12-16): point to the document, never inject it (it is long and read by section).
RATIONALE_DOC = "docs/design-philosophy-and-rationale.md"


def main() -> None:
    if os.environ.get("CLAUDE_SESSION_STATUS") == "0":
        return
    data = json.loads(sys.stdin.buffer.read().decode("utf-8"))  # Claude Code sends UTF-8; Windows Python would assume cp1252
    cwd = Path(data.get("cwd") or os.getcwd())
    r = subprocess.run(["git", "-C", str(cwd), "rev-parse", "--show-toplevel"], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=15)
    root = Path(r.stdout.strip()) if r.returncode == 0 and r.stdout.strip() else cwd
    status = root / "STATUS.md"
    rationale = root / RATIONALE_DOC
    source = data.get("source", "")
    parts: list[str] = []
    if status.is_file():
        text = status.read_text(encoding="utf-8", errors="replace")
        note = ""
        if len(text) > MAX_CHARS:
            text = text[:MAX_CHARS]
            note = "\n[STATUS.md is longer than one page and was cut here; shorten it: rewrite, do not append.]"
        parts.append(f"Project status ({status}), injected by the session_status hook ({source}). "
                     f"Read the documents the must-read index in AGENTS.md lists for your task.\n\n{text}{note}")
    if rationale.is_file():
        line = (f"Design rationale: {RATIONALE_DOC} (why the product is built this way). Do not read it whole: list its "
                "headings and read the matching sections before proposing a design change, re-proposing a rejected "
                "option, removing a constraint, or changing prompts, thresholds or evaluation criteria. Update it in "
                "the turn a design discussion, decision or experiment settles (design-rationale skill).")
        if source == "compact":
            line += (" Context was just compacted: if the summary holds design reasoning, Nelson's questions, examples "
                     "or pushback that the document does not yet have, add them now, before they are lost.")
        parts.append(line)
    elif status.is_file() and source == "startup":
        parts.append(f"This project has no {RATIONALE_DOC}. When design reasoning worth keeping comes up, propose "
                     "starting or reconstructing it (design-rationale skill).")
    if parts:
        context = "\n\n".join(parts)
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": context}}))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
