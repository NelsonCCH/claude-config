"""PreToolUse hook (Bash, PowerShell): refuse shell heredocs / here-strings that carry code.

Why: a script body inside `python - <<'PY' ... PY` (or a heredoc written into a .py/.gd/.html file) gets mangled by
the shell layer on this machine: `\\n`, `\\u00b7`, backslash line continuations and quotes change before the
interpreter sees them, so search strings silently stop matching or broken code ships. It cost real time repeatedly
(Nelson's global CLAUDE.md: "Never build a patch script inside a shell heredoc"), and agents kept doing it anyway,
so this hook enforces it for every session and subagent.

Allowed: heredocs for plain text that is not code (git commit messages, appending prose to a .md file).
Blocked: a heredoc / here-string fed to an interpreter, or redirected into a code/data file.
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
    if bad:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": REASON,
        }}))


if __name__ == "__main__":
    main()
