"""PostToolUse hook: after a file edit, run the type checker - but only in projects already set up for strict typing.

Wired in ~/.claude/settings.json (PostToolUse, matcher Edit|Write|MultiEdit). Nelson, 2026-11-09.

- Python file (.py/.pyi): runs when the nearest pyrightconfig.json or pyproject.toml ([tool.pyright]) sets
  typeCheckingMode "strict". Checks the edited file with pyright (project-local .venv first, then PATH).
- TypeScript file (.ts/.tsx/.mts/.cts): runs when the nearest tsconfig.json (following "extends") has
  compilerOptions.strict true. Runs the project's own node_modules/.bin/tsc --noEmit -p <tsconfig>.
- Anything else, a project without strict config, or a missing tool: exits 0 silently.
- Errors are handed back to Claude as additionalContext; the hook never blocks and always exits 0.
- Off switch: env CLAUDE_STRICT_TYPECHECK=0, or remove the hook entry from settings.json.
"""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

PY_EXT = {".py", ".pyi"}
TS_EXT = {".ts", ".tsx", ".mts", ".cts"}
MAX_OUT = 6000


def ancestors(start: Path):
    home = Path.home().resolve()
    for d in [start, *start.parents]:
        yield d
        if (d / ".git").exists() or d == home:
            return


def load_jsonc(p: Path) -> dict:
    text = p.read_text(encoding="utf-8-sig")
    text = re.sub(r'("(?:\\.|[^"\\])*")|/\*.*?\*/|//[^\n]*', lambda m: m.group(1) or "", text, flags=re.S)
    text = re.sub(r",(\s*[}\]])", r"\1", text)
    return json.loads(text)


def pyright_strict(d: Path) -> bool | None:
    """True/False if this directory decides it, None if it has no pyright config."""
    cfg = d / "pyrightconfig.json"
    if cfg.is_file():
        try:
            return load_jsonc(cfg).get("typeCheckingMode") == "strict"
        except Exception:
            return False
    pp = d / "pyproject.toml"
    if pp.is_file():
        try:
            import tomllib
            tool = tomllib.loads(pp.read_text(encoding="utf-8")).get("tool", {})
        except Exception:
            return None
        if "pyright" in tool:
            return tool["pyright"].get("typeCheckingMode") == "strict"
    return None


def ts_strict(cfg: Path, depth: int = 0) -> bool:
    if depth > 5 or not cfg.is_file():
        return False
    try:
        data = load_jsonc(cfg)
    except Exception:
        return False
    strict = (data.get("compilerOptions") or {}).get("strict")
    if strict is not None:
        return bool(strict)
    ext = data.get("extends")
    for e in ext if isinstance(ext, list) else [ext] if ext else []:
        if e.startswith("."):
            p = (cfg.parent / e).resolve()
            if ts_strict(p if p.suffix == ".json" else p.with_suffix(".json"), depth + 1):
                return True
    return False


def run(cmd: list[str], cwd: Path, timeout: int) -> str:
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    except subprocess.TimeoutExpired:
        return ""
    if r.returncode == 0:
        return ""
    return (r.stdout + r.stderr).strip()


def check_python(f: Path) -> tuple[str, str] | None:
    for d in ancestors(f.parent):
        s = pyright_strict(d)
        if s is None:
            continue
        if not s:
            return None
        local = [d / ".venv" / "Scripts" / "pyright.exe", d / ".venv" / "bin" / "pyright"]
        exe = next((str(p) for p in local if p.is_file()), None) or shutil.which("pyright")
        if not exe:
            return None
        out = run([exe, str(f)], d, 60)
        if out and re.search(r"[1-9]\d* errors?", out):
            return "pyright (strict)", out
        return None
    return None


def check_ts(f: Path) -> tuple[str, str] | None:
    for d in ancestors(f.parent):
        cfg = d / "tsconfig.json"
        if not cfg.is_file():
            continue
        if not ts_strict(cfg):
            return None
        bin_dir = d / "node_modules" / ".bin"
        exe = next((str(p) for p in [bin_dir / "tsc.cmd", bin_dir / "tsc"] if p.is_file()), None)
        if not exe:
            return None
        out = run([exe, "--noEmit", "--pretty", "false", "-p", str(cfg)], d, 80)
        return ("tsc --noEmit (strict)", out) if out else None
    return None


def main() -> None:
    if os.environ.get("CLAUDE_STRICT_TYPECHECK") == "0":
        return
    data = json.load(sys.stdin)
    fp = (data.get("tool_input") or {}).get("file_path") or (data.get("tool_response") or {}).get("filePath")
    if not fp:
        return
    f = Path(fp).resolve()
    if not f.is_file():
        return
    res = check_python(f) if f.suffix in PY_EXT else check_ts(f) if f.suffix in TS_EXT else None
    if not res:
        return
    tool, out = res
    if len(out) > MAX_OUT:
        out = out[:MAX_OUT] + "\n... (truncated)"
    print(json.dumps({
        "systemMessage": f"Type errors after editing {f.name} ({tool})",
        "hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": f"{tool} reports errors after this edit:\n{out}"},
    }))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
