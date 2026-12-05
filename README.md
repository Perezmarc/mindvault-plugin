# Mindvault

A Claude Code plugin for keeping a second brain in a private Git repo of Markdown notes. Dump thoughts in any language, however messy. Claude files every piece into typed, deduplicated notes (areas, projects, people, ideas, resources), and keeps your tasks, daily priorities, roadmap and an interactive mind map current.

The plugin holds the framework: rules, skills, templates and tools. Each vault is a separate **private** repo with only your content, so framework updates reach every vault without merges.

> **Two ways to use Mindvault.** This plugin is one. The other is [mindvault-framework](https://github.com/Perezmarc/mindvault-framework): the same skills and structure kept as a Git upstream that each vault syncs from. Use the plugin if you work in Claude Code (CLI, desktop, Cowork) and want updates with no merges; use the framework if you want the skills inside the vault repo itself, for example to use them where plugins are not available. Both share the same note types and folder layout, so a vault can move between them.

## Install

In Claude Code (CLI, desktop or Cowork):

```
/plugin marketplace add Perezmarc/mindvault-plugin
/plugin install mindvault@mindvault
```

Turn on auto-update for the `mindvault` marketplace under **Marketplaces** in `/plugin`, or update by hand with `/plugin marketplace update mindvault`.

## Create a vault

Open an empty folder (or a new private repo) in Claude Code and say "set up my vault", or run `/init`. It asks your name, timezone and reply language, then creates:

```
.mindvault.json   owner, timezone, language, plugin version
CLAUDE.md         local preferences only
inbox/ journal/   raw dumps, verbatim
areas/ projects/ people/ ideas/ resources/   the knowledge layer
views/ INDEX.md   generated
archive/
```

## Use it

Commands work short (`/mindump`, `/today`), or with the plugin prefix (`/mindvault:today`) when another plugin uses the same name. `/mindvault`, or `/mindump` with no text, shows the menu. **Nothing is saved** unless you use a command or clearly say you are dictating to your vault ("te lo dicto", "mi vault", "mi mind vault"). Ordinary conversation is never captured.

Every skill that changes the vault ends with `mindvault lint`, `mindvault build`, a commit and a push.

## Skills

| Command | Also triggered by | What it does | Writes |
|---|---|---|---|
| `/mindvault` | "qué puedo hacer con mindvault" | Shows the menu of commands, and how many dumps are waiting. Changes nothing. | nothing |
| `/dump <text>` | "te lo dicto: …", "mi vault: …", "dump: …" | Saves your text **verbatim** (any language, typos kept) as `inbox/YYYY-MM-DD-HHMM.md`, pushes, then **always** runs `process-dump`. With no text it shows the menu. | `inbox/`, then notes |
| `/mindump <text>` | "mindump", "mind dump: …" | Short alias of `dump`; identical behaviour. | same as `dump` |
| `/process-dump` | "procesa el inbox del vault" | Files every waiting dump: untangles themes, translates to English, searches before writing, updates existing notes or creates projects, ideas, people and decision notes. Unclear pieces stay in `inbox/` with questions. Normally run by `dump`, not by hand. | knowledge notes, `journal/` |
| `/today` | "qué hago hoy según mi vault" | Picks at most 3 priorities (due, unblocking, removes a worry, high-priority project). | `views/today.md` |
| `/inbox` | "mis tareas del vault", "backlog" | Ranks every open task in tiers: Now, Next, Later, Waiting on others, Needs attention. | `views/inbox.md` |
| `/roadmap` | "hacia dónde voy", "big picture" | Vision and direction per area, what moves each one, and drift, gaps and overload. Direction itself lives in `areas/life-roadmap` and each area's `**Direction:**` line. | `views/roadmap.md` |
| `/iterate <topic>` | "vamos a definir X en el vault" | Rounds of at most 3 questions on one project, idea, area or decision; writes the answers into the note after every round. | that note, `journal/` |
| `/diagram` | "enséñame el mapa" | Builds an interactive, offline mind map from areas down to single tasks, and shares it. | `views/diagram.html` |
| `/review` | "revisión semanal", "revisa el vault" | Weekly review: ticks finished work, archives done projects, merges duplicates, flags stale notes and old ideas. | notes, `archive/`, `views/week.md` |
| `/init [folder]` | "crea mi vault" | Creates a content-only vault (asks name, timezone, language), or converts an old mindvault repo. | new vault |

## How it works

- **Skills** live in `skills/`. Each is a procedure; the shared rules are in `reference/schema.md`.
- **Tools**: the plugin puts a `mindvault` command on the PATH (`bin/mindvault` → `tools/mindvault.py`, Python 3.9+, no dependencies): `init`, `capture`, `close`, `template`, `lint`, `build`, `diagram`, `status`.
- **SessionStart hook** (`hooks/hooks.json` → `scripts/session_start.py`): inside a vault it pulls the repo, warns if the installed plugin is older than the one that last wrote the vault, and tells Claude where the rules are and how many dumps are waiting. Outside a vault it does nothing.
- **Templates** for each note type are in `templates/`; `templates/vault/` seeds a new vault.

## Develop

```
claude plugin validate .
claude --plugin-dir . # try it locally in a vault folder
```

Bump `version` in `.claude-plugin/plugin.json` on every release: installed copies only update when it changes. A schema change touches `reference/schema.md`, `templates/` and `tools/lint.py` together, plus a line in the schema's "Structure changelog".

## Limits

Plugins run in Claude Code (CLI, desktop, Cowork). In plain claude.ai chat or the mobile app there are no plugins: there, upload the skills by hand or use a Claude Code session from your phone.
