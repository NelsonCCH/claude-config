"""PreToolUse hook (Bash, PowerShell): refuse shell heredocs / here-strings that carry code, and a Python without any.

Why: a script body inside `python - <<'PY' ... PY` (or a heredoc written into a .py/.gd/.html file) gets mangled by
the shell layer on this machine: `\\n`, `\\u00b7`, backslash line continuations and quotes change before the
interpreter sees them, so search strings silently stop matching or broken code ships. It cost real time repeatedly
(Nelson's global CLAUDE.md: "Never build a patch script inside a shell heredoc"), and agents kept doing it anyway,
so this hook enforces it for every session and subagent.

Allowed: heredocs for plain text that is not code (git commit messages, appending prose to a .md file).
Blocked: a heredoc / here-string fed to an interpreter, or redirected into a code/data file.
Also blocked: a Python that is given no program (`python -`, `python - < /dev/null`, bare `python`). Agents slipped this
no-op between other commands some 40 times on 2026-12-22 to 24; Python 3.14 then spins for ever, the command is moved to the
background, and the Windows kernel loses about 4 GB an hour that only a restart gives back.
"""
import json
import re
import sys

INTERP = r"(?:python[0-9.]*|py|pythonw|node|deno|bun|perl|ruby|php|godot\w*|blender)(?:\.exe)?"
CODE_EXT = r"(?:py|gd|gdshader|tscn|tres|js|mjs|cjs|ts|tsx|jsx|html?|css|json|jsonl|ps1|psm1|sh|bash|bat|cmd|cs|c|cc|cpp|h|hpp|rs|go|java|kt|lua|toml|ya?ml|ini|cfg|xml|svg|sql)"

BASH_HEREDOC = re.compile(r"<<-?\s*(['\"]?)([A-Za-z_][A-Za-z0-9_]*)\1")
PS_HERESTRING = re.compile(r"@(['\"])\r?\n.*?\r?\n\1@(?P<after>[^\r\n]*)", re.S)

REASON = (
    "Blocked by ~/.claude/hooks/no_heredoc_scripts.py: do not put code in a shell heredoc / here-string. "
    "The shell mangles backslashes, \\n, \\u escapes and quotes before the interpreter sees them, so patches "
    "silently fail to match or ship broken code (this has cost real time on this machine, repeatedly). "
    "Instead: use the Edit tool for changes to existing files, or the Write tool to create the script/file "
    "(put throwaway scripts in your scratchpad directory), then run it with a plain command such as "
    "`python path/to/script.py`. Plain-text heredocs (git commit messages, prose appended to .md) are still fine."
)

EMPTY_REASON = (
    "Blocked by ~/.claude/hooks/no_heredoc_scripts.py: this command starts a Python with no program (`python -` or bare "
    "`python`, with nothing piped in). It does nothing useful, and Python 3.14 then spins for ever and fills the "
    "memory of Nelson's PC until it has to be restarted (2026-12-24). Leave that part out; to run code, write a script "
    "file and run it, or use `python -c`."
)
PYTHON_WORD = re.compile(r"(?:[^=]*[/\\])?(?:python[0-9.]*|py)(?:\.exe)?$|\$\{?(?:PY|PYTHON)\}?$", re.I)
WORD = re.compile(r"""(?:"[^"]*"|'[^']*'|[^\s"'])+""")
BEFORE = re.compile(r"(?:\w+=.*|&|\(|then|do|else|time|nohup|exec|nice|timeout|uv|run|-n|--?[a-z][\w-]*|\d+[smh]?)$", re.S)
NO_PROGRAM = re.compile(r"-[bBdEiIOPqsSuv]*$|-3[\d.]*$|\d?>.*$|&$|<$|<?/dev/null$|\$null$|\)$")


def empty_python(cmd: str) -> bool:
    """Is there a command in the line that is a Python and nothing more: no script, no -c or -m, nothing piped in?"""
    cmd = re.sub(r'"[^"\n]*\n[^"]*"|' + r"'[^'\n]*\n[^']*'", '"text"', cmd)  # a program or message over several lines
    for command in re.split(r"&&|\|\||;|\n|(?<![>&])&(?![>&\d])", cmd):
        first = command.split("|")[0]  # the later parts of a pipe get their program from it
        words = WORD.findall(first)
        while words and BEFORE.match(words[0]):
            words.pop(0)
        words = [word.strip("\"'") for word in words]
        if words and "<<" not in first and "=$(" not in first and PYTHON_WORD.match(words[0]) and all(NO_PROGRAM.match(w) for w in words[1:]):
            return True
    return False


def bash_violation(cmd: str) -> bool:
    for m in BASH_HEREDOC.finditer(cmd):
        line_start = cmd.rfind("\n", 0, m.start()) + 1
        head = cmd[line_start:m.start()]
        # Only the current pipeline segment matters (`git commit -m "$(cat <<'EOF'` stays allowed).
        segment = re.split(r"&&|\|\||;|\$\(", head)[-1]
        if re.search(r"(?:^|[\s|/\\])" + INTERP + r"(?:\s|$)", segment):
            return True
        line_end = cmd.find("\n", m.end())
        rest_of_line = cmd[m.end(): len(cmd) if line_end < 0 else line_end]
        target = head + " " + rest_of_line
        if re.search(r">{1,2}\s*['\"]?[^\s'\"|;&]+\." + CODE_EXT + r"['\"]?(?:\s|$)", target, re.I):
            return True
        if re.search(r"\btee\b[^|;&]*\." + CODE_EXT + r"\b", target, re.I):
            return True
        # Heredoc piped onward into an interpreter: `cat <<'X' | python -`
        if re.search(r"\|\s*" + INTERP + r"(?:\s|$)", rest_of_line):
            return True
    return False


def ps_violation(cmd: str) -> bool:
    for m in PS_HERESTRING.finditer(cmd):
        after = m.group("after")
        if re.search(r"\|\s*(?:&\s*)?['\"]?[^|]*?" + INTERP + r"['\"]?(?:\s|$)", after):
            return True
        if re.search(r"\|\s*(?:Set-Content|Add-Content|Out-File)\b[^|]*\." + CODE_EXT + r"\b", after, re.I):
            return True
    # `$code = @'...'@; ... python -c $code` or `$code | python -`
    if PS_HERESTRING.search(cmd) and re.search(r"\$\w+\s*\|\s*" + INTERP + r"\b|" + INTERP + r"\s+-c\s+\$\w+", cmd):
        return True
    return False


def main() -> None:
    try:
        data = json.loads(sys.stdin.buffer.read().decode("utf-8"))  # Claude Code sends UTF-8; Windows Python would assume cp1252
    except Exception:
        return
    tool = data.get("tool_name", "")
    cmd = (data.get("tool_input") or {}).get("command") or ""
    if not cmd:
        return
    bad = bash_violation(cmd) if tool == "Bash" else ps_violation(cmd) if tool == "PowerShell" else False
    empty = not bad and tool in ("Bash", "PowerShell") and empty_python(cmd)
    if bad or empty:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": EMPTY_REASON if empty else REASON,
        }}))


if __name__ == "__main__":
    main()
