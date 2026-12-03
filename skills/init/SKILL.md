---
name: init
description: Use to set up a new mindvault vault (a private Git repo of Markdown notes that the mindvault plugin manages), or to convert an existing mindvault repo into a content-only vault ("set up my vault", "init mindvault", "create my second brain").
argument-hint: "[folder]"
---

# init: create or adopt a vault

A vault holds only content and two small files: `.mindvault.json` (owner settings) and a minimal `CLAUDE.md`. The rules, skills, templates and tools stay in the plugin, so they update with it. Read the schema first: `${CLAUDE_PLUGIN_ROOT}/reference/schema.md`.

## 1. Pick the folder

- Use the folder the owner named (`$ARGUMENTS`), or the current folder.
- If it already holds `.mindvault.json`, it is a vault: say so, run `mindvault status`, and stop unless the owner wants to change a setting.
- **Never put a vault inside the plugin's own repo.** The vault is private content; the plugin repo may become public.

## 2. Ask for the settings (one message, at most 3 questions)

1. The owner's name (shown in the map and the README).
2. Their timezone, as an IANA name such as `Europe/Madrid` (dump files are named in it). Guess from context and ask to confirm.
3. The language they want replies in.

## 3. Scaffold

```
mindvault init --owner "<name>" --timezone "<Area/City>" --language "<language>"
```

It creates the folders, `.mindvault.json`, `CLAUDE.md`, `README.md`, `.gitignore` and `areas/life-roadmap.md`, and never overwrites an existing file. Then:

```
mindvault lint
mindvault build
```

## 4. Adopt an old-style mindvault repo (only if it has `tools/`, `templates/` or `.claude/skills/`)

Those came from the time the framework lived inside each vault. The plugin replaces them.

1. Keep every note in `inbox/ journal/ areas/ projects/ people/ ideas/ resources/ archive/` untouched.
2. List what would go: `tools/`, `templates/`, the framework skills in `.claude/skills/`, and the old schema in `CLAUDE.md`. Ask the owner before removing anything. Move any rule that is specific to this owner into the `## Local preferences` section of the new `CLAUDE.md`.
3. After the owner says yes: `git rm -r` those paths, replace `CLAUDE.md` with `${CLAUDE_PLUGIN_ROOT}/templates/vault/CLAUDE.md` (fill in the owner's name and keep their local preferences), then run step 3.

## 5. Git

- No repo yet: `git init`, commit as `structure: init mindvault vault`. Suggest a **private** remote (for example a private GitHub repo named `<name>-vault`) and push only once the owner gives the remote; never create a public one.
- Existing repo: commit as `structure: adopt mindvault plugin` and push.

## 6. Reply (owner's language, short)

- Where the vault is, and that it is private.
- How to use it: "dump: ..." to save anything, "today", "inbox", "roadmap", "review", "diagram".
- On other devices: install the plugin once (`/plugin marketplace add Perezmarc/mindvault-plugin`, `/plugin install mindvault@mindvault`) and open the vault folder.
