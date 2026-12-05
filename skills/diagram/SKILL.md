---
name: diagram
description: Use when the owner explicitly asks see their mindvault as a map ("diagram", "mind map", "visualize my vault"). Builds views/diagram.html, an interactive graph from broad areas down to single tasks, then shares it. Never writes to the vault from ordinary conversation.
---

# diagram: an interactive map of the owner's mind

The map is derived: `mindvault diagram` builds `views/diagram.html` from the knowledge layer. It is never edited by hand and never used as a source (rules in the schema). `mindvault build` also rebuilds it, so after any change the committed map is current.

## What the map shows

A radial tree, broad in the centre and specific at the edges:

`<owner>'s mind` → areas → projects (by their `area`) → decision sub-notes (by `parent`) → open items: tasks, `#waiting` tasks, `### Open decisions` and `### Concerns`. People, ideas and resources hang off three group nodes. Wikilinks between notes are dashed cross-links.

In the browser the owner can click a node to open or close it, focus on any branch (double-click, Enter, or "Focus on this"), go back up with the breadcrumb, search with `/`, toggle tasks and links, and read the side panel: summary, next action, items, links in and out, and the file path. It works offline, on a phone, and in light or dark mode.

## 1. Sync

- Work from the vault root (the folder with `.mindvault.json`). If the SessionStart hook did not report a pull, `git pull --rebase`.

## 2. Check the vault, then build

```
mindvault lint             # broken links or missing areas misplace nodes: fix every ERROR first
mindvault build           # regenerates INDEX.md, views/ and views/diagram.html
```

If the owner asked about one area, project or person ("show me the van"), find it in `INDEX.md` and build a copy that opens there:

```
mindvault diagram --focus projects/camper-van-repairs --out /tmp/diagram-focus.html
```

The committed `views/diagram.html` always opens on the whole mind. Never commit a focused copy.

## 3. Share it

- If you can publish an HTML artifact in this session, publish the generated file (it is private by default) and give the owner the link. When you published the map before in this conversation, update the same artifact instead of making a new one.
- Otherwise tell the owner to open `views/diagram.html` in a browser (download it from GitHub, or open it from their local clone).

## 4. Commit and push

Only when the build changed derived files:

```
git add -A
git commit -m "edit: rebuild mind map"
git push                     # if rejected: git pull --rebase, retry; never --force
```

## 5. Reply to the owner (owner's language, short)

- The link, or the file path.
- At most 3 lines on what the map makes visible: the branch with the most open items, high-priority projects with no next action, and notes with nothing linked to them.
- No recap of the procedure, no list of every node.

## When the map looks wrong

The map only reflects the notes. Fix the note, never the HTML:

- A project at the centre instead of under its area: its `area` link is missing or broken.
- A decision sub-note in the wrong place: fix its `parent` link.
- A task missing: it is ticked (`- [x]`), or not written as a task line.
- An open decision or concern missing: it must be a `- ` bullet under `### Open decisions` or `### Concerns`.

To change how the map looks or behaves, change `tools/diagram_template.html` (page) or `tools/diagram.py` (data) in the mindvault plugin repo, not in the vault, and release a new plugin version.
