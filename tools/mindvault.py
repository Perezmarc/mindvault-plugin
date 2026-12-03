#!/usr/bin/env python3
"""mindvault: the command line the plugin's skills use to act on a vault.

Run it from anywhere inside a vault (the folder holding `.mindvault.json`).

  mindvault init [--owner NAME] [--timezone TZ] [--language LANG]
                                  scaffold a content-only vault in the current folder
  mindvault capture [--journal]   save stdin verbatim as a dump; prints its path
  mindvault close DUMP [LINK ...] move a processed dump from inbox/ to journal/YYYY/MM/
  mindvault lint                  check the vault against the schema
  mindvault build                 regenerate INDEX.md and views/
  mindvault diagram [--focus NOTE] [--out PATH]
                                  build the interactive map
  mindvault template TYPE         print the template for a note type
  mindvault status                one-line summary (used by the session hook)
  mindvault schema                print the path of the schema (rules) file
"""
import argparse
import json
import re
import sys
from datetime import date, datetime
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
PLUGIN = TOOLS.parent
sys.path.insert(0, str(TOOLS))
import vault  # noqa: E402

VAULT_DIRS = ["inbox", "journal", "areas", "projects", "people", "ideas",
              "resources", "views", "archive"]
NOTE_TYPES = ["area", "project", "decision", "person", "idea", "resource", "dump"]


def plugin_version() -> str:
    try:
        return json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text())["version"]
    except (OSError, ValueError, KeyError):
        return "0"


def now_local(cfg: dict) -> datetime:
    tz = cfg.get("timezone") or "UTC"
    try:
        from zoneinfo import ZoneInfo
        return datetime.now(ZoneInfo(tz))
    except Exception:  # unknown zone or no tzdata: fall back to the machine clock
        return datetime.now()


def need_vault() -> Path:
    if not vault.is_vault():
        sys.exit(f"mindvault: {vault.ROOT} is not a vault (no {vault.CONFIG_NAME}). "
                 "Run the init skill first, or cd into your vault.")
    return vault.ROOT


def render(template: str, today: str) -> str:
    return (template.replace("{{date:YYYY-MM-DD}}", today)
                    .replace("{{time:HH:mm}}", datetime.now().strftime("%H:%M")))


# --- commands -------------------------------------------------------------

def cmd_init(a) -> int:
    root = Path(a.path).expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)
    cfg_path = root / vault.CONFIG_NAME
    cfg = vault.load_config(root) if cfg_path.exists() else {}
    cfg.update({k: v for k, v in {"owner": a.owner, "timezone": a.timezone,
                                  "language": a.language}.items() if v})
    cfg.setdefault("owner", "")
    cfg.setdefault("timezone", "UTC")
    cfg.setdefault("language", "the owner's language")
    cfg["schema_version"] = 1
    cfg["plugin_version"] = plugin_version()
    created = []
    for d in VAULT_DIRS:
        p = root / d
        if not p.exists():
            p.mkdir(parents=True)
            created.append(d + "/")
        if not any(p.iterdir()):
            (p / ".gitkeep").touch()
    files = {
        "CLAUDE.md": PLUGIN / "templates" / "vault" / "CLAUDE.md",
        "README.md": PLUGIN / "templates" / "vault" / "README.md",
        ".gitignore": PLUGIN / "templates" / "vault" / "gitignore",
    }
    owner = cfg["owner"] or "My"
    for name, src in files.items():
        dst = root / name
        if dst.exists():
            continue
        text = src.read_text(encoding="utf-8").replace("{{owner}}", owner)
        dst.write_text(text, encoding="utf-8")
        created.append(name)
    roadmap = root / "areas" / "life-roadmap.md"
    if not roadmap.exists():
        text = render((PLUGIN / "templates" / "area.md").read_text(encoding="utf-8"),
                      date.today().isoformat())
        text = text.replace("title:\n", "title: Life roadmap\n", 1).replace(
            "summary:\n", "summary: Life direction, values and long-term plans.\n", 1)
        roadmap.write_text(text, encoding="utf-8")
        (root / "areas" / ".gitkeep").unlink(missing_ok=True)
        created.append("areas/life-roadmap.md")
    cfg_path.write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"vault ready at {root}")
    print("created: " + (", ".join(created) if created else "nothing new"))
    return 0


def cmd_capture(a) -> int:
    root = need_vault()
    cfg = vault.load_config()
    text = sys.stdin.read().strip("\n")
    if not text.strip():
        sys.exit("mindvault capture: nothing on stdin")
    now = now_local(cfg)
    if a.journal:
        folder = root / "journal" / now.strftime("%Y") / now.strftime("%m")
    else:
        folder = root / "inbox"
    folder.mkdir(parents=True, exist_ok=True)
    stem, n = now.strftime("%Y-%m-%d-%H%M"), 1
    path = folder / f"{stem}.md"
    while path.exists() or (a.journal and (root / "inbox" / path.name).exists()):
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
    src = (root / a.dump) if not Path(a.dump).is_absolute() else Path(a.dump)
    if not src.is_file() or src.parent.resolve() != (root / "inbox").resolve():
        sys.exit(f"mindvault close: {a.dump} is not a dump in inbox/")
    text = src.read_text(encoding="utf-8")
    meta, _ = vault.parse_frontmatter(text)
    captured = meta.get("captured", "")[:7] or date.today().strftime("%Y-%m")
    year, month = captured.split("-")
    dst_dir = root / "journal" / year / month
    dst_dir.mkdir(parents=True, exist_ok=True)
    dst = dst_dir / src.name
    if dst.exists():
        sys.exit(f"mindvault close: {dst.relative_to(root)} already exists")
    text = re.sub(r"^status:.*$", "status: processed", text, count=1, flags=re.M)
    if a.links:
        links = ", ".join('"[[' + l.strip().strip("[]").removesuffix(".md") + ']]"' for l in a.links)
        text = re.sub(r"^routed_to:.*\n", "", text, flags=re.M)
        text = text.replace("\nstatus: processed\n", f"\nstatus: processed\nrouted_to: [{links}]\n", 1)
    dst.write_text(text, encoding="utf-8")
    src.unlink()
    inbox = root / "inbox"
    if not any(inbox.iterdir()):
        (inbox / ".gitkeep").touch()
    print(dst.relative_to(root).as_posix())
    return 0


def cmd_lint(a) -> int:
    import lint
    return lint.main()


def cmd_build(a) -> int:
    need_vault()
    import build
    build.main()
    return 0


def cmd_diagram(a) -> int:
    need_vault()
    import diagram
    out = Path(a.out) if a.out else vault.ROOT / "views" / "diagram.html"
    diagram.write(out, a.focus.strip().strip("[]").removesuffix(".md"))
    return 0


def cmd_template(a) -> int:
    print(render((PLUGIN / "templates" / f"{a.type}.md").read_text(encoding="utf-8"),
                 date.today().isoformat()), end="")
    return 0


def cmd_status(a) -> int:
    if not vault.is_vault():
        print("not a vault")
        return 1
    cfg = vault.load_config()
    inbox = [p for p in (vault.ROOT / "inbox").glob("*.md")]
    print(json.dumps({"root": str(vault.ROOT), "owner": cfg.get("owner", ""),
                      "timezone": cfg.get("timezone", ""), "language": cfg.get("language", ""),
                      "inbox": len(inbox), "vault_plugin_version": cfg.get("plugin_version", ""),
                      "plugin_version": plugin_version()}))
    return 0


def cmd_schema(a) -> int:
    print(PLUGIN / "reference" / "schema.md")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(prog="mindvault", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("init")
    p.add_argument("--path", default=".")
    p.add_argument("--owner")
    p.add_argument("--timezone")
    p.add_argument("--language")
    p.set_defaults(fn=cmd_init)
    p = sub.add_parser("capture")
    p.add_argument("--journal", action="store_true",
                   help="write straight to journal/ as processed (for iterate answers)")
    p.set_defaults(fn=cmd_capture)
    p = sub.add_parser("close")
    p.add_argument("dump")
    p.add_argument("links", nargs="*", help="notes the dump fed, e.g. projects/x")
    p.set_defaults(fn=cmd_close)
    sub.add_parser("lint").set_defaults(fn=cmd_lint)
    sub.add_parser("build").set_defaults(fn=cmd_build)
    p = sub.add_parser("diagram")
    p.add_argument("--focus", default="root")
    p.add_argument("--out")
    p.set_defaults(fn=cmd_diagram)
    p = sub.add_parser("template")
    p.add_argument("type", choices=NOTE_TYPES)
    p.set_defaults(fn=cmd_template)
    sub.add_parser("status").set_defaults(fn=cmd_status)
    sub.add_parser("schema").set_defaults(fn=cmd_schema)
    a = ap.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
