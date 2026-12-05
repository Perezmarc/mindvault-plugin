# Mindvault

A Claude Code plugin for keeping a second brain in a private Git repo of Markdown notes. Dump thoughts in any language, however messy. Claude files every piece into typed, deduplicated notes (areas, projects, people, ideas, resources), and keeps your tasks, daily priorities, roadmap and an interactive mind map current.

**The plugin packages [mindvault-framework](https://github.com/Perezmarc/mindvault-framework).** The framework is the single source of the rules, skills, templates and tools; this repo copies them automatically and adds only what a plugin needs (install, `init`, short aliases, the `mindvault` command and a session hook). Each vault is a separate **private** repo with only your notes and `VAULT.md`, so updates reach every vault without merges.

> **Two ways to use Mindvault.** This plugin is one. The other is [mindvault-framework](https://github.com/Perezmarc/mindvault-framework): the source of everything here, used directly as a Git upstream that each vault syncs from. Use the plugin if you work in Claude Code (CLI, desktop, Cowork) and want updates with no merges; use the framework if you want the skills inside the vault repo itself, for example to use them where plugins are not available. Both use the same notes, layout and `VAULT.md`, so a vault can move between them (see `/init`).

## Recommended setup

One private GitHub repo holds your notes. A Claude project is connected to it, so you can dump and ask from any device, phone included, with the plugin always loaded.

1. **Create a repo on GitHub.** An empty **private** repository, for example `you/mindvault-you` (no README, no license). Your notes never go in a public repo.
2. **Create the vault in it.** On your computer, install the plugin in Claude Code (CLI, desktop or Cowork):

   ```
   /plugin marketplace add Perezmarc/mindvault-plugin
   /plugin install mindvault@mindvault
   ```

   Clone the empty repo, open the folder in Claude Code and run `/init` (or say "set up my vault"). It asks your name, time zone and reply language, creates the vault and pushes it. See [What `/init` creates](#what-init-creates).
3. **Create a project in Claude** for your vault, for example "Mind".
4. **Connect the project to your repo:** in the project's settings, add the vault repository. Every session the project starts works on a clone of it.

### On your phone

Nothing to install on the phone. The Claude mobile app cannot install plugins, so the vault declares the plugin itself: `/init` writes `.claude/settings.json` with

```json
{
  "extraKnownMarketplaces": {
    "mindvault": { "source": { "source": "github", "repo": "Perezmarc/mindvault-plugin" } }
  },
  "enabledPlugins": { "mindvault@mindvault": true }
}
```

Claude Code sessions that run in the cloud read this file and install the plugin before they start. So open your project in the Claude app and write "te lo dicto: …" or `/mindump …`: the session clones the vault, loads the plugin, files the dump and pushes. Keep the file committed; if your vault predates it, copy it from [`templates/vault/claude-settings.json`](templates/vault/claude-settings.json) to `.claude/settings.json` and push.

Alternatively, use Remote Control from the phone to drive a Claude Code session on your computer, where the plugin is already installed. That needs the computer on.

### Updates

Turn on auto-update for the `mindvault` marketplace under **Marketplaces** in `/plugin`, or update by hand with `/plugin marketplace update mindvault`. Cloud sessions always install the current version.

## What `/init` creates

Open an empty folder (or a new private repo) in Claude Code and run `/init`. It asks your name, time zone and reply language, then creates:

```
VAULT.md          owner, language, time zone, vault-only rules (same as the framework)
CLAUDE.md         a pointer to the plugin
.claude/settings.json   declares the plugin, so cloud and phone sessions load it
.mindvault/       plugin.lock: plugin version that last wrote the vault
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
| `/mindmap` | "enséñame el mindmap" | Builds an interactive, offline mind map from areas down to single tasks, and shares it. | an HTML map in `views/` |
| `/review` | "revisión semanal", "revisa el vault" | Weekly review: ticks finished work, archives done projects, merges duplicates, flags stale notes and old ideas. | notes, `archive/`, `views/week.md` |
| `/init [folder]` | "crea mi vault" | Creates a content-only vault (asks name, timezone, language), or converts an old mindvault repo. | new vault |

## How it works

| Part | Source | Where |
|---|---|---|
| Rules | framework `CLAUDE.md` | `reference/schema.md`, after a short "Plugin mode" section that maps framework paths to the plugin |
| Skills `dump`, `process-dump`, `today`, `inbox`, `roadmap`, `iterate`, `mindmap`, `review` | framework `.claude/skills/` | `skills/` (generated: do not edit) |
| Templates | framework `templates/` | `templates/` |
| Tools `lint`, `build`, `mindmap` (+ `--serve`) | framework `tools/` | `tools/`, run as `mindvault <tool>` |
| Skills `init`, `mindump`, `mindvault` | plugin | `skills/` |
| `mindvault` command | plugin | `bin/mindvault` → `tools/mindvault.py` (Python 3.9+, no dependencies) |
| SessionStart hook | plugin | `hooks/hooks.json` → `scripts/session_start.py`: inside a vault it pulls the repo, warns if the plugin is outdated, and tells Claude where the rules are and how many dumps are waiting. Outside a vault it does nothing. |

### Sync from the framework

`scripts/sync_framework.py` copies the framework into the plugin, rewrites paths for plugin mode (`python3 tools/lint.py` becomes `mindvault lint`, `templates/x.md` becomes the plugin's copy, and so on), records the framework commit in `framework.lock`, and bumps the patch version so installed copies update.

The [Sync from mindvault-framework](.github/workflows/sync-framework.yml) workflow runs it every hour and on demand (Actions → Run workflow), runs `scripts/smoke_test.py`, and pushes the result. So: **change a skill in the framework, and the plugin follows within the hour.** To make it immediate, the framework can send a `repository_dispatch` event of type `framework-updated` to this repo.

Never edit the generated files here: the next sync overwrites them. If the framework changes in a way the plugin cannot adapt (for example a renamed tool), the sync fails loudly and nothing is pushed.

## Develop

```
python3 scripts/sync_framework.py --source ../mindvault-framework   # sync from a local clone
python3 scripts/sync_framework.py --check                            # is the plugin in sync?
python3 scripts/smoke_test.py
claude plugin validate .
claude --plugin-dir .                                                # try it in a vault folder
```

Plugin-only changes (aliases, `init`, the hook, the `mindvault` command) are made here; bump `version` in `.claude-plugin/plugin.json` by hand for those.

## Limits

Plugins run in Claude Code (CLI, desktop, Cowork, and cloud sessions). Plain claude.ai chat has no plugins: there, upload the skills by hand, or use a project connected to the vault as in [On your phone](#on-your-phone).

## License

MIT. See [LICENSE](LICENSE).
