#!/usr/bin/env python3
"""Package mindvault-framework into this plugin. The framework is the single source.

  python3 scripts/sync_framework.py                 # fetch framework main, sync
  python3 scripts/sync_framework.py --source DIR    # sync from a local framework clone
  python3 scripts/sync_framework.py --check         # exit 1 if a sync would change files
  python3 scripts/sync_framework.py --bump          # also bump the patch version on change

What it copies (everything else in the plugin is plugin-owned and never touched):

  framework                          plugin
  CLAUDE.md                     ->   reference/schema.md  (after reference/plugin-mode.md)
  templates/*.md                ->   templates/*.md
  tools/*  (not upstream.py)    ->   tools/*              (vault.py takes ROOT from tools/_plugin.py)
  .claude/skills/<name>/        ->   skills/<name>/       (paths rewritten for plugin mode)

Plugin-owned: skills/init, skills/mindump, skills/mindvault, tools/mindvault.py,
tools/_plugin.py, templates/vault/, reference/plugin-mode.md, scripts/, hooks/.
The framework commit is recorded in framework.lock.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

PLUGIN = Path(__file__).resolve().parent.parent
FRAMEWORK_URL = "https://github.com/Perezmarc/mindvault-framework"
PLUGIN_SKILLS = {"init", "mindump", "mindvault"}
SKIP_TOOLS = {"upstream.py"}
PLUGIN_TOOLS = {"mindvault.py", "_plugin.py"}
GENERATED_NOTE = ("<!-- Generated from mindvault-framework ({ref}) by scripts/sync_framework.py. "
                  "Edit the skill in the framework, not here. -->\n")

VAULT_ROOT_LINE = "ROOT = Path(__file__).resolve().parent.parent"
VAULT_ROOT_PATCH = ("from _plugin import ROOT  # mindvault-plugin: the vault is the folder you are in, "
                    "not the folder above tools/")


class SyncError(Exception):
    pass


# --- transforms ---------------------------------------------------------------

def adapt_skill(text: str, ref: str) -> str:
    """Rewrite framework paths so a skill works from the plugin."""
    root = "${CLAUDE_PLUGIN_ROOT}"
    text = re.sub(r"python3 tools/(\w+)\.py", r"mindvault \1", text)
    text = re.sub(r"`tools/(\w+)\.py`", r"`mindvault \1`", text)
    text = re.sub(r"`tools/([\w.]+)`", rf"`{root}/tools/\1`", text)
    text = re.sub(r"`templates/([\w<>.-]+\.md)`", rf"`{root}/templates/\1`", text)
    text = re.sub(r"\(?`\.claude/skills/([\w-]+)/SKILL\.md`\)?",
                  rf"(`{root}/skills/\1/SKILL.md`)", text)
    text = text.replace("`CLAUDE.md`", f"the schema (`{root}/reference/schema.md`)")
    # Put the provenance note right after the frontmatter.
    m = re.match(r"(---\n.*?\n---\n)", text, re.S)
    if not m:
        raise SyncError("skill without frontmatter")
    return m.group(1) + GENERATED_NOTE.format(ref=ref) + text[m.end():]


def adapt_tool(name: str, text: str) -> str:
    if name == "vault.py":
        if VAULT_ROOT_LINE not in text:
            raise SyncError("tools/vault.py no longer defines ROOT the expected way; "
                            "update VAULT_ROOT_LINE in scripts/sync_framework.py")
        text = text.replace(VAULT_ROOT_LINE, VAULT_ROOT_PATCH)
    # Tools that call other tools by relative path must find them next to themselves.
    text = re.sub(r'sys\.executable, "tools/(\w+\.py)"',
                  r'sys.executable, str(Path(__file__).resolve().parent / "\1")', text)
    return text


# --- sync -----------------------------------------------------------------------

def fetch(ref: str) -> Path:
    tmp = Path(tempfile.mkdtemp(prefix="mindvault-framework-"))
    cmd = ["git", "clone", "--quiet", "--depth", "1", "--branch", ref, FRAMEWORK_URL, str(tmp)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise SyncError(f"could not clone {FRAMEWORK_URL}@{ref}: {r.stderr.strip()}")
    return tmp


def framework_ref(src: Path) -> str:
    r = subprocess.run(["git", "-C", str(src), "rev-parse", "HEAD"], capture_output=True, text=True)
    return r.stdout.strip() or "local"


def planned_files(src: Path, ref: str) -> dict:
    """Map plugin path -> content (bytes) for every framework-owned file."""
    out = {}
    if not (src / "CLAUDE.md").is_file() or not (src / ".claude/skills").is_dir():
        raise SyncError(f"{src} does not look like mindvault-framework")
    preamble = (PLUGIN / "reference/plugin-mode.md").read_text(encoding="utf-8")
    out["reference/schema.md"] = (preamble + (src / "CLAUDE.md").read_text(encoding="utf-8")).encode()
    for p in sorted((src / "templates").glob("*.md")):
        out[f"templates/{p.name}"] = p.read_bytes()
    for p in sorted((src / "tools").iterdir()):
        if p.is_file() and p.name not in SKIP_TOOLS and not p.name.startswith("."):
            if p.name in PLUGIN_TOOLS:
                raise SyncError(f"framework tool {p.name} clashes with a plugin-owned tool")
            data = p.read_text(encoding="utf-8") if p.suffix == ".py" else None
            out[f"tools/{p.name}"] = adapt_tool(p.name, data).encode() if data is not None else p.read_bytes()
    for d in sorted((src / ".claude/skills").iterdir()):
        if not d.is_dir():
            continue
        if d.name in PLUGIN_SKILLS:
            raise SyncError(f"framework skill {d.name} clashes with a plugin-owned skill")
        for p in sorted(d.rglob("*")):
            if p.is_file():
                rel = f"skills/{d.name}/{p.relative_to(d).as_posix()}"
                out[rel] = (adapt_skill(p.read_text(encoding="utf-8"), ref[:7]).encode()
                            if p.name == "SKILL.md" else p.read_bytes())
    return out


def owned_now() -> set:
    """Framework-owned paths currently in the plugin (to delete ones the framework dropped)."""
    lock = PLUGIN / "framework.lock"
    if lock.exists():
        return set(json.loads(lock.read_text()).get("files", []))
    return set()


def bump_patch() -> str:
    pj = PLUGIN / ".claude-plugin/plugin.json"
    data = json.loads(pj.read_text())
    major, minor, patch = (data["version"].split(".") + ["0", "0"])[:3]
    data["version"] = f"{major}.{minor}.{int(patch) + 1}"
    pj.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    return data["version"]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--source", help="local framework clone (default: fetch from GitHub)")
    ap.add_argument("--ref", default="main")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--bump", action="store_true")
    a = ap.parse_args()
    tmp = None
    try:
        src = Path(a.source).resolve() if a.source else (tmp := fetch(a.ref))
        ref = framework_ref(src)
        files = planned_files(src, ref)
    except SyncError as e:
        print(f"sync failed: {e}", file=sys.stderr)
        return 2
    finally:
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)

    changed = [p for p, data in files.items()
               if not (PLUGIN / p).is_file() or (PLUGIN / p).read_bytes() != data]
    removed = sorted(owned_now() - set(files))
    if a.check:
        for p in changed + removed:
            print(f"out of date: {p}")
        print("in sync" if not (changed or removed) else f"{len(changed) + len(removed)} file(s) differ")
        return 1 if (changed or removed) else 0

    for p in changed:
        (PLUGIN / p).parent.mkdir(parents=True, exist_ok=True)
        (PLUGIN / p).write_bytes(files[p])
    for p in removed:
        (PLUGIN / p).unlink(missing_ok=True)
        try:
            (PLUGIN / p).parent.rmdir()
        except OSError:
            pass
    for p in files:
        if p.startswith("tools/") and p.endswith(".py"):
            (PLUGIN / p).chmod(0o755)
    old = json.loads((PLUGIN / "framework.lock").read_text()) if (PLUGIN / "framework.lock").exists() else {}
    lock = {"repository": FRAMEWORK_URL, "commit": ref,
            "synced": old.get("synced") if not (changed or removed) else date.today().isoformat(),
            "files": sorted(files)}
    (PLUGIN / "framework.lock").write_text(json.dumps(lock, indent=2) + "\n")
    version = bump_patch() if a.bump and (changed or removed) else None
    print(f"framework {ref[:7]}: {len(changed)} updated, {len(removed)} removed"
          + (f", plugin version {version}" if version else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
