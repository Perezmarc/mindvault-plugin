#!/usr/bin/env python3
"""mindvault: run the mindvault tools on the vault you are in.

The framework's skills say `python3 tools/<tool>.py ...`; in the plugin the same
call is `mindvault <tool> ...`. Run it anywhere inside a vault (the folder that
holds VAULT.md).

  mindvault lint | build | diagram [...]   the framework tools, args passed through
  mindvault upstream ...                   no-op: the plugin replaces upstream sync
  mindvault init [--owner N] [--timezone TZ] [--language L] [--path DIR]
                                           scaffold a vault (framework-compatible)
  mindvault capture [--journal]            save stdin verbatim as a dump; prints its path
  mindvault close DUMP [NOTE ...]          move a processed dump to journal/YYYY/MM/
  mindvault template TYPE                  print a note template with today's date
  mindvault status                         JSON summary (used by the session hook)
  mindvault schema                         print the path of the rules file
"""
import argparse
import json
import re
import runpy
import sys
from datetime import date, datetime
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
PLUGIN = TOOLS.parent
sys.path.insert(0, str(TOOLS))
import _plugin  # noqa: E402

CONTENT_DIRS = ["inbox", "journal", "areas", "projects", "people", "ideas",
                "resources", "views", "archive"]
NOTE_TYPES = ["area", "project", "decision", "person", "idea", "resource", "dump"]
NOT_TOOLS = {"mindvault", "_plugin", "vault"}

VAULT_TEMPLATE = """# Vault

Settings for this vault. The rules, skills, templates and tools come from the
mindvault plugin (or from the framework `upstream`, if this vault uses one); this
file and the notes belong to this vault.

- Owner: {owner}
- Owner's language: {language}
- Time zone: {timezone}
- Vault repository: {origin}
- Framework (upstream): none, uses the mindvault plugin ({plugin})

## Vault rules

Rules for this vault only. They add to the schema and win where they differ.
"""


def now_local(cfg: dict) -> datetime:
    try:
        from zoneinfo import ZoneInfo
        return datetime.now(ZoneInfo(cfg.get("timezone") or "UTC"))
    except Exception:
        return datetime.now()


def need_vault() -> Path:
    if not _plugin.is_vault():
        sys.exit(f"mindvault: {_plugin.ROOT} is not a vault (no VAULT.md). "
                 "Run the init skill first, or cd into your vault.")
    return _plugin.ROOT


def render(template: str) -> str:
    return (template.replace("{{date:YYYY-MM-DD}}", date.today().isoformat())
                    .replace("{{time:HH:mm}}", datetime.now().strftime("%H:%M")))


def git_origin(root: Path) -> str:
    import subprocess
    r = subprocess.run(["git", "-C", str(root), "remote", "get-url", "origin"],
                       capture_output=True, text=True)
    return r.stdout.strip() or "(not set yet)"


# --- commands ---------------------------------------------------------------

def cmd_init(a) -> int:
    root = Path(a.path).expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)
    created = []
    for d in CONTENT_DIRS:
        p = root / d
        if not p.exists():
            p.mkdir(parents=True)
            created.append(d + "/")
        if not any(p.iterdir()):
            (p / ".gitkeep").touch()
    vault_md = root / "VAULT.md"
    if not vault_md.exists():
        vault_md.write_text(VAULT_TEMPLATE.format(
            owner=a.owner or "(name)", language=a.language or "(language)",
            timezone=a.timezone or "UTC", origin=git_origin(root),
            plugin="https://github.com/Perezmarc/mindvault-plugin"), encoding="utf-8")
        created.append("VAULT.md")
    owner = a.owner or "My"
    for name, src in {"CLAUDE.md": "CLAUDE.md", "README.md": "README.md",
                      ".gitignore": "gitignore"}.items():
        dst = root / name
        if not dst.exists():
            text = (PLUGIN / "templates" / "vault" / src).read_text(encoding="utf-8")
            dst.write_text(text.replace("{{owner}}", owner), encoding="utf-8")
            created.append(name)
    settings = root / ".claude" / "settings.json"
    if not settings.exists():
        # Declares the plugin in the vault itself, so every Claude Code session on
        # this repo loads it, including cloud sessions started from a phone.
        settings.parent.mkdir(exist_ok=True)
        settings.write_text((PLUGIN / "templates" / "vault" / "claude-settings.json")
                            .read_text(encoding="utf-8"), encoding="utf-8")
        created.append(".claude/settings.json")
    roadmap = root / "areas" / "life-roadmap.md"
    if not roadmap.exists():
        text = render((PLUGIN / "templates" / "area.md").read_text(encoding="utf-8"))
        text = text.replace("title:\n", "title: Life roadmap\n", 1).replace(
            "summary:\n", "summary: Overall vision, values and long-term direction.\n", 1)
        roadmap.write_text(text, encoding="utf-8")
        (root / "areas" / ".gitkeep").unlink(missing_ok=True)
        created.append("areas/life-roadmap.md")
    _plugin.record_plugin_version(root)
    print(f"vault ready at {root}")
    print("created: " + (", ".join(created) if created else "nothing new"))
    return 0


def cmd_capture(a) -> int:
    root = need_vault()
    text = sys.stdin.read().strip("\n")
    if not text.strip():
        sys.exit("mindvault capture: nothing on stdin")
    now = now_local(_plugin.load_config())
    folder = root / ("journal/" + now.strftime("%Y/%m") if a.journal else "inbox")
    folder.mkdir(parents=True, exist_ok=True)
    stem, n = now.strftime("%Y-%m-%d-%H%M"), 1
    path = folder / f"{stem}.md"
    while path.exists():
        n += 1
        path = folder / f"{stem}-{n}.md"
    status = "processed" if a.journal else "new"
    path.write_text(f"---\ntype: dump\ncaptured: {now.strftime('%Y-%m-%dT%H:%M')}\n"
                    f"status: {status}\n---\n{text}\n", encoding="utf-8")
    if not a.journal:
        (root / "inbox" / ".gitkeep").unlink(missing_ok=True)
    print(path.relative_to(root).as_posix())
    return 0


def cmd_close(a) -> int:
    root = need_vault()
    src = Path(a.dump) if Path(a.dump).is_absolute() else root / a.dump
    if not src.is_file() or src.parent.resolve() != (root / "inbox").resolve():
        sys.exit(f"mindvault close: {a.dump} is not a dump in inbox/")
    text = src.read_text(encoding="utf-8")
    m = re.search(r"^captured:\s*(\d{4})-(\d{2})", text, re.M)
    year, month = (m.group(1), m.group(2)) if m else date.today().strftime("%Y-%m").split("-")
    dst = root / "journal" / year / month / src.name
    if dst.exists():
        sys.exit(f"mindvault close: {dst.relative_to(root)} already exists")
    dst.parent.mkdir(parents=True, exist_ok=True)
    text = re.sub(r"^status:.*$", "status: processed", text, count=1, flags=re.M)
    if a.links:
        links = ", ".join('"[[' + l.strip().strip("[]").removesuffix(".md") + ']]"' for l in a.links)
        text = re.sub(r"^routed_to:.*\n", "", text, flags=re.M)
        text = text.replace("\nstatus: processed\n", f"\nstatus: processed\nrouted_to: [{links}]\n", 1)
    dst.write_text(text, encoding="utf-8")
    src.unlink()
    if not any((root / "inbox").iterdir()):
        (root / "inbox" / ".gitkeep").touch()
    print(dst.relative_to(root).as_posix())
    return 0


def cmd_template(a) -> int:
    print(render((PLUGIN / "templates" / f"{a.type}.md").read_text(encoding="utf-8")), end="")
    return 0


def cmd_status(a) -> int:
    if not _plugin.is_vault():
        print(json.dumps({"vault": False, "cwd": str(_plugin.ROOT)}))
        return 1
    cfg = _plugin.load_config()
    print(json.dumps({"vault": True, "root": str(_plugin.ROOT), **cfg,
                      "inbox": len(list((_plugin.ROOT / "inbox").glob("*.md"))),
                      "vault_plugin_version": _plugin.vault_plugin_version(),
                      "plugin_version": _plugin.plugin_version()}, ensure_ascii=False))
    return 0


def cmd_schema(a) -> int:
    print(PLUGIN / "reference" / "schema.md")
    return 0


def cmd_upstream(argv) -> int:
    print("mindvault plugin: the framework comes from the plugin, so there is no "
          "upstream to sync. Nothing to do; go ahead and push.")
    return 0


def run_tool(name: str, argv) -> int:
    """Run a framework tool (tools/<name>.py) on the current vault."""
    need_vault()
    sys.argv = [str(TOOLS / f"{name}.py"), *argv]
    try:
        runpy.run_path(str(TOOLS / f"{name}.py"), run_name="__main__")
    except SystemExit as e:
        return e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
    return 0


def main() -> int:
    tools = sorted(p.stem for p in TOOLS.glob("*.py")
                   if p.stem not in NOT_TOOLS and not p.stem.startswith("_")
                   and not p.stem.endswith("_server"))
    argv = sys.argv[1:]
    if argv and argv[0] in tools:
        return run_tool(argv[0], argv[1:])
    if argv and argv[0] == "upstream":
        return cmd_upstream(argv[1:])

    ap = argparse.ArgumentParser(prog="mindvault", description=__doc__.split("\n\n")[0],
                                 epilog="framework tools: " + ", ".join(tools))
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("init")
    p.add_argument("--path", default=".")
    p.add_argument("--owner")
    p.add_argument("--timezone")
    p.add_argument("--language")
    p.set_defaults(fn=cmd_init)
    p = sub.add_parser("capture")
    p.add_argument("--journal", action="store_true")
    p.set_defaults(fn=cmd_capture)
    p = sub.add_parser("close")
    p.add_argument("dump")
    p.add_argument("links", nargs="*")
    p.set_defaults(fn=cmd_close)
    p = sub.add_parser("template")
    p.add_argument("type", choices=NOTE_TYPES)
    p.set_defaults(fn=cmd_template)
    sub.add_parser("status").set_defaults(fn=cmd_status)
    sub.add_parser("schema").set_defaults(fn=cmd_schema)
    for t in tools:
        sub.add_parser(t, help=f"framework tool tools/{t}.py")
    a = ap.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
