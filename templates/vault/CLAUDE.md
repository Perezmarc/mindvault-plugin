# {{owner}}'s mind vault

This repo is a **mindvault vault** that uses the `mindvault` Claude Code plugin. It holds only notes and `VAULT.md`. The rules, skills, templates and tools come from the plugin, which packages [mindvault-framework](https://github.com/Perezmarc/mindvault-framework).

- If the plugin is not installed: `/plugin marketplace add Perezmarc/mindvault-plugin`, then `/plugin install mindvault@mindvault`.
- Rules: the plugin's `reference/schema.md` (`mindvault schema` prints its path). Read it before changing any note.
- Owner settings and vault-only rules: `VAULT.md`.
- After any change: `mindvault lint`, `mindvault build`, commit, push. Never force-push.
