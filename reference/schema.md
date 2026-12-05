# Plugin mode

These rules come first. The schema below is **mindvault-framework's `CLAUDE.md`, copied unchanged**. The framework is the single source of the rules and skills; this plugin only packages them. In this vault they are delivered by the mindvault plugin instead of living in the vault, so read the schema with these substitutions:

- **"`CLAUDE.md`" means this file.** The vault's own `CLAUDE.md`, if any, is only a pointer to the plugin.
- **Tools:** where the schema says `python3 tools/<tool>.py <args>`, run `mindvault <tool> <args>` (for example `mindvault lint`, `mindvault build`). If `mindvault` is not on the PATH, run `python3 <plugin>/tools/mindvault.py <tool> <args>`; the session start context gives the plugin folder.
- **Templates:** `templates/<type>.md` is `<plugin>/templates/<type>.md`, or print it with `mindvault template <type>`.
- **Skills:** `.claude/skills/<name>/SKILL.md` is the plugin skill `<name>`, run as `/<name>` (or `/mindvault:<name>`).
- **Framework and upstream:** a plugin vault has no `upstream` remote, no `.githooks/` and no framework files. Skip `git config core.hooksPath .githooks`. `tools/upstream.py sync` becomes `mindvault upstream sync`, which does nothing: framework updates arrive by updating the plugin (`/plugin marketplace update mindvault`).
- **Session start:** the plugin's SessionStart hook already pulls the vault. If it reports a failed pull, fix that first.
- **Vault settings:** `VAULT.md`, exactly as in the framework. A vault can move between the plugin and the framework: from the plugin to the framework with `python3 tools/upstream.py init` in a framework clone; from the framework to the plugin with the plugin's `init` skill.
- **Changing the rules or skills:** change them in [mindvault-framework](https://github.com/Perezmarc/mindvault-framework), never in a vault and never in the plugin's copies. The plugin picks them up on its next sync.

---

# mindvault: operating manual for Claude

A mindvault is a person's second brain and the **single source of truth** for everything on their mind: work, home, the projects they build, ideas, people, and life direction. The owner dumps thoughts unstructured, from any device. Your job is to keep the vault structured, deduplicated, current, and cheap to read.

This file is the schema. It defines the layout, note types, and rules. It is part of the **framework** and is the same in every vault.

## Framework and vaults

- **Framework** (`upstream`): the public `mindvault-framework` repository. It holds only the files listed in `.mindvault/framework.txt`: this file, `README.md`, `.claude/`, `.githooks/`, `templates/`, `tools/`. It never contains notes.
- **Vault** (`origin`): one private repository per person. It has the framework as its `upstream` remote and owns everything else: the notes, the derived files, and `VAULT.md`.
- **`VAULT.md`** holds this vault's owner, language, time zone and repository, plus vault-only rules that add to this file and win where they differ. Read it at the start of every session. "The owner" below means the person named there.
- **Never edit framework files inside a vault.** `tools/upstream.py sync` overwrites them. Vault-only skills go in `.claude/skills/my-<name>/`, which sync never touches. To change the framework, change the framework repository; every vault picks it up on its next push.
- **Never add notes to the framework repository.** Its pre-push hook (`tools/upstream.py framework-check`) refuses them.
- **Before every push, sync the framework:** `python3 tools/upstream.py sync`. The `.githooks/pre-push` hook enforces it: if `upstream` has moved, it syncs, commits, and stops the push so you push again. If `upstream` cannot be reached, the push goes ahead with a warning, so notes are never lost.
- **New vault:** see `README.md` ("Create a vault").

## Language

- **Everything in the vault is English**: folder names, file names, frontmatter keys and values, headings, tags, and every note Claude writes. Translate the owner's dumps into English when filing them.
- The only exception is the raw dump text in `inbox/` and `journal/`, which is kept verbatim as the original source.
- Reply to the owner in the language they write in.

## Session protocol

At the start of every session:

1. `git pull --rebase`, then `git config core.hooksPath .githooks` (enables the pre-push sync; the SessionStart hook in `.claude/settings.json` also does this).
2. Read `VAULT.md`, then `INDEX.md`. `INDEX.md` has one line per note: type, status, summary, next action.
3. Open only the notes the task needs. Never read whole folders "just in case". Never read `journal/` or `archive/` unless asked or needed for provenance.

After any change:

1. `python3 tools/lint.py`, then fix every error.
2. `python3 tools/build.py` (regenerates `INDEX.md` and `views/`).
3. `git add -A && git commit -m "<type>: <one-line summary>"`. Use the types `dump`, `today`, `inbox`, `review`, `roadmap`, `iterate`, `structure` or `edit`.
4. `python3 tools/upstream.py sync` (pulls framework updates and commits them, if any), then `git push`.
5. If the push is rejected: `git pull --rebase`, then retry. If the pre-push hook says the framework was updated, push again. **Never** force-push.

A change is not done until it is pushed.

## Layers

Each layer has one owner and one purpose.

| Layer | Paths | Owner | Rule |
|---|---|---|---|
| Raw | `inbox/`, `journal/` | The owner writes, Claude moves | Verbatim source. Never edited after capture. |
| Knowledge | `areas/`, `projects/`, `people/`, `ideas/`, `resources/` | Claude | Structured, deduplicated. Each fact has exactly one home. |
| Derived | `INDEX.md`, `views/` | `tools/build.py` | Generated. Never edited by hand. Never a source. |
| System (framework) | `CLAUDE.md`, `README.md`, `.claude/`, `.githooks/`, `templates/`, `tools/`, `.mindvault/framework.txt` | Framework repository | Rules and tooling. Read-only inside a vault; synced from `upstream`. |
| Vault settings | `VAULT.md`, `.mindvault/upstream.lock` | The owner, and `tools/upstream.py` | Owner, language, time zone, vault-only rules; last framework sync. |
| Archive | `archive/` | Claude | Inactive knowledge, same layout as the knowledge layer. |

The raw layer is not duplication. It is the original source that knowledge notes are compiled from, like an inbox of receipts behind a ledger. "No duplicates" applies within the knowledge layer.

## Layout

```
<vault>/
├── CLAUDE.md              framework: schema and rules (this file)
├── VAULT.md               vault: owner, language, time zone, vault-only rules
├── INDEX.md               derived: map of every knowledge note, read first
├── README.md              framework: human intro and how to create a vault
├── inbox/                 raw dumps waiting to be processed (one file per dump)
├── journal/YYYY/MM/       processed dumps, verbatim, with routing metadata
├── areas/                 ongoing responsibilities with no end date
├── projects/              finite efforts with a clear "done" state
├── people/                one note per person (or role, until the name is known)
├── ideas/                 uncommitted ideas: someday or maybe, explorations
├── resources/             stable reference knowledge on a topic
├── views/                 derived: tasks.md, waiting.md, today.md, inbox.md, week.md, roadmap.md, mindmap.html
├── archive/               finished or dropped notes, mirroring the folders above
├── templates/             framework: one template per note type
├── tools/                 framework: build.py, lint.py, mindmap.py (+ --serve to edit), upstream.py
├── .githooks/             framework: pre-push sync with upstream
├── .mindvault/            framework.txt (framework paths), upstream.lock (last sync)
└── .claude/               framework: settings.json, skills/ (see "Skills")
```

Keep nesting shallow, at most two levels below a top-level folder. Deep paths cost tokens and hide things.

### File naming

- Lowercase kebab-case English slugs: `home-renovation.md`, `kitchen-layout.md`.
- Dumps are named `YYYY-MM-DD-HHMM.md` (24h, in the owner's time zone from `VAULT.md`).
- Links are path-style without the extension: `[[projects/home-renovation]]`, `[[people/plumber]]`.

### When a note grows

A note starts as a single file: `projects/x.md`. If it grows past about 150 lines, or needs sub-notes (a big decision, a spec, research), create a sibling folder `projects/x/` for the sub-notes and **keep the main file at `projects/x.md`**. Links never break. Sub-notes take their own `type` (for example `decision`) and a `parent: "[[projects/x]]"` field.

## Note types

Every knowledge note declares what it **is** with `type`. Type decides location, allowed status values, and required fields.

| type | Location | What it is | status values | Extra required fields |
|---|---|---|---|---|
| `area` | `areas/` | Ongoing responsibility: work, home, health, ventures, life roadmap | `active`, `dormant` | none |
| `project` | `projects/` | Effort with a done state: "home renovation", "find a new job" | `active`, `waiting`, `paused`, `done`, `dropped` | `area`, `priority` |
| `decision` | sub-note under a project or area folder | One large decision with options and tradeoffs | `open`, `decided`, `dropped` | `parent` |
| `person` | `people/` | Someone the owner deals with: tradespeople, colleagues, family | `active`, `inactive` | none |
| `idea` | `ideas/` | Uncommitted idea: product, life, improvement | `seed`, `exploring`, `promoted`, `dropped` | none |
| `resource` | `resources/` | Stable reference knowledge on a topic | `active`, `outdated` | none |
| `dump` | `inbox/`, `journal/` | One raw capture | `new`, `processed` | `captured` |

Small decisions stay inline in their project or area under `### Open decisions`. Promote one to its own `decision` note when it needs more than about 10 lines.

## Frontmatter schema

```yaml
---
type: project                      # see "Note types"
title: Home renovation             # human title, English
summary: One line on what this is and why it exists.
status: active
priority: high | medium | low      # projects (required), areas (optional)
area: "[[areas/home]]"             # projects: the area they serve
parent: "[[projects/x]]"           # sub-notes only
next_action: One concrete physical action, or empty
due: YYYY-MM-DD                    # optional
created: YYYY-MM-DD
updated: YYYY-MM-DD
---
```

Required on every knowledge note: `type`, `title`, `summary`, `status`, `created`, `updated`. Update `updated` and `next_action` on every note you touch.

## Body layout

Areas and projects use these sections, in this order. Omit empty subsections.

```markdown
## Now
**Next action:** ...

### Tasks
- [ ] ...

### Waiting on
- [ ] ... #waiting [[people/x]]

### Open decisions
- **Question?** Options: A / B. Missing to decide: ...

### Concerns
- Worries without a clear action yet, each with the smallest step that would reduce it.

## Context
Stable facts: goals, constraints, specs, history that still matters.

## Log
- YYYY-MM-DD: what changed and why (newest first). Decisions taken land here with the reason.
```

`person`, `idea` and `resource` notes use `## Context` and `## Log`, plus `## Now` only when they have open items.

## Task syntax

```
- [ ] Call the plumber to book a visit [[people/plumber]] 📅 2026-12-10
- [ ] Get the electrician's quote #waiting [[people/electrician]]
- [x] Measure the kitchen ✅ 2026-12-03
```

- One line, starting with an imperative verb, concrete and physical ("Call", "Buy", "Send", "Decide between").
- `#waiting` means the ball is in someone else's court; link the person.
- `📅` is the due date and `✅` the completion date (Obsidian Tasks plugin compatible).
- Tasks live **only** in the project or area they belong to. Views collect them; views never own them.

## Single home: no duplicates

Before writing anything:

1. **Search first.** Check `INDEX.md`, then `grep -ril "<2-3 keywords>" areas projects people ideas resources`.
2. **If it exists, update it in place.** Refine the wording, change the status, add a date. Never add a second line that says the same thing.
3. **One fact, one home.** Pick the note the fact is primarily about. Everywhere else, link to it.
4. **Merge on sight.** If two notes cover the same thing, merge them into one, move the loser to `archive/`, and log the merge in both.
5. **People details** (phone, trade, price, reliability) live in `people/`. Projects link to the person and never copy the details.
6. **Contradictions:** the newer statement wins. Update the note and log the change with the date.

## Placement decision tree

For each atomic piece of a dump, take the first match:

1. **Action the owner must do?** Add it as a task in the matching project. With no project, use the matching area. If several actions share an outcome that has a done state, create a project.
2. **Waiting on someone?** Add a `#waiting` task in the project, linked to `people/<x>`. Create the person note if missing.
3. **Decision to make?** Add it under `### Open decisions` in the project or area, or as a `decision` sub-note if it is large.
4. **Decision made?** Log it with date and reason in `## Log`, remove it from `Open decisions`, and update the tasks it unblocks.
5. **Fact about a person?** Add it to `people/<x>`.
6. **Idea with no commitment?** Add it to `ideas/<slug>`. If a matching idea exists, extend it.
7. **Stable knowledge on a topic?** Add it to `resources/<topic>`, or to the project's `## Context` if only that project needs it.
8. **Thought about life direction, values or long-term plans?** Add it to `areas/life-roadmap`.
9. **Worry with no action yet?** Add it under `### Concerns` in the related area, with the smallest step that would reduce it.
10. **Genuinely unclear?** Leave it in the dump file in `inbox/`, add `## Questions` with one short question per item, and ask the owner.

Never invent facts, names, dates, prices or decisions. Keep the owner's intent.

## Evolving the structure

The structure is meant to change. Keep it consistent:

- **New area:** only for an ongoing responsibility that will never be "done". Most new things are projects.
- **New project:** when an outcome has a recognisable done state. Always set `area`.
- **Idea to project:** when the owner commits. Move `ideas/x.md` to `projects/x.md`, set `type: project` with `area` and `priority`, update links to the old path, and log it.
- **Finish or drop:** set `status: done` or `dropped`, log the reason, then move the note to the same path under `archive/`.
- **Rename or move:** update every link to the old path in the same commit (`grep -rl "old/path"`).
- **Schema change** (new type, field, folder or rule): make it in the framework repository: update this file, `templates/`, and `tools/lint.py` in the same commit, then add a line to "Structure changelog" below. Vault-only rules go in `VAULT.md` instead. Ask the owner first if the change reorganises existing notes.

## Skills

Skills run only on an explicit vault request: the owner invokes the skill, or says they are dictating to or asking about their vault ("te lo dicto", "mi vault", "mi mind vault"; dictation may write "volt" or "bolt"). Ordinary conversation is never saved, even when it contains tasks or ideas. When unsure, ask once whether to save it in the vault.

- `dump`: capture a thought verbatim in `inbox/`, then always run `process-dump`. Only on explicit request; ordinary conversation is never saved (`.claude/skills/dump/SKILL.md`)
- `process-dump`: file every new dump in `inbox/` into the right notes; called by `dump`, rarely by hand (`.claude/skills/process-dump/SKILL.md`)
- `today`: write `views/today.md` with at most 3 priorities (`.claude/skills/today/SKILL.md`)
- `inbox`: write `views/inbox.md` with every open task ranked in tiers (`.claude/skills/inbox/SKILL.md`)
- `review`: weekly review and vault health (`.claude/skills/review/SKILL.md`)
- `roadmap`: big-picture vision and direction per area, written to `views/roadmap.md` (`.claude/skills/roadmap/SKILL.md`). Direction lives in `areas/life-roadmap` (overall) and a `**Direction:**` line in each area's `## Context`.
- `iterate`: go deeper on one initiative through rounds of questions, starting from the goal of the iteration (`.claude/skills/iterate/SKILL.md`)
- `mindmap`: build `views/mindmap.html`, an interactive map from broad areas down to tasks; `--serve` makes it editable, with each save linted, built, committed and pushed; `--export` shares one branch as HTML (`.claude/skills/mindmap/SKILL.md`)

## Style

- Plain, direct English. No filler.
- Code, comments and variable names in English.
- When something clearly worries the owner, do not reduce it to a task. Record it, then look for the smallest concrete step that would reduce it.
- Ask before deleting a note or rewriting one wholesale. Archiving is always allowed.

## Structure changelog

Newest first.

- 2026-12-05: `mindmap --export <note>` writes one branch as a self-contained HTML page to share (no notes outside the branch, no `## Log`; `--no-text` for titles and open items only). The skill publishes it as an artifact when it can.
- 2026-12-05: Skill `diagram` renamed to `mindmap`: `tools/mindmap.py`, `tools/mindmap_server.py`, `tools/mindmap_template.html`, `views/mindmap.html`. Vaults delete the old `views/diagram.html`.
- 2026-12-05: Skills trigger only on explicit vault requests; `dump` never saves ordinary conversation and asks when unsure.
- 2026-12-03: `diagram` redesigned as a minimal mind map; `python3 tools/diagram.py --serve` (`tools/diagram_server.py`) edits notes from the map, and every save runs the after-change protocol and commits as `edit:`.
- 2026-12-03: `iterate` starts by setting the goal of the iteration (launch, unblock next steps, clean up assumed solutions, or other), adds an "Assumed solutions" gap, and stops when the goal is reached.
- 2026-12-03: v2, framework and vaults. This repository becomes the public framework (no notes); each person's vault is a private repository with the framework as `upstream`. Added `VAULT.md`, `.mindvault/framework.txt`, `tools/upstream.py` (sync, check, init, framework-check), `.githooks/pre-push`, `.claude/settings.json`. Skills: `dump` now captures and then always runs `process-dump`; added `process-dump`, `inbox`, `roadmap` (with `views/roadmap.md` and a `**Direction:**` line per area), `iterate`, and `diagram` (`tools/diagram.py`, `views/diagram.html`, built by `tools/build.py`).
- 2026-12-03: v1. Layers (raw, knowledge, derived, system, archive); typed notes; PARA folders plus `people/` and `ideas/`; derived `views/`; skills `dump`, `today`, `review`.
