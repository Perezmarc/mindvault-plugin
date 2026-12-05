#!/usr/bin/env python3
"""SessionStart hook: sync the vault and tell Claude where the rules are.

Does nothing outside a vault, so the plugin can stay enabled everywhere.
Inside a vault it:
  1. pulls the vault (`git pull --rebase --autostash`), so every session starts current;
  2. checks the installed plugin is not older than the one that last wrote the vault;
  3. adds a short context block: owner, timezone, inbox count, schema path, tools.
Never blocks the session: every failure becomes a line in the context.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

PLUGIN = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PLUGIN / "tools"))
import _plugin  # noqa: E402


def version_tuple(v: str):
    out = []
    for part in str(v).split("."):
        digits = "".join(ch for ch in part if ch.isdigit())
        out.append(int(digits) if digits else 0)
    return tuple(out)


def git(root: Path, *args, timeout=20):
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True,
                          text=True, timeout=timeout)


def pull(root: Path) -> str:
    if not (root / ".git").exists():
        return "not a git repo: changes are local only"
    try:
        if not git(root, "remote").stdout.strip():
            return "no git remote: changes are local only"
        r = git(root, "pull", "--rebase", "--autostash", "--quiet")
    except (OSError, subprocess.TimeoutExpired) as e:
        return f"git pull failed ({e.__class__.__name__}); run `git pull --rebase` before editing"
    if r.returncode != 0:
        msg = (r.stderr or r.stdout).strip().splitlines()
        return "git pull failed: " + (msg[-1] if msg else "unknown error") + \
               ". Fix it before editing; never force-push."
    return "pulled, up to date"


def main() -> int:
    try:
        json.load(sys.stdin)  # hook input; not needed beyond draining stdin
    except ValueError:
        pass
    start = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
    root = _plugin.find_root(start)
    if not _plugin.is_vault(root):
        return 0
    installed = _plugin.plugin_version()
    sync = pull(root)
    cfg = _plugin.load_config(root)
    inbox = len(list((root / "inbox").glob("*.md")))

    framework_copy = (root / ".mindvault" / "framework.txt").exists()
    lines = [
        f"This folder is a mindvault vault (owner: {cfg.get('owner') or 'unknown'}).",
        f"- Plugin folder: {PLUGIN}. Rules: read {PLUGIN / 'reference' / 'schema.md'} "
        "before changing any note (its first section, 'Plugin mode', maps framework paths to the plugin). "
        "Then read VAULT.md.",
        "- Tools: `mindvault <tool> ...` replaces `python3 tools/<tool>.py ...` (lint, build and the mind map tool; "
        "also capture, close, template, status) "
        f"(or `python3 {PLUGIN / 'tools' / 'mindvault.py'} ...` if `mindvault` is not on PATH).",
        f"- Owner's timezone: {cfg.get('timezone', 'UTC')}. Reply in {cfg.get('language', 'the owner’s language')}.",
        f"- Sync: {sync}.",
        f"- Inbox: {inbox} unprocessed dump(s)" + (" — offer to run process-dump." if inbox else "."),
    ]
    if framework_copy:
        lines.append("- This vault also carries its own framework copy (tools/, .claude/skills/). "
                     "Its local skills and the plugin's overlap; suggest the plugin's `init` skill "
                     "to move it onto the plugin, or uninstall the plugin for this vault.")
    used = _plugin.vault_plugin_version(root)
    if used and version_tuple(used) > version_tuple(installed):
        lines.append(f"- Plugin outdated: installed {installed}, but this vault was last "
                     f"written with {used}. Tell the owner to run "
                     "`/plugin marketplace update mindvault` before changing notes.")
    elif version_tuple(installed) > version_tuple(used or "0"):
        lines.append(f"- Plugin {installed} is newer than the vault's record ({used or 'none'}). "
                     "After the next change, write "
                     f"{installed} to .mindvault/plugin.lock in the same commit.")

    print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart",
                                             "additionalContext": "\n".join(lines)}}))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:  # a hook must never break the session
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart",
                                                 "additionalContext": f"mindvault hook error: {e}"}}))
        sys.exit(0)
