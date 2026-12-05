# Mindvault

A Claude Code plugin for keeping a second brain in a private Git repo of Markdown notes. Dump thoughts in any language, however messy. Claude files every piece into typed, deduplicated notes (areas, projects, people, ideas, resources), and keeps your tasks, daily priorities, roadmap and an interactive mind map current.

The plugin holds the framework: rules, skills, templates and tools. Each vault is a separate **private** repo with only your content, so framework updates reach every vault without merges.

## Install

In Claude Code (CLI, desktop or Cowork):

```
/plugin marketplace add Perezmarc/mindvault-plugin
/plugin install mindvault@mindvault
```

Turn on auto-update for the `mindvault` marketplace under **Marketplaces** in `/plugin`, or update by hand with `/plugin marketplace update mindvault`.

## Create a vault

Open an empty folder (or a new private repo) in Claude Code and say "set up my vault", or run `/mindvault:init`. It asks your name, timezone and reply language, then creates:

```
.mindvault.json   owner, timezone, language, plugin version
CLAUDE.md         local preferences only
inbox/ journal/   raw dumps, verbatim
areas/ projects/ people/ ideas/ resources/   the knowledge layer
views/ INDEX.md   generated
archive/
```

## Use it

| Say | Skill | What happens |
|---|---|---|
| "dump: …", "mind dump: …" | `dump` (alias `/mindvault:mind-dump`) | Saves the text verbatim in `inbox/`, pushes, then always runs `process-dump` |
| (automatic) | `process-dump` | Files every dump in `inbox/` into the right notes, no duplicates |
| "what should I do today" | `today` | At most 3 priorities in `views/today.md` |
| "my tasks", "backlog" | `inbox` | Every open task ranked in tiers in `views/inbox.md` |
| "big picture", "where am I going" | `roadmap` | Direction per area and misalignment in `views/roadmap.md` |
| "let's define X" | `iterate` | Rounds of up to 3 questions that sharpen one initiative |
| "show me the map" | `diagram` | Interactive map in `views/diagram.html` |
| "weekly review" | `review` | Closes finished work, merges duplicates, flags stale notes |

Every skill ends with `mindvault lint`, `mindvault build`, a commit and a push.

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
