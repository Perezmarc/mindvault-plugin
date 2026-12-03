"""Shared helpers for reading a vault. Used by every mindvault tool.

The tools live in the plugin; the vault is the content repo they act on.
The vault root is $MINDVAULT_ROOT, or the nearest folder at or above the
current directory that holds `.mindvault.json`.
"""
import json
import os
import re
from dataclasses import dataclass, field
from pathlib import Path

CONFIG_NAME = ".mindvault.json"


def find_root(start=None) -> Path:
    env = os.environ.get("MINDVAULT_ROOT")
    if env:
        return Path(env).expanduser().resolve()
    here = Path(start or Path.cwd()).resolve()
    for d in (here, *here.parents):
        if (d / CONFIG_NAME).is_file():
            return d
    return here


ROOT = find_root()


def is_vault(root: Path = None) -> bool:
    return ((root or ROOT) / CONFIG_NAME).is_file()


def load_config(root: Path = None) -> dict:
    try:
        return json.loads(((root or ROOT) / CONFIG_NAME).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
KNOWLEDGE_DIRS = ["areas", "projects", "people", "ideas", "resources"]
RAW_DIRS = ["inbox", "journal"]

TASK_RE = re.compile(r"^\s*- \[( |x|X)\]\s+(.*\S)\s*$")
LINK_RE = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|[^\]]*)?\]\]")
DUE_RE = re.compile(r"📅\s*(\d{4}-\d{2}-\d{2})")


@dataclass
class Task:
    text: str
    done: bool
    line: int

    @property
    def waiting(self) -> bool:
        return "#waiting" in self.text

    @property
    def due(self) -> str:
        m = DUE_RE.search(self.text)
        return m.group(1) if m else ""


@dataclass
class Note:
    path: Path  # relative to ROOT
    meta: dict
    body: str
    lines: int
    tasks: list = field(default_factory=list)

    @property
    def link(self) -> str:
        return self.path.with_suffix("").as_posix()


def parse_frontmatter(text: str):
    """Return (meta, body). Supports the flat `key: value` frontmatter used here."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text
    meta = {}
    for i, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            return meta, "\n".join(lines[i + 1:])
        if ":" in line and not line.startswith((" ", "\t", "#")):
            key, _, value = line.partition(":")
            value = value.split(" #", 1)[0].strip().strip('"').strip("'")
            meta[key.strip()] = value
    return meta, text


def read_note(path: Path) -> Note:
    text = path.read_text(encoding="utf-8")
    meta, body = parse_frontmatter(text)
    tasks = []
    for n, line in enumerate(text.splitlines(), start=1):
        m = TASK_RE.match(line)
        if m:
            tasks.append(Task(text=m.group(2), done=m.group(1).lower() == "x", line=n))
    return Note(path=path.relative_to(ROOT), meta=meta, body=body,
                lines=len(text.splitlines()), tasks=tasks)


def iter_notes(dirs):
    for d in dirs:
        base = ROOT / d
        if not base.exists():
            continue
        for path in sorted(base.rglob("*.md")):
            yield read_note(path)


def link_target_exists(target: str) -> bool:
    target = target.strip()
    candidate = ROOT / target
    return candidate.with_suffix(".md").exists() or candidate.exists()
