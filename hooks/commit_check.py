"""PostToolUse hook (Bash, PowerShell): after a `git commit`, send it back if it weakens checks without saying why.

Why (Nelson, 2026-12-02): agents under pressure make a failing check pass by deleting or loosening a test, adding an
error-silencing comment or relaxing a lint/type setting. Tests do go out of date, so this is allowed, but never
silently: such a commit needs a `Test-change:` line in its message saying what the check guaranteed and why that is no
longer right. A prose rule alone was ignored; this makes it mechanical.

Flags, in the commit just made:
- a test file deleted, or lines removed from an existing test file, or skip/xfail/only markers added to one;
- error-silencing added anywhere (`# type: ignore`, `@ts-ignore`, `eslint-disable`, `as any`, ...);
- a lint, type-check, formatter or test-runner settings file changed.
If any are found and the message has no `Test-change:` line, Claude is told to amend the message and report it.

Second check (Nelson, 2026-12-07): a commit that adds a dated entry to a project's `DECISIONS.md` must also change that
project's `STATUS.md`, so an agreed point reaches the work list the next agent reads (project-method). Twice in one
session decisions were landed in DECISIONS.md only, although CLAUDE.md asks for STATUS too. A decision that makes no
work says so with a `Status-change: none, <why>` line.
Off switch: env CLAUDE_COMMIT_CHECK=0.
"""
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

TEST_DIR = re.compile(r"(^|/)(tests?|__tests__|specs?|probes?)/", re.I)
TEST_NAME = re.compile(r"(^test_.*|.*_test\.\w+$|.*\.(test|spec)\.\w+$)", re.I)
SKIP_MARK = re.compile(r"(@pytest\.mark\.(skip|xfail)|@unittest\.skip|\b(it|test|describe)\.(skip|only|todo)\(|\bx(it|describe|test)\(|pytest\.skip\()")
ASSERTISH = re.compile(r"\b(assert\w*|expect|should|check)\b")
SILENCE = re.compile(r"(#\s*type:\s*ignore|#\s*pyright:\s*ignore|#\s*noqa|@ts-ignore|@ts-nocheck|@ts-expect-error|eslint-disable|\bas any\b|:\s*any\b|<any>|#\s*pragma:\s*no cover)")
CONFIG_NAME = re.compile(
    r"^(tsconfig.*\.json|jsconfig\.json|pyrightconfig\.json|mypy\.ini|\.?ruff\.toml|\.eslintrc.*|eslint\.config\.\w+|"
    r"biome\.jsonc?|\.prettierrc.*|prettier\.config\.\w+|jest\.config\.\w+|vitest\.config\.\w+|pytest\.ini|tox\.ini|"
    r"\.flake8|setup\.cfg|\.pre-commit-config\.yaml)$",
    re.I,
)
CODE_EXT = {".py", ".pyi", ".ts", ".tsx", ".mts", ".cts", ".js", ".jsx", ".mjs", ".cjs", ".gd", ".cs", ".go", ".rs", ".html", ".vue", ".svelte"}
SHARED_CONFIG = {"pyproject.toml", "package.json"}
SHARED_KEYS = re.compile(r"(ruff|mypy|pyright|strict|ignore|select|exclude|pytest|addopts|typeCheckingMode|lint|eslint|tsc|\"test\")", re.I)


def git(repo: Path, *args: str) -> str:
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30)
    return r.stdout if r.returncode == 0 else ""


def repo_dir(command: str, cwd: str) -> Path:
    m = re.search(r"git\s+-C\s+(\"[^\"]+\"|'[^']+'|\S+)", command)
    if m:
        return Path(m.group(1).strip("\"'"))
    m = re.search(r"\b(?:cd|Set-Location)\s+(\"[^\"]+\"|'[^']+'|\S+)\s*(?:&&|;)", command)
    if m:
        p = Path(m.group(1).strip("\"'"))
        return p if p.is_absolute() else Path(cwd) / p
    return Path(cwd)


def is_test(path: str) -> bool:
    return bool(TEST_DIR.search(path) or TEST_NAME.match(Path(path).name))


def findings(repo: Path) -> list[str]:
    out: list[str] = []
    new_files: set[str] = set()  # a newly added config sets checks up; only changes to existing ones can weaken them
    for line in git(repo, "show", "HEAD", "--format=", "--name-status", "--no-renames").splitlines():
        status, _, path = line.partition("\t")
        if status.startswith("A"):
            new_files.add(path)
        if status.startswith("D") and is_test(path):
            out.append(f"deleted test file {path}")
        name = Path(path).name
        if CONFIG_NAME.match(name) and path not in new_files:
            out.append(f"changed check settings {path}")
    diff = git(repo, "show", "HEAD", "--format=", "--unified=0", "--no-color", "--no-renames")
    current = ""
    removed_assert: dict[str, int] = {}
    added_assert: dict[str, int] = {}
    removed_lines: dict[str, int] = {}
    for line in diff.splitlines():
        if line.startswith("+++ "):
            current = line[6:] if line.startswith("+++ b/") else ""
            continue
        if line.startswith("--- ") or not current:
            continue
        body = line[1:]
        if line.startswith("+"):
            if Path(current).suffix.lower() in CODE_EXT and SILENCE.search(body):
                out.append(f"error-silencing added in {current}: {body.strip()[:100]}")
            if is_test(current):
                if SKIP_MARK.search(body):
                    out.append(f"skip/only marker added in {current}: {body.strip()[:100]}")
                if ASSERTISH.search(body):
                    added_assert[current] = added_assert.get(current, 0) + 1
            if Path(current).name in SHARED_CONFIG and SHARED_KEYS.search(body) and current not in new_files:
                out.append(f"check settings changed in {current}: {body.strip()[:100]}")
        elif line.startswith("-") and body.strip():
            if is_test(current):
                removed_lines[current] = removed_lines.get(current, 0) + 1
                if ASSERTISH.search(body):
                    removed_assert[current] = removed_assert.get(current, 0) + 1
            if Path(current).name in SHARED_CONFIG and SHARED_KEYS.search(body):
                out.append(f"check settings changed in {current}: -{body.strip()[:100]}")
    for path, n in removed_lines.items():
        lost = removed_assert.get(path, 0) - added_assert.get(path, 0)
        note = f", {lost} fewer assertion lines" if lost > 0 else ""
        out.append(f"{n} lines removed or changed in existing test {path}{note}")
    return list(dict.fromkeys(out))


DATED_ENTRY = re.compile(r"^([+-])\s*-\s+(\d{4}-\d{2}-\d{2}[^:]*):")


def decisions_without_status(repo: Path) -> list[str]:
    """Folders whose DECISIONS.md gained a dated entry in HEAD while their STATUS.md did not change. An entry counts as
    new when its date and label ("2026-12-07 L9 (Nelson)") were not on a removed line: rewording an old entry is not new."""
    changed = set(git(repo, "show", "HEAD", "--format=", "--name-only", "--no-renames").splitlines())
    out: list[str] = []
    for path in sorted(p for p in changed if Path(p).name == "DECISIONS.md"):
        diff = git(repo, "show", "HEAD", "--format=", "--unified=0", "--no-color", "--", path)
        added: set[str] = set()
        removed: set[str] = set()
        for line in diff.splitlines():
            m = DATED_ENTRY.match(line)
            if m and not line.startswith(("+++", "---")):
                (added if m.group(1) == "+" else removed).add(m.group(2).strip())
        if not added - removed:
            continue
        status = str(Path(path).with_name("STATUS.md")).replace("\\", "/")
        if status not in changed:
            out.append(f"{path} has a new decision but {status} is not in this commit")
    return out


def main() -> None:
    if os.environ.get("CLAUDE_COMMIT_CHECK") == "0":
        return
    data = json.loads(sys.stdin.buffer.read().decode("utf-8"))  # Claude Code sends UTF-8; Windows Python would assume cp1252
    command = (data.get("tool_input") or {}).get("command") or ""
    if not re.search(r"\bgit\b[^\n|;&]*\bcommit\b", command):
        return
    repo = repo_dir(command, data.get("cwd") or os.getcwd())
    head = git(repo, "log", "-1", "--format=%ct%n%P%n%B")
    if not head:
        return
    stamp, parents, message = head.split("\n", 2)
    if time.time() - int(stamp) > 300 or len(parents.split()) > 1:
        return  # commit did not just happen, or it is a merge
    if not re.search(r"^Status-change:", message, re.M):
        missing = decisions_without_status(repo)
        if missing:
            listing = "\n".join(f"- {m}" for m in missing)
            print(json.dumps({"decision": "block", "reason": (
                "commit_check hook: a new decision was recorded without updating the work list.\n"
                f"{listing}\n"
                "An agreed point lands in DECISIONS.md (why), the document it changes, and STATUS.md (the work item it "
                "adds, settles or removes). Update STATUS.md and amend the commit (`git commit --amend`), or, if the "
                "decision creates or changes no work, add a line `Status-change: none, <why>` to the message.\n"
                f"Repo: {repo}")}))
            return
    if re.search(r"^Test-change:", message, re.M):
        return
    found = findings(repo)
    if not found:
        return
    listing = "\n".join(f"- {f}" for f in found[:15])
    reason = (
        "commit_check hook: this commit weakens or changes tests/checks but its message has no `Test-change:` line.\n"
        f"{listing}\n"
        "Changing a test changes the spec: allowed, never silent. If the change is right, amend the message "
        "(`git commit --amend`) adding one `Test-change:` line per change: what the check guaranteed and why that no "
        "longer holds (requirement changed, or the check was wrong), and list these to Nelson in your report. If you "
        "loosened a check only to make code pass, revert that and fix the code instead. If a finding is a false alarm "
        f"(e.g. an `any` in a comment), add `Test-change: none, false alarm: <why>`.\nRepo: {repo}"
    )
    print(json.dumps({"decision": "block", "reason": reason}))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
