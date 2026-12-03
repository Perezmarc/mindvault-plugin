#!/usr/bin/env python3
"""Generate views/diagram.html: an interactive, navigable map of the vault.

Usage (inside a vault):  mindvault diagram [--focus NOTE] [--out PATH]

The map is a tree from broad to specific:
  <owner>'s mind -> areas -> projects -> decision sub-notes -> open items
  (tasks, waiting-on, open decisions, concerns), plus hubs for people,
  ideas and resources. Wikilinks between notes are drawn as cross-links.

Derived layer: the HTML is generated from the knowledge layer, never edited
by hand, and never used as a source. It is self-contained (no network).
"""
import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from vault import KNOWLEDGE_DIRS, LINK_RE, ROOT, TASK_RE, iter_notes, load_config  # noqa: E402

PRIORITY_ORDER = {"high": 0, "medium": 1, "low": 2, "": 3}
HUBS = {"people": "People", "ideas": "Ideas", "resources": "Resources"}
ITEM_SECTIONS = {"open decisions": "question", "concerns": "concern"}
HEADING_RE = re.compile(r"^(#{2,3})\s+(.*\S)\s*$")
BULLET_RE = re.compile(r"^\s*[-*]\s+(.*\S)\s*$")


def first_link(value: str) -> str:
    m = LINK_RE.search(value or "")
    return m.group(1).strip() if m else ""


def clean(text: str, titles: dict) -> str:
    """Make task or bullet text readable: [[people/x]] -> its title, drop markup."""
    text = LINK_RE.sub(lambda m: titles.get(m.group(1).strip(), m.group(1).split("/")[-1]), text)
    text = re.sub(r"[📅✅⏳]\s*\d{4}-\d{2}-\d{2}", "", text)
    text = text.replace("#waiting", "").replace("**", "")
    return re.sub(r"\s+", " ", text).strip()


def section_items(body: str):
    """Yield (kind, text) for bullets under `### Open decisions` and `### Concerns`."""
    kind = None
    for line in body.splitlines():
        h = HEADING_RE.match(line)
        if h:
            kind = ITEM_SECTIONS.get(h.group(2).strip().lower())
            continue
        if kind and not TASK_RE.match(line):
            b = BULLET_RE.match(line)
            if b and b.group(1) not in {"(none)", "(none yet)"}:
                yield kind, b.group(1)


def build_graph() -> dict:
    notes = list(iter_notes(KNOWLEDGE_DIRS))
    titles = {n.link: n.meta.get("title") or n.path.stem for n in notes}
    nodes, links = [], []

    def add(node_id, label, kind, parent, **extra):
        nodes.append({"id": node_id, "label": label, "kind": kind, "parent": parent, **extra})

    owner = load_config().get("owner", "")
    add("root", f"{owner}'s mind" if owner else "My mind", "root", None,
        summary="Everything in the vault, from broad areas down to single tasks.")
    for folder, label in HUBS.items():
        add(f"hub:{folder}", label, "hub", "root",
            summary=f"Every note in {folder}/.")

    def parent_of(n) -> str:
        folder = n.path.parts[0]
        t = n.meta.get("type", "")
        target = first_link(n.meta.get("parent", "")) or (
            first_link(n.meta.get("area", "")) if t == "project" else "")
        if target in titles:
            return target
        if folder in HUBS:
            return f"hub:{folder}"
        return "root"

    for n in sorted(notes, key=lambda n: (PRIORITY_ORDER.get(n.meta.get("priority", ""), 3), n.link)):
        m = n.meta
        add(n.link, titles[n.link], m.get("type", "note"), parent_of(n),
            path=n.path.as_posix(), status=m.get("status", ""),
            priority=m.get("priority", ""), summary=m.get("summary", ""),
            next_action=m.get("next_action", ""), due=m.get("due", ""),
            updated=m.get("updated", ""))
        for i, t in enumerate(x for x in n.tasks if not x.done):
            add(f"{n.link}#t{i}", clean(t.text, titles), "waiting" if t.waiting else "task",
                n.link, due=t.due, path=f"{n.path.as_posix()}:{t.line}")
        for i, (kind, text) in enumerate(section_items(n.body)):
            add(f"{n.link}#{kind[0]}{i}", clean(text, titles), kind, n.link,
                path=n.path.as_posix())
        seen = set()
        for target in LINK_RE.findall(n.body + "\n" + "\n".join(m.values())):
            target = target.strip()
            if target in titles and target != n.link and target not in seen:
                seen.add(target)
                links.append({"source": n.link, "target": target})

    # Tree edges already connect a note to its parent; keep only the extra links.
    parent = {x["id"]: x["parent"] for x in nodes}
    links = [l for l in links
             if parent.get(l["source"]) != l["target"] and parent.get(l["target"]) != l["source"]]
    inbox = len(list((ROOT / "inbox").glob("*.md")))
    return {"generated": date.today().isoformat(), "inbox": inbox, "nodes": nodes, "links": links}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=str(ROOT / "views" / "diagram.html"))
    ap.add_argument("--focus", default="root",
                    help="note to open on, as a link path such as projects/camper-van-repairs")
    args = ap.parse_args()
    write(Path(args.out), args.focus.strip().strip("[]").removesuffix(".md"))


def write(out: Path, focus: str = "root") -> None:
    graph = build_graph()
    if focus != "root" and focus not in {x["id"] for x in graph["nodes"]}:
        sys.exit(f"diagram: no note called {focus}")
    graph["focus"] = focus
    data = json.dumps(graph, ensure_ascii=False).replace("</", "<\\/")
    template = (Path(__file__).resolve().parent / "diagram_template.html").read_text(encoding="utf-8")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(template.replace("/*__GRAPH__*/null", data), encoding="utf-8")
    notes = sum(1 for x in graph["nodes"] if "updated" in x)
    shown = out.relative_to(ROOT) if out.is_relative_to(ROOT) else out
    print(f"built: {shown} ({notes} notes, {len(graph['nodes'])} nodes, {len(graph['links'])} cross-links)")


if __name__ == "__main__":
    main()
