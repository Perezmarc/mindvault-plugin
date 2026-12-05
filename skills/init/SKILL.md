---
name: init
description: Use to set up a new mindvault vault for the mindvault plugin, or to move an existing vault (a mindvault-framework vault or an old mindvault repo) onto the plugin ("set up my vault", "crea mi vault", "init mindvault").
argument-hint: "[folder]"
---

# init: create or adopt a vault

A plugin vault holds only notes plus `VAULT.md` (owner settings, same format as mindvault-framework) and a one-paragraph `CLAUDE.md` that points to the plugin. The rules, skills, templates and tools come from the plugin. Read `${CLAUDE_PLUGIN_ROOT}/reference/schema.md` first.

## 1. Pick the folder

- Use the folder the owner named (`$ARGUMENTS`), or the current folder.
- Already has `VAULT.md` and no `tools/` folder: it is already a plugin vault. Run `mindvault status` and stop, unless the owner wants to change a setting in `VAULT.md`.
- Has `tools/`, `templates/`, `.githooks/` or framework skills in `.claude/skills/`: it is a framework vault or an old mindvault repo. Go to step 4.
- **Never put a vault inside the plugin or framework repository.** Those may be public; a vault is private.

## 2. Ask for the settings (one message, at most 3 questions)

1. The owner's name.
2. Their time zone, as an IANA name such as `Europe/Madrid` (dump files are named in it). Guess from context and ask to confirm.
3. The language they want replies in.

## 3. Scaffold

```
mindvault init --owner "<name>" --timezone "<Area/City>" --language "<language>"
mindvault lint
mindvault build
```

`init` creates the folders, `VAULT.md`, `CLAUDE.md`, `README.md`, `.gitignore`, `.claude/settings.json` (declares the plugin, so cloud and phone sessions on the vault load it) and `areas/life-roadmap.md`, and never overwrites an existing file. Then go to step 5.

## 4. Move an existing vault onto the plugin

Notes stay exactly as they are; both setups use the same layout and note types. Only the framework copies go.

1. List what would be removed: `tools/`, `templates/`, `.githooks/`, `.mindvault/framework.txt`, `.mindvault/upstream.lock`, every `.claude/skills/<name>` that is not `my-*`, `.claude/settings.json` if it only holds the framework hook, and the framework `CLAUDE.md`. Also the `upstream` git remote and `core.hooksPath`. Ask the owner before removing anything.
2. If there is no `VAULT.md` (an old mindvault repo), create it with step 2's questions; move any owner-specific rule from the old `CLAUDE.md` into its `## Vault rules`.
3. After the owner says yes: `git rm -r` those paths, `git remote remove upstream`, `git config --unset core.hooksPath`, then copy `${CLAUDE_PLUGIN_ROOT}/templates/vault/CLAUDE.md` to `CLAUDE.md` (replace `{{owner}}`). Run `mindvault init` (it only adds what is missing), `mindvault lint`, `mindvault build`.
4. To go back to the framework later: in the vault, `git remote add upstream https://github.com/Perezmarc/mindvault-framework` and follow the framework README ("Create a vault"); `VAULT.md` and the notes carry over.

## 5. Git

- No repo yet: `git init`, commit as `structure: init mindvault vault`. Ask the owner for an empty **private** remote and push only once they give it; never create a public one.
- Existing repo: commit as `structure: move vault to the mindvault plugin` and push.

## 6. Reply (owner's language, short)

- Where the vault is, and that it is private.
- How to use it: `/mindump <text>` or "te lo dicto: ..." to save anything; `/mindvault` for the menu.
- On other computers: install the plugin once (`/plugin marketplace add Perezmarc/mindvault-plugin`, `/plugin install mindvault@mindvault`) and open the vault folder.
- On the phone: create a Claude project and connect it to the vault repo; `.claude/settings.json` loads the plugin in its sessions, with nothing to install.
