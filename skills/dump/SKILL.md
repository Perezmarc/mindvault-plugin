---
name: dump
description: Saves text to the owner's mindvault ONLY when they explicitly ask for it: they invoke the dump skill (/dump), or they say they are dictating to or saving in their vault ("te lo dicto", "te dicto", "para mi vault", "mi mind vault", "guárdalo en el vault", "dump:"). Never use it for ordinary conversation, questions or requests, even when they contain tasks or ideas. Saves the text verbatim to inbox/, pushes, then always runs process-dump to file it.
---
<!-- Generated from mindvault-framework (e7c4456) by scripts/sync_framework.py. Edit the skill in the framework, not here. -->

# dump: capture first, then always process

`dump` has two parts and always runs both: capture the raw text safely, then hand over to `process-dump`, which structures it. Capture comes first and is pushed on its own, so a thought is never lost if processing fails. The rules for the raw layer live in the schema (`${CLAUDE_PLUGIN_ROOT}/reference/schema.md`) ("Layers", "File naming"). Follow every step.

## 0. Only when asked

Run this skill only when the owner clearly wants something saved in their vault: they invoked `dump`, or they said they are dictating to it or saving to it ("te lo dicto", "te dicto que...", "apúntalo en mi vault", "mi mind vault", "dump: ..."). Voice transcripts may write "vault" as "volt" or "bolt": treat those the same.

Everything else is ordinary conversation, even if it mentions tasks, ideas or worries: answer it and save nothing. If it is unclear whether the owner wants it saved, ask once ("¿Lo guardo en tu vault?", in their language) and save only on a yes.

## Steps

1. `git pull --rebase`. If the repo is not cloned in this session yet, attach the vault repository (see `VAULT.md`) and clone it first.
2. Take the owner's text exactly as they wrote it: same language, wording, typos and line breaks. Strip only the trigger word itself ("dump:", "apunta esto:"). If the message holds several unrelated thoughts, keep them in one file; `process-dump` splits them.
3. Write `inbox/YYYY-MM-DD-HHMM.md` (owner's time zone from `VAULT.md`; add `-2`, `-3` if the name exists) from `${CLAUDE_PLUGIN_ROOT}/templates/dump.md`:

```markdown
---
type: dump
captured: YYYY-MM-DDTHH:MM
status: new
---
<the owner's text, verbatim>
```

4. Do not translate, summarise or touch any other file in this step. Never edit an existing dump's text.
5. `mindvault lint` (fix every ERROR in the new file), then `mindvault build`.
6. `git add -A && git commit -m "dump: capture <3-6 word gist in English>" && git push`. If rejected: `git pull --rebase`, retry; never `--force`. If the push fails, tell the owner plainly and stop.
7. **Always** run the `process-dump` procedure (`${CLAUDE_PLUGIN_ROOT}/skills/process-dump/SKILL.md`) right away. It files this dump and any other `status: new` file left in `inbox/`. Do not ask the owner first.
8. Reply once, at the end, with `process-dump`'s reply. Do not send a separate "captured" message unless processing fails; then say the dump is safe in `inbox/` and what failed.
