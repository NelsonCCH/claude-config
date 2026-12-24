"""PreToolUse hook (Bash, PowerShell), PostToolUse hook (Edit, Write): no automated Chrome or Edge that can lock Nelson
out of Windows.

Why: an installed Chrome or Edge started with a fresh profile asks Windows, some 40 seconds later, whether the account
has a blank password, by logging on with an empty one. Windows counts a failed logon each time; ten within ten minutes
lock his account for ten. It happened on 2026-11-01/02 (headless Edge) and 2026-12-24 (Playwright with
`channel: "chrome"`, some 15 browsers in 8 minutes).

Three nets:
0. Code that would open such a browser is sent back when an agent writes it, whatever file it is in. This is the one
   place every launcher passes: net 1 cannot see one that is imported or started from another file.
1. A command that would open such a browser is refused: named in the command itself, in a script it runs, in the npm
   script behind it, or in the Playwright config of its folder. Files it only reads, moves or checks do not count
   (loosened with Nelson's word on 2026-12-24, after net 0 was added).
2. Whatever slipped through is seen by its harm: when Windows has counted several failed logons in the last ten
   minutes, every command that may open a browser is refused until they have run out.
Playwright's own headless shell holds no such code (no LogonUser in the file), so it needs no protection.
"""

import ctypes
import json
import re
import sys
import tempfile
import time
from pathlib import Path

ENOUGH = 4  # failed logons; Windows locks at 10, and browsers already running may still add theirs
WINDOW = 600  # seconds in which Windows adds them up
STATE = Path(tempfile.gettempdir()) / "claude-failed-logons.json"

INSTALLED = r"(?:chrome|msedge)\.exe"
DRIVEN = r"--headless|--remote-debugging|--screenshot|--print-to-pdf|--dump-dom|--user-data-dir"
CHANNEL = re.compile(r"""channel["']?\s*[:=]\s*["'](?:chrome|msedge)[\w-]*["']|--channel[= ](?:chrome|msedge)""")
WINDOWED = re.compile(r"headless[\"']?\s*[:=]\s*(?:false|False)\b|playwright[^|;&\n]*\s--headed\b")
SAFE = "os_password_blank"
MAY_OPEN = re.compile(r"playwright|chrom(?:e|ium)|msedge|puppeteer|selenium|--headless", re.I)
SCRIPT = re.compile(r"""[^\s"'=;&|()]+\.(?:ts|tsx|mts|mjs|cjs|js|py|ps1|sh|cmd|bat)\b""")
QUOTED = re.compile(r"""["']([^"'\n]+\.(?:ts|tsx|mts|mjs|cjs|js|py|ps1|sh|cmd|bat))["']""")
BEFORE = r"^\s*(?:(?:do|then|else|if|while|until|!|time|\(|\{|timeout\s+\S+|\w+=[^\s\"'$`]*)\s+)*"
PROGRAM = r"""(?:"[^"]*"|'[^']*'|[^\s"']+)"""
READS = re.compile(  # these name, read, move or check a file, and never start it
    BEFORE + r"(?:(?:grep|egrep|rg|cat|sed|head|tail|ls|git|wc|awk|echo|printf|find|diff|cmp|sort|uniq|cut|tr|tee|stat|file|du"
    r"|test|\[|\[\[|cp|mv|rm|mkdir|touch|ruff|pyright|mypy|eslint|tsc|prettier"
    r"|Get-Content|Select-String|Get-ChildItem|Get-Item|Test-Path|Copy-Item|Move-Item|Remove-Item|Write-Output|Write-Host)"
    r"(?=\s|$)|npx\s+(?:tsc|eslint|prettier|pyright)\b"
    r"|" + PROGRAM + r"(?:\s+-(?!m\b|c\b)\w+(?:\s+utf8)?)*\s+-m\s+(?:py_compile|compileall|json\.tool|ruff|pyright|mypy)\b)"
)
STARTS_INSIDE = re.compile(  # a reader that starts something after all, or writes a script
    r"\$\(|`|[<>]\(|\s-(?:exec|execdir|ok)\b|^\s*(?:echo|printf)\b.*>\s*\S+\.(?:ts|mjs|cjs|js|py|ps1|sh|cmd|bat)\b", re.S
)
INNER = re.compile(r"""\$\(((?:[^()'"]|'[^']*'|"[^"]*")*)\)""")  # $(...) with no other bracket in it
INERT = re.compile(r"^\s*(?:(?:for|done|fi|cd|export|Set-Location)\b.*|[({})]|\$?\w+\s*=\s*(?:\"[^\"]*\"|'[^']*'|[^\s\"']*))\s*$", re.S)
SHELL = re.compile(  # it runs what the pipe feeds it
    r"^\s*(?:(?:bash|sh|zsh|pwsh|powershell|cmd|iex|Invoke-Expression)\b|(?:\S*python\S*|py|node|tsx)(?:\s+-)?\s*$)"
)

HOW = (
    "How to do it instead: (a) Playwright: leave out `channel` and stay headless, then it uses its own "
    "chromium-headless-shell, which cannot do this; if its exact revision is not on the disk, pass as `executablePath` "
    "the newest %LOCALAPPDATA%/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-win64/"
    "chrome-headless-shell.exe. (b) A direct `--headless` call (screenshot, PDF): call that same file instead of "
    "chrome.exe or msedge.exe. (c) Only if the installed Chrome or Edge itself is needed: a `--user-data-dir` of its "
    "own whose file `Local State` was first written as {\"password_manager\": {\"os_password_blank\": false, "
    "\"os_password_last_changed\": \"9223372036854775807\"}}. Do not work around this check."
)


class UserInfo3(ctypes.Structure):
    _text, _number = ctypes.c_wchar_p, ctypes.c_ulong
    _fields_ = [
        *((name, ctypes.c_wchar_p) for name in ("name", "password")),
        *((name, ctypes.c_ulong) for name in ("password_age", "priv")),
        *((name, ctypes.c_wchar_p) for name in ("home_dir", "comment")),
        ("flags", ctypes.c_ulong),
        ("script_path", ctypes.c_wchar_p),
        ("auth_flags", ctypes.c_ulong),
        *((name, ctypes.c_wchar_p) for name in ("full_name", "usr_comment", "parms", "workstations")),
        *((name, ctypes.c_ulong) for name in ("last_logon", "last_logoff", "acct_expires", "max_storage", "units")),
        ("logon_hours", ctypes.c_void_p),
        ("bad_pw_count", ctypes.c_ulong),
    ]


def failed_logons() -> int:
    """As Windows has them for this account. Reading it changes nothing and needs no rights."""
    import getpass

    net, found = ctypes.WinDLL("netapi32"), ctypes.POINTER(UserInfo3)()
    if net.NetUserGetInfo(None, getpass.getuser(), 3, ctypes.byref(found)):
        return 0
    count = int(found.contents.bad_pw_count)
    net.NetApiBufferFree(found)
    return count


def recent(count: int, now: float) -> int:
    """The count, or 0 if it has stood unchanged for longer than the window: Windows leaves an old count standing."""
    try:
        known = json.loads(STATE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        known = {}
    if known.get("count") != count:
        known = {"count": count, "since": now}
        STATE.write_text(json.dumps(known), encoding="utf-8")
    return count if now - known["since"] < WINDOW else 0


def unprotected(text: str) -> str | None:
    if SAFE in text:
        return None
    if found := CHANNEL.search(text) or WINDOWED.search(text):
        return found.group(0)
    if (found := re.search(INSTALLED, text)) and re.search(DRIVEN, text):
        return found.group(0) + " driven by a program"
    return None


def folders(command: str, start: Path) -> list[Path]:
    """Where the command may be running: the session's folder and every folder it changes to."""
    at = [start]
    for target in re.findall(r"""(?:\bcd|Set-Location|--prefix|-C)\s+["']?([^"';&|\n]+?)["']?\s*(?:&&|;|\||\n|$|\s-)""", command):
        place = Path(re.sub(r"^/([a-zA-Z])/", r"\1:/", target.strip()))
        at.append(place if place.is_absolute() else at[-1] / place)
    return [folder for folder in at if folder.is_dir()]


def behind(command: str, start: Path) -> dict[str, str]:
    """What the command runs: itself, npm scripts by name, script files, the Playwright configs and pytest's conftests."""
    texts, places = {"the command": command}, folders(command, start)
    wanted = command
    for name in re.findall(r"\b(?:npm|pnpm|yarn)\s+(?:--prefix\s+\S+\s+)?(?:run\s+)?([\w:-]+)", command):
        for place in places:
            try:
                script = json.loads((place / "package.json").read_text(encoding="utf-8"))["scripts"][name]
            except (OSError, ValueError, KeyError):
                continue
            texts[f"npm script {name}"] = str(script)
            wanted += "\n" + str(script)
    files = {*SCRIPT.findall(wanted), *QUOTED.findall(wanted)}
    for place in places:
        found = [place / re.sub(r"^/([a-zA-Z])/", r"\1:/", name) for name in files]
        if re.search(r"playwright\s+test", wanted):
            found += place.glob("playwright*.config.*")
        if re.search(r"\bpytest\b", wanted):  # a browser for all tests is opened there, once in every worker
            found += [place / "conftest.py", *place.glob("test*/conftest.py"), *place.glob("test*/*/conftest.py")]
        for file in found:
            if file.is_file() and file.stat().st_size < 400_000:
                texts[file.as_posix()] = file.read_text(encoding="utf-8", errors="replace")
    return texts


def split(command: str) -> list[list[str]]:
    """Its statements, each as the parts of its pipe. What stands in quotes or in a comment separates nothing."""
    statements, quote, at = [[""]], "", 0
    while at < len(command):
        char, two = command[at], command[at : at + 2]
        if not quote and char == "#" and (at == 0 or command[at - 1].isspace()):
            at = end if (end := command.find("\n", at)) >= 0 else len(command)
            continue
        if quote != "'" and two in ('\\"', "\\'"):
            statements[-1][-1] += two
            at += 2
            continue
        if quote or char in "\"'":
            quote = "" if char == quote else quote or char
        elif two in ("&&", "||") or char in ";\n" or (char == "&" and command[at - 1 : at] != ">" and two != "&>"):
            statements.append([""])
            at += 2 if two in ("&&", "||") else 1
            continue
        elif char == "|":
            statements[-1].append("")
            at += 1
            continue
        statements[-1][-1] += char
        at += 1
    if quote:  # misread quotes: judge every piece by itself
        return [[part] for part in re.split(r"&&|\|\||;|\n", command)]
    return statements


def started(command: str) -> str:
    """The parts of a command that start something; empty when it only reads, moves or checks files."""
    inside: list[str] = []

    def lift(found: re.Match[str]) -> str:
        inside.append(found.group(1))
        return f"__inner{len(inside) - 1}__"

    command = re.sub(r"\$\(\([^()]*\)\)", "0", command)
    while INNER.search(command):
        command = INNER.sub(lift, command)
    kept = []
    for pipe in split(command):
        fed = any(SHELL.match(part) for part in pipe[1:])  # text piped into a shell is run
        for part in pipe:
            bare = re.sub(r"'[^']*'", "''", part)
            if part.strip() and (fed or not READS.match(part) or STARTS_INSIDE.search(bare)):
                kept.append(part)
    if all(INERT.match(part) and "$(" not in part and "`" not in part for part in kept):
        kept = []
    running = "\n".join(kept + [text for inner in inside if (text := started(inner))])
    for number in range(len(inside) - 1, -1, -1):
        running = running.replace(f"__inner{number}__", f" {inside[number]} ")
    return running


def refusal(command: str, start: Path, count: int) -> str | None:
    running = started(command)
    if not running:
        return None
    texts = behind(running, start)
    for name, text in texts.items():
        if found := unprotected(text):
            return (
                f"Blocked by ~/.claude/hooks/browser_guard.py: {name} opens an installed Chrome or Edge with a fresh "
                f"profile (`{found}`). Each one makes Windows count a failed logon, and ten in ten minutes lock "
                f"Nelson's account (it happened on 2026-11-01, 11-02 and 12-24). {HOW}"
            )
    if count >= ENOUGH and any(MAY_OPEN.search(text) for text in texts.values()):
        return (
            f"Blocked by ~/.claude/hooks/browser_guard.py: Windows has counted {count} failed logons for Nelson's "
            f"account within ten minutes and locks it at 10. A browser opened by a program is the usual cause. Open "
            f"none until they have run out (ten minutes without a new one), find the launcher that does it, and mend "
            f"it. {HOW}"
        )
    return None


def written(tool_input: dict[str, object]) -> str | None:
    """What to tell the agent about the code it has just written, if that opens such a browser."""
    path = str(tool_input.get("file_path") or "")
    if not SCRIPT.search("x " + Path(path).name.replace(" ", "_")):
        return None
    edits = tool_input.get("edits")
    parts = [tool_input, *(edits if isinstance(edits, list) else [])]
    text = "\n".join(str(part.get(key) or "") for part in parts if isinstance(part, dict) for key in ("content", "new_string"))
    if not (found := unprotected(text)):
        return None
    return (
        f"~/.claude/hooks/browser_guard.py: the code just written to {path} may open an installed Chrome or Edge with a "
        f"fresh profile (`{found}`). Each one makes Windows count a failed logon, and ten in ten minutes lock Nelson's "
        f"account. Mend it now, before anything runs it. {HOW} If this is no launcher, or a fallback that comes after "
        "the headless shell, say so in one line and go on."
    )


def main() -> None:
    if sys.platform != "win32":
        return
    try:
        data = json.loads(sys.stdin.buffer.read().decode("utf-8"))
        if data.get("hook_event_name") == "PostToolUse":
            if why := written(data.get("tool_input") or {}):
                print(json.dumps({"decision": "block", "reason": why}))
            return
        command = str((data.get("tool_input") or {}).get("command") or "")
        why = refusal(command, Path(data.get("cwd") or "."), recent(failed_logons(), time.time()))
    except (OSError, ValueError, AttributeError):
        return
    if why:
        print(
            json.dumps(
                {
                    "hookSpecificOutput": {
                        "hookEventName": "PreToolUse",
                        "permissionDecision": "deny",
                        "permissionDecisionReason": why,
                    }
                }
            )
        )


if __name__ == "__main__":
    main()
