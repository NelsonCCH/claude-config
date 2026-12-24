"""Merge this repo's shared hooks (hooks.json) and environment variables (ENV) into ~/.claude/settings.json.

Usage: python install_hooks.py <python-command>     e.g. `python` on Nelson's PC, `python3` in cloud sessions.

Entries whose command runs a script from ~/.claude/hooks/ are managed by this repo: they are all removed and replaced
by hooks.json. Any other hook entry (for example the PC-only vault snapshot on SessionEnd) and every other setting are
kept. Run it again after changing hooks.json; changes to the hook scripts themselves need no re-run.
On Windows, Python finds home through USERPROFILE, not HOME: a test with a fake HOME writes the real settings.
"""
import json
import sys
from pathlib import Path

MANAGED = ".claude/hooks/"
# Python 3.13+ started with no program and input from /dev/null spins for ever in its new prompt, and on Windows the
# kernel then keeps about 4 GB an hour that only a restart frees (2026-12-24). The old prompt ends at once.
ENV = {"PYTHON_BASIC_REPL": "1"}


def main() -> None:
    python_cmd = sys.argv[1] if len(sys.argv) > 1 else "python"
    shared = json.loads((Path(__file__).parent / "hooks.json").read_text(encoding="utf-8"))
    settings_path = Path.home() / ".claude" / "settings.json"
    settings = json.loads(settings_path.read_text(encoding="utf-8")) if settings_path.is_file() else {}
    hooks: dict[str, list[dict]] = settings.get("hooks") or {}
    for event in list(hooks):
        kept = [g for g in hooks[event] if not any(MANAGED in h.get("command", "") for h in g.get("hooks", []))]
        if kept:
            hooks[event] = kept
        else:
            del hooks[event]
    for event, groups in shared.items():
        for g in groups:
            for h in g["hooks"]:
                h["command"] = h["command"].replace("PYTHON", python_cmd, 1)
        hooks[event] = hooks.get(event, []) + groups
    settings["hooks"] = hooks
    settings["env"] = (settings.get("env") or {}) | ENV
    settings_path.parent.mkdir(parents=True, exist_ok=True)
    settings_path.write_text(json.dumps(settings, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    count = sum(len(g["hooks"]) for groups in shared.values() for g in groups)
    print(f"claude-config: installed {count} hooks and {len(ENV)} environment variable into {settings_path}")


if __name__ == "__main__":
    main()
