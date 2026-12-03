#!/usr/bin/env python3
"""Check the vault against the schema in reference/schema.md (plugin).

Usage (inside a vault):  mindvault lint
Exit code 1 when there are errors. Warnings never fail.

Errors: missing required fields, wrong type for the folder, invalid status or
priority, projects without a valid area, broken wikilinks, duplicate open
tasks, bad file names, dumps without `captured`.
Warnings: stale active notes, empty next_action with open tasks, long notes,
old unprocessed dumps.
"""
import re
import sys
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from vault import (CONFIG_NAME, KNOWLEDGE_DIRS, LINK_RE, ROOT, is_vault,  # noqa: E402
                   iter_notes, link_target_exists)

FOLDER_TYPES = {
    "areas": {"area", "decision"},
    "projects": {"project", "decision"},
    "people": {"person"},
    "ideas": {"idea"},
    "resources": {"resource"},
}
STATUSES = {
    "area": {"active", "dormant"},
    "project": {"active", "waiting", "paused", "done", "dropped"},
    "decision": {"open", "decided", "dropped"},
    "person": {"active", "inactive"},
    "idea": {"seed", "exploring", "promoted", "dropped"},
    "resource": {"active", "outdated"},
    "dump": {"new", "processed"},
}
REQUIRED = ["type", "title", "summary", "status", "created", "updated"]
PRIORITIES = {"high", "medium", "low"}
SLUG_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*\.md$")
DUMP_NAME_RE = re.compile(r"^\d{4}-\d{2}-\d{2}-\d{4}(-\d+)?\.md$")
STALE_DAYS = 14
MAX_LINES = 200
INBOX_MAX_DAYS = 3


def days_since(value: str):
    try:
        return (date.today() - datetime.strptime(value[:10], "%Y-%m-%d").date()).days
    except ValueError:
        return None


def normalise(task: str) -> str:
    task = LINK_RE.sub(lambda m: m.group(1).split("/")[-1], task)
    task = re.sub(r"#\w+", "", task)
    task = re.sub(r"[📅✅⏳]\s*\d{4}-\d{2}-\d{2}", "", task)
    task = re.sub(r"[^\w\s]", "", task.lower())
    return re.sub(r"\s+", " ", task).strip()


def main() -> int:
    errors, warnings = [], []
    open_tasks = defaultdict(list)
    if not is_vault():
        print(f"ERROR: {ROOT} is not a mindvault vault (no {CONFIG_NAME}); run the init skill")
        return 1

    for n in iter_notes(KNOWLEDGE_DIRS):
        p, m = n.path.as_posix(), n.meta
        folder = n.path.parts[0]

        if not SLUG_RE.match(n.path.name):
            errors.append(f"{p}: file name must be lowercase kebab-case")
        missing = [k for k in REQUIRED if not m.get(k)]
        if missing:
            errors.append(f"{p}: missing {', '.join(missing)}")
        t = m.get("type", "")
        if t and t not in FOLDER_TYPES[folder]:
            errors.append(f"{p}: type '{t}' not allowed in {folder}/")
        if t in STATUSES and m.get("status") and m["status"] not in STATUSES[t]:
            errors.append(f"{p}: status '{m['status']}' invalid for {t} "
                          f"({', '.join(sorted(STATUSES[t]))})")
        if m.get("priority") and m["priority"] not in PRIORITIES:
            errors.append(f"{p}: priority must be high, medium or low")
        if t == "project":
            if not m.get("priority"):
                errors.append(f"{p}: project needs a priority")
            area = LINK_RE.search(m.get("area", "") or "")
            if not area or not link_target_exists(area.group(1)):
                errors.append(f"{p}: project needs a valid area link")
        if t == "decision" and not m.get("parent"):
            errors.append(f"{p}: decision needs a parent link")

        for target in LINK_RE.findall(n.body + "\n" + "\n".join(m.values())):
            if not link_target_exists(target):
                errors.append(f"{p}: broken link [[{target}]]")

        for task in n.tasks:
            if not task.done:
                key = normalise(task.text)
                if key:
                    open_tasks[key].append((p, task.line, task.text))

        active = m.get("status") in {"active", "open", "waiting"}
        if active and t in {"project", "area"}:
            if any(not tk.done for tk in n.tasks) and not m.get("next_action"):
                warnings.append(f"{p}: open tasks but empty next_action")
            age = days_since(m.get("updated", ""))
            if age is not None and age > STALE_DAYS:
                warnings.append(f"{p}: not updated for {age} days")
        if n.lines > MAX_LINES:
            warnings.append(f"{p}: {n.lines} lines; consider splitting into sub-notes")

    for entries in open_tasks.values():
        if len(entries) > 1:
            where = "; ".join(f"{path}:{line}" for path, line, _ in entries)
            errors.append(f"duplicate open task \"{entries[0][2]}\" at {where}")

    for d in ("inbox", "journal"):
        for path in sorted((ROOT / d).rglob("*.md")):
            if path.name.lower() == "readme.md":
                continue
            rel = path.relative_to(ROOT).as_posix()
            if not DUMP_NAME_RE.match(path.name):
                errors.append(f"{rel}: dump name must be YYYY-MM-DD-HHMM.md")
            from vault import read_note  # local import keeps the header short
            meta = read_note(path).meta
            if not meta.get("captured"):
                errors.append(f"{rel}: dump needs `captured`")
            if d == "inbox":
                age = days_since(meta.get("captured", ""))
                if age is not None and age > INBOX_MAX_DAYS:
                    warnings.append(f"{rel}: unprocessed for {age} days")

    for w in warnings:
        print(f"warning: {w}")
    for e in errors:
        print(f"ERROR: {e}")
    print("lint ok" if not errors else f"lint failed: {len(errors)} error(s)",
          f"({len(warnings)} warning(s))" if warnings else "")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
