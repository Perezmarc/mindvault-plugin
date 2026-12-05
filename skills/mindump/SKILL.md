---
name: mindump
description: Short alias of the mindvault dump skill. Use when the owner types /mindump or says "mindump" / "mind dump" to save something in their vault. With no text, shows what Mindvault can do. Never for ordinary conversation.
argument-hint: "[your thoughts]"
---

# mindump: short alias of dump

- **With text** (`/mindump comprar bombillas`): it is the same skill as `dump`. Read `${CLAUDE_PLUGIN_ROOT}/skills/dump/SKILL.md` and follow it exactly, with `$ARGUMENTS` as the text to save. Calling `mindump` is an explicit request to save, so step 0 of `dump` is already satisfied.
- **Without text** (`/mindump` alone): do not save anything. Read `${CLAUDE_PLUGIN_ROOT}/skills/mindvault/SKILL.md` and show the menu it describes.
