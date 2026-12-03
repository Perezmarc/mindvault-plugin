# {{owner}}'s mind vault

This repo is a **mindvault vault**: content only. The rules, skills, templates and tools come from the `mindvault` Claude Code plugin.

- If the plugin is not installed: `/plugin marketplace add Perezmarc/mindvault-plugin`, then `/plugin install mindvault@mindvault`.
- Rules: the plugin's `reference/schema.md`. The SessionStart hook gives its path; `mindvault schema` prints it. Read it before changing any note.
- Owner settings (name, timezone, language): `.mindvault.json`.
- After any change: `mindvault lint`, `mindvault build`, commit, push. Never force-push.

## Local preferences

Anything here overrides the plugin's schema for this vault only. Keep it short.

- (none yet)
