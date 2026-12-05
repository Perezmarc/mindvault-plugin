---
name: mindvault
description: Shows what Mindvault can do and the short commands to use it. Use when the owner types /mindvault, or asks what Mindvault or their vault can do ("qué puedo hacer con mindvault", "ayuda del vault").
---

# mindvault: what you can do

Show this menu in the owner's language, short, as a list. Do not save or change anything.

1. Run `mindvault status`. If the current folder is not a vault, say so and put `/init` first in the menu. If the inbox has dumps waiting, say how many on the first line and offer `/process-dump`.
2. Show the commands. Each also works as `/mindvault:<name>`, and as a plain phrase:

| Command | Plain phrase | What it does |
|---|---|---|
| `/mindump <text>` or `/dump <text>` | "te lo dicto: ...", "mind dump: ..." | Saves the text as said, then files it in the right notes |
| `/today` | "qué hago hoy según mi vault" | Your 3 priorities for today |
| `/inbox` | "mis tareas del vault" | Every open task, ranked |
| `/roadmap` | "hacia dónde voy" | Big picture and direction per area |
| `/iterate <topic>` | "vamos a definir X en el vault" | Questions that sharpen one project or idea |
| `/mindmap` | "enséñame el mindmap" | Interactive map of your mind |
| `/review` | "revisión semanal" | Weekly clean-up: close, merge, flag stale notes |
| `/process-dump` | "procesa el inbox del vault" | Files dumps still waiting (dump does this for you) |
| `/init` | "crea mi vault" | Set up a new vault |

3. List only skills this plugin actually has (check `${CLAUDE_PLUGIN_ROOT}/skills/`): drop rows for missing ones and add a row for any other skill there, from its description.
4. End with one line: nothing is saved unless the owner uses one of these.
