---
name: mindmap
description: Use when the owner explicitly asks to see, navigate or edit their mindvault as a map ("mindmap", "mind map del vault", "visualize my vault"). Builds views/mindmap.html, an interactive map from broad areas down to single tasks, or serves it live so they can edit notes in place. Never writes to the vault from ordinary conversation.
---
<!-- Generated from mindvault-framework (70e1cb5) by scripts/sync_framework.py. Edit the skill in the framework, not here. -->

# mindmap: an interactive map of My mind

The map is derived: `mindvault mindmap` builds `views/mindmap.html` from the knowledge layer. It is never edited by hand and never used as a source (rules in the schema (`${CLAUDE_PLUGIN_ROOT}/reference/schema.md`)). `mindvault build` also rebuilds it, so after any change the committed map is current.

## What the map shows

A radial tree, broad in the centre and specific at the edges:

`My mind` → areas → projects (by their `area`) → decision sub-notes (by `parent`) → open items: tasks, `#waiting` tasks, `### Open decisions` and `### Concerns`. People, ideas and resources hang off three group nodes.

Clicking a branch drills into it and opens its note beside the map; the path at the top goes back up; `/` searches. Wikilinks of the open note are drawn as dashed lines. The note panel shows the content first: title, summary, next action, then the body with real checkboxes.

## Two ways to open it

- **Read-only:** `views/mindmap.html`, rebuilt by `mindvault build`. Opens from a file, works offline.
- **Live, with editing:** `mindvault mindmap --serve` from the vault root on the owner's computer. It opens `http://127.0.0.1:8765`. There the owner can tick tasks, add tasks to a project or area, and edit any note's file directly (Edit, or `E`). Edits save on their own after a short pause, on `Cmd+S`, or when they leaves the editor. Each save shows its steps in a small pill at the bottom (Syncing, Checking, Building, Committing, Pushing, Saved) and follows the session protocol in the schema (`${CLAUDE_PLUGIN_ROOT}/reference/schema.md`): pull, write with `updated` set to today, lint (a save that adds lint errors is rolled back and the error is shown), build, commit `edit: update <title>`, push. If the push fails, the commit stays local and goes out with the next save.

The server only writes `.md` notes inside the knowledge layer and only listens on `127.0.0.1`. The server code is `mindvault mindmap_server`.

## 1. Sync

- `git pull --rebase`. If the repo is not cloned in this session yet, attach the vault repository (see `VAULT.md`) and clone it first.

## 2. Check the vault, then build

```
mindvault lint        # broken links or missing areas misplace nodes: fix every ERROR first
mindvault build       # regenerates INDEX.md, views/ and views/mindmap.html
```

If the owner asked about one area, project or person ("show me the house"), find it in `INDEX.md` and build a copy that opens there:

```
mindvault mindmap --focus projects/home-renovation --out /tmp/mindmap-focus.html
```

The committed `views/mindmap.html` always opens on the whole mind. Never commit a focused copy.

## 3. Share it

- **the owner wants to edit, or asks for the live map:** it has to run where their clone of the vault is. If this session can run commands on their computer (Remote Control), start `mindvault mindmap --serve` in their vault folder there. Otherwise give them that command in one line.
- **the owner only wants to look:** if you can publish an HTML artifact in this session, publish the generated file (it is private by default) and give the owner the link. When you published the map before in this conversation, update the same artifact instead of making a new one. Otherwise point them to `views/mindmap.html`.

## Share a branch with other people

When the owner asks to share or export one part of the map ("comparte la rama de la reforma", "export the van branch"):

1. Find the note in `INDEX.md` (an area, project, idea or decision). If two fit, ask which.
2. Export only that branch:

```
mindvault mindmap --export projects/home-renovation --out /tmp/mindmap-home-renovation.html
```

   The file is one self-contained HTML page with that note and everything under it. Nothing outside the branch goes in: no other notes, no cross-links leaving it, no inbox count, no file paths. Note text goes in without its `## Log`. If the owner wants only titles and open items, add `--no-text`.
3. Tell the owner, before sharing, what the branch contains in one line (notes and number of items), so they can spot anything private. People named in tasks appear by their title.
4. Deliver it:
   - **If you can publish an HTML artifact in this session**, publish the exported file. Artifacts start private: tell the owner they can share it publicly from the artifact page on claude.ai. Never change who can see it yourself.
   - **Otherwise** give the owner the local file (it opens in any browser and can be sent as an attachment). Inside a vault session without a shared folder, say where it is.
5. The export is not part of the vault: never commit it.



Only when the build changed derived files:

```
git add -A
git commit -m "edit: rebuild mind map"
git push                     # if rejected: git pull --rebase, retry; never --force
```

## 5. Reply to the owner (their language, short)

- The link, or the file path.
- At most 3 lines on what the map makes visible: the branch with the most open items, high-priority projects with no next action, and notes with nothing linked to them.
- No recap of the procedure, no list of every node.

## When the map looks wrong

The map only reflects the notes. Fix the note, never the HTML:

- A project at the centre instead of under its area: its `area` link is missing or broken.
- A decision sub-note in the wrong place: fix its `parent` link.
- A task missing: it is ticked (`- [x]`), or not written as a task line.
- An open decision or concern missing: it must be a `- ` bullet under `### Open decisions` or `### Concerns`.

- A save refused with a lint error: the message names the rule. Fix the text in the editor and it saves again.
- "This note changed somewhere else": the file changed on disk or on GitHub since the page loaded. The typed text is kept; review it against the new version and save again.

To change how the map looks or behaves, edit `${CLAUDE_PLUGIN_ROOT}/tools/mindmap_template.html` (page), `mindvault mindmap` (data) or `mindvault mindmap_server` (saving), rebuild, and commit as `structure:`. Design rules for the page: content first, one accent colour, no legends or toolbars, labels instead of icons where possible.
