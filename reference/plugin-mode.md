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

