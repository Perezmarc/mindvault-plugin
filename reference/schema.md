# mindvault schema

The rules every mindvault vault follows. It ships with the mindvault plugin, so every vault gets the same rules and updates arrive with the plugin. A vault's own `CLAUDE.md` holds only local preferences (owner, language, extra areas); where the two differ, the vault's `CLAUDE.md` wins.

A vault is the owner's second brain and the **single source of truth** for everything on their mind: work, home, projects, ideas, people, and life direction. The owner dumps thoughts unstructured, from any device. Claude keeps the vault structured, deduplicated, current, and cheap to read.

"The owner" is the `owner` in `.mindvault.json` at the vault root.

## Tools

The plugin puts a `mindvault` command on the PATH. If it is missing, run `python3 <plugin>/tools/mindvault.py` with the same arguments (the session context gives the full path).

| Command | What it does |
|---|---|
| `mindvault capture` | Saves stdin verbatim as `inbox/YYYY-MM-DD-HHMM.md` in the owner's timezone; prints the path. `--journal` writes a processed dump to `journal/` instead. |
| `mindvault close inbox/<file> <note> ...` | Moves a processed dump to `journal/YYYY/MM/`, sets `status: processed` and `routed_to`. |
| `mindvault template <type>` | Prints the template for a note type, with today's date filled in. |
| `mindvault lint` | Checks the vault against this schema. Exit 1 on errors. |
| `mindvault build` | Regenerates `INDEX.md`, `views/tasks.md`, `views/waiting.md` and `views/diagram.html`. |
| `mindvault diagram [--focus <note>] [--out <path>]` | Builds the interactive map. |
| `mindvault status` | JSON: owner, timezone, inbox count, plugin versions. |

## Language

- **Everything in the vault is English**: folder names, file names, frontmatter keys and values, headings, tags, and every note Claude writes. Translate the owner's dumps into English when filing them.
- The only exception is the raw dump text in `inbox/` and `journal/`, kept verbatim as the original source.
- Reply to the owner in the language they write in (or the `language` in `.mindvault.json`).

## Session protocol

At the start of every session the plugin's SessionStart hook pulls the vault. If it reports a failed pull, fix that first. Then:

1. Read `INDEX.md`. It has one line per note: type, status, summary, next action.
2. Open only the notes the task needs. Never read whole folders "just in case". Never read `journal/` or `archive/` unless asked or needed for provenance.

After any change:

1. `mindvault lint`, then fix every ERROR.
2. `mindvault build`.
3. If the session context says the plugin is newer than the vault's record, set `plugin_version` in `.mindvault.json` to the installed version.
4. `git add -A && git commit -m "<type>: <one-line summary>" && git push`. Use the types `dump`, `today`, `inbox`, `review`, `structure` or `edit`.
5. If the push is rejected: `git pull --rebase`, then retry. **Never** force-push.

A change is not done until it is pushed. If the vault has no remote, commit and say the change is local only.

## Layers

| Layer | Paths | Owner | Rule |
|---|---|---|---|
| Raw | `inbox/`, `journal/` | The owner writes, Claude moves | Verbatim source. Never edited after capture. |
| Knowledge | `areas/`, `projects/`, `people/`, `ideas/`, `resources/` | Claude | Structured, deduplicated. Each fact has exactly one home. |
| Derived | `INDEX.md`, `views/` | `mindvault build` and the view skills | Generated. Never edited by hand. Never a source. |
| Local config | `CLAUDE.md`, `.mindvault.json` | The owner, with Claude | Owner preferences. |
| Archive | `archive/` | Claude | Inactive knowledge, same layout as the knowledge layer. |

Rules, skills, templates and tools are not in the vault: they come from the plugin.

The raw layer is not duplication. It is the original source that knowledge notes are compiled from, like an inbox of receipts behind a ledger. "No duplicates" applies within the knowledge layer.

## Layout

```
<vault>/
├── .mindvault.json        owner, timezone, language, plugin_version
├── CLAUDE.md              local preferences only
├── INDEX.md               derived: map of every knowledge note, read first
├── README.md              short human intro
├── inbox/                 raw dumps waiting to be processed (one file per dump)
├── journal/YYYY/MM/       processed dumps, verbatim, with routing metadata
├── areas/                 ongoing responsibilities with no end date
├── projects/              finite efforts with a clear "done" state
├── people/                one note per person (or role, until the name is known)
├── ideas/                 uncommitted ideas: someday or maybe, explorations
├── resources/             stable reference knowledge on a topic
├── views/                 derived: tasks, waiting, today, inbox, week, roadmap, diagram.html
└── archive/               finished or dropped notes, mirroring the folders above
```

Keep nesting shallow, at most two levels below a top-level folder. Deep paths cost tokens and hide things.

### File naming

- Lowercase kebab-case English slugs: `camper-van-repairs.md`, `kitchen-layout.md`.
- Dumps are named `YYYY-MM-DD-HHMM.md` (24h, in the owner's `timezone` from `.mindvault.json`; `mindvault capture` names them for you).
- Links are path-style without the extension: `[[projects/camper-van-repairs]]`, `[[people/plumber]]`.

### When a note grows

A note starts as a single file: `projects/x.md`. If it grows past about 150 lines, or needs sub-notes (a big decision, a spec, research), create a sibling folder `projects/x/` for the sub-notes and **keep the main file at `projects/x.md`**. Links never break. Sub-notes take their own `type` (for example `decision`) and a `parent: "[[projects/x]]"` field.

## Note types

Every knowledge note declares what it **is** with `type`. Type decides location, allowed status values, and required fields.

| type | Location | What it is | status values | Extra required fields |
|---|---|---|---|---|
| `area` | `areas/` | Ongoing responsibility: work, home, health, a vehicle, ventures, life roadmap | `active`, `dormant` | none |
| `project` | `projects/` | Effort with a done state: "camper van repairs", "home renovation" | `active`, `waiting`, `paused`, `done`, `dropped` | `area`, `priority` |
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
title: Camper van repairs          # human title, English
summary: One line on what this is and why it exists.
status: active
priority: high | medium | low      # projects (required), areas (optional)
area: "[[areas/camper-van]]"       # projects: the area they serve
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
- [x] Measure the van interior ✅ 2026-12-03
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
- **Schema change** (new type, field, folder or rule): it belongs in the plugin, not in one vault. Change `reference/schema.md`, `templates/` and `tools/lint.py` in the plugin repo together, bump the plugin `version`, and add a line to "Structure changelog". A vault-only convention goes in that vault's `CLAUDE.md`.

## Skills

Skills run as `/<skill>` (for example `/mindump`) or `/mindvault:<skill>` when another plugin uses the same name. Claude also picks them up from plain requests.

- `init`: create a new vault, or adopt an existing one.
- `mindvault`: show what the plugin can do (`/mindvault`).
- `dump` (alias `mindump`; alone it shows the menu): capture a thought verbatim in `inbox/`, then always run `process-dump`. Only on explicit request (`/mindvault:dump`, "te lo dicto", "mi vault"); ordinary conversation is never saved.
- `process-dump`: file every dump waiting in `inbox/` into the knowledge layer. Called by `dump`; rarely called by hand.
- `today`: write `views/today.md` with at most 3 priorities.
- `inbox`: write `views/inbox.md` with every open task ranked in tiers.
- `roadmap`: big-picture direction per area, written to `views/roadmap.md`. Direction lives in `areas/life-roadmap` and a `**Direction:**` line in each area's `## Context`.
- `iterate`: go deeper on one initiative through rounds of questions.
- `diagram`: build `views/diagram.html`, an interactive map from areas down to tasks.
- `review`: weekly review and vault health.

## Style

- Plain, direct English. No filler.
- When something clearly worries the owner, do not reduce it to a task. Record it, then look for the smallest concrete step that would reduce it.
- Ask before deleting a note or rewriting one wholesale. Archiving is always allowed.

## Structure changelog

- 2026-12-05: plugin v0.1.3. Short alias `/mindump` (replaces `mind-dump`) and `/mindvault` menu; `dump` or `mindump` with no text shows the menu.
- 2026-12-05: plugin v0.1.1. Skills trigger only on explicit vault requests; `dump` never saves ordinary conversation.
- 2026-12-03: plugin v0.1.0. Schema v1 moved out of the vault into the mindvault plugin. Vaults are content-only with `.mindvault.json`; tools run as `mindvault <command>`. Skills: init, dump (always followed by process-dump), process-dump, today, inbox, roadmap, iterate, diagram, review. Areas carry a `**Direction:**` line.
- 2026-12-03: v1. Layers (raw, knowledge, derived, system, archive); typed notes; PARA folders plus `people/` and `ideas/`; derived `views/`.
