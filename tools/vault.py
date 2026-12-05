"""Shared helpers for reading the vault. Used by build.py and lint.py."""
import re
from dataclasses import dataclass, field
from pathlib import Path

from _plugin import ROOT  # mindvault-plugin: the vault is the folder you are in, not the folder above tools/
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
