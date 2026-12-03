---
name: dump
description: Use when the owner drops thoughts, tasks, ideas, worries or decisions into their mindvault, in any language and however messy ("dump", "note this", "save this", "apunta esto", a long voice transcript). Saves the text verbatim to inbox/, pushes, then always runs process-dump to file it.
argument-hint: "[your thoughts]"
---

# dump: capture first, then file it

`dump` is the one skill the owner normally calls. It saves the raw text first, so nothing is lost even if the session dies, and then **always** runs `process-dump` to file it in the right notes. The rules are in the schema: `${CLAUDE_PLUGIN_ROOT}/reference/schema.md`.

## 1. Be in the vault

Work from the vault root (the folder with `.mindvault.json`). If the current folder is not a vault, find the owner's vault repo, clone it and `cd` into it; if there is none, offer the `init` skill. If the SessionStart hook did not report a pull, run `git pull --rebase`.

Do not read `INDEX.md` or any note yet: capture needs no context.

## 2. Capture verbatim

Take the owner's text exactly as written: same language, wording, typos and line breaks. Strip only the trigger word itself ("dump:", "apunta esto:"). Several unrelated thoughts in one message stay in one file.

```
mindvault capture <<'MINDVAULT_EOF'
<the owner's text, verbatim>
MINDVAULT_EOF
```

It prints the new path, `inbox/YYYY-MM-DD-HHMM.md`, named in the owner's timezone. Never edit an existing dump, and never translate, summarise or tag the raw text.

If `$ARGUMENTS` is empty and the message has no text to save, skip to step 4: the owner wants the inbox processed.

## 3. Save it

```
mindvault lint      # fix every ERROR in the new file
git add -A && git commit -m "dump: <3-6 word gist in English>" && git push
```

If the push is rejected: `git pull --rebase`, retry; never `--force`. If it still fails, tell the owner plainly that the dump is only saved locally, then go on.

## 4. Process it

Run the `process-dump` skill now (`/mindvault:process-dump`), on every dump in `inbox/` including this one. Do not ask first: processing always follows a dump. The only exception is when the owner says "just save it" or "later": then stop here and reply in one line with the file name and how many dumps are waiting.

## 5. Reply

One reply, in the owner's language, for the whole run: the reply `process-dump` describes. Do not report the capture step separately.
