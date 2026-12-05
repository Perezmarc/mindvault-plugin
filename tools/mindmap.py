#!/usr/bin/env python3
"""Generate views/mindmap.html: an interactive, navigable map of the vault.

Usage (from the vault root):  python3 tools/mindmap.py [--out PATH]

The map is a tree from broad to specific:
  My mind -> areas -> projects -> decision sub-notes -> open items
  (tasks, waiting-on, open decisions, concerns), plus hubs for people,
  ideas and resources. Wikilinks between notes are drawn as cross-links.

Derived layer: the HTML is generated from the knowledge layer, never edited
by hand, and never used as a source. Opened as a file it is a read-only map.

With --export BRANCH it writes one self-contained HTML file with only that
branch (a note and everything under it), to share with other people. Nothing
outside the branch is included: no other notes, no cross-links leaving it, no
inbox count. Note text is included without its `## Log`; --no-text leaves out
note text entirely (titles, summaries, next actions and open items only).

With --serve it runs on http://127.0.0.1:8765 and notes can be edited in the
page: each save writes the note, runs lint and build, commits and pushes
(see tools/mindmap_server.py).
"""
import argparse
import json
import re
import sys
import tempfile
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from vault import KNOWLEDGE_DIRS, LINK_RE, ROOT, TASK_RE, iter_notes  # noqa: E402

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


def section_items(text: str):
    """Yield (kind, text, line) for bullets under `### Open decisions` and `### Concerns`."""
    kind = None
    for number, line in enumerate(text.splitlines(), start=1):
        h = HEADING_RE.match(line)
        if h:
            kind = ITEM_SECTIONS.get(h.group(2).strip().lower())
            continue
        if kind and not TASK_RE.match(line):
            b = BULLET_RE.match(line)
            if b and b.group(1) not in {"(none)", "(none yet)"}:
                yield kind, b.group(1), number


def build_graph() -> dict:
    notes = list(iter_notes(KNOWLEDGE_DIRS))
    titles = {n.link: n.meta.get("title") or n.path.stem for n in notes}
    nodes, links = [], []

    def add(node_id, label, kind, parent, **extra):
        nodes.append({"id": node_id, "label": label, "kind": kind, "parent": parent, **extra})

    add("root", "My mind", "root", None,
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
        source = (ROOT / n.path).read_text(encoding="utf-8")
        add(n.link, titles[n.link], m.get("type", "note"), parent_of(n),
            path=n.path.as_posix(), source=source, status=m.get("status", ""),
            priority=m.get("priority", ""), summary=m.get("summary", ""),
            next_action=m.get("next_action", ""), due=m.get("due", ""),
            updated=m.get("updated", ""))
        for i, t in enumerate(x for x in n.tasks if not x.done):
            add(f"{n.link}#t{i}", clean(t.text, titles), "waiting" if t.waiting else "task",
                n.link, due=t.due, file=n.path.as_posix(), line=t.line)
        for i, (kind, text, line) in enumerate(section_items(source)):
            add(f"{n.link}#{kind[0]}{i}", clean(text, titles), kind, n.link,
                file=n.path.as_posix(), line=line)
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
    ap.add_argument("--out", default=str(ROOT / "views" / "mindmap.html"))
    ap.add_argument("--focus", default="root",
                    help="note to open on, as a link path such as projects/home-renovation")
    ap.add_argument("--serve", action="store_true",
                    help="serve the map on http://127.0.0.1:8765 with editing, commit and push")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--export", metavar="BRANCH",
                    help="write a shareable HTML of one branch only, such as projects/home-renovation")
    ap.add_argument("--no-text", action="store_true",
                    help="with --export: leave out note text, keep titles, summaries and open items")
    args = ap.parse_args()
    focus = args.focus.strip().strip("[]").removesuffix(".md")
    if args.export:
        branch = args.export.strip().strip("[]").removesuffix(".md")
        out = Path(args.out) if args.out != str(ROOT / "views" / "mindmap.html") \
            else Path(tempfile.gettempdir()) / f"mindmap-{branch.replace('/', '-')}.html"
        export(branch, out, with_text=not args.no_text)
        return
    if args.serve:
        import mindmap_server
        mindmap_server.serve(args.port, focus)
        return
    write(Path(args.out), focus)


def render(focus: str = "root") -> str:
    """Return (page, graph): the page with the current graph embedded."""
    graph = build_graph()
    if focus != "root" and focus not in {x["id"] for x in graph["nodes"]}:
        raise ValueError(f"mindmap: no note called {focus}")
    graph["focus"] = focus
    data = json.dumps(graph, ensure_ascii=False).replace("</", "<\\/")
    template = (Path(__file__).resolve().parent / "mindmap_template.html").read_text(encoding="utf-8")
    return template.replace("/*__GRAPH__*/null", data), graph


LOG_RE = re.compile(r"^## Log\s*$.*?(?=^## |\Z)", re.M | re.S)


def branch_graph(branch: str, with_text: bool = True) -> dict:
    """Return only `branch` and its descendants, re-rooted at the branch."""
    graph = build_graph()
    byid = {x["id"]: x for x in graph["nodes"]}
    if branch not in byid or branch == "root":
        raise ValueError(f"mindmap: no note called {branch}")
    children = {}
    for x in graph["nodes"]:
        children.setdefault(x["parent"], []).append(x["id"])
    keep, todo = [], [branch]
    while todo:
        nid = todo.pop()
        keep.append(nid)
        todo.extend(children.get(nid, []))
    ids = set(keep)
    rename = lambda i: "root" if i == branch else i  # noqa: E731
    nodes = []
    for x in graph["nodes"]:
        if x["id"] not in ids:
            continue
        x = dict(x, id=rename(x["id"]), parent=None if x["id"] == branch else rename(x["parent"]))
        for private in ("path", "file", "line"):
            x.pop(private, None)
        if "source" in x:
            if with_text:
                body = re.sub(r"^---\n.*?\n---\n?", "", x["source"], flags=re.S)
                x["source"] = LOG_RE.sub("", body).rstrip() + "\n"
            else:
                x["source"] = ""
        nodes.append(x)
    links = [dict(source=rename(l["source"]), target=rename(l["target"]))
             for l in graph["links"] if l["source"] in ids and l["target"] in ids]
    return {"generated": graph["generated"], "inbox": 0, "shared": True,
            "focus": "root", "nodes": nodes, "links": links}


def export(branch: str, out: Path, with_text: bool = True) -> None:
    try:
        graph = branch_graph(branch, with_text)
    except ValueError as e:
        sys.exit(str(e))
    data = json.dumps(graph, ensure_ascii=False).replace("</", "<\\/")
    template = (Path(__file__).resolve().parent / "mindmap_template.html").read_text(encoding="utf-8")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(template.replace("/*__GRAPH__*/null", data), encoding="utf-8")
    notes = sum(1 for x in graph["nodes"] if "updated" in x)
    print(f"exported: {out} ({notes} notes, {len(graph['nodes'])} nodes)")


def write(out: Path, focus: str = "root") -> None:
    try:
        page, graph = render(focus)
    except ValueError as e:
        sys.exit(str(e))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    notes = sum(1 for x in graph["nodes"] if "updated" in x)
    shown = out.relative_to(ROOT) if out.is_relative_to(ROOT) else out
    print(f"built: {shown} ({notes} notes, {len(graph['nodes'])} nodes, {len(graph['links'])} cross-links)")


if __name__ == "__main__":
    main()
