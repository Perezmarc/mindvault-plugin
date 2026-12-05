---
name: iterate
description: Use when the owner explicitly asks go deeper on one initiative that lives in their mindvault and save the answers there ("iterate X", "vamos a definir X en el vault"). Asks a few sharp questions per round, writes the answers into the note, then pushes. Never writes to the vault from ordinary conversation.
---

# iterate: sharpen one initiative through questions

The rules live in the schema (note types, body layout, single-home rules, evolving the structure). This skill is the procedure. One run works on **one** note.

## 1. Sync and pick the target

- Work from the vault root (the folder with `.mindvault.json`). If the SessionStart hook did not report a pull, `git pull --rebase`. Read `INDEX.md`.
- Find the note the owner means (project, idea, area or `decision` sub-note). If two notes fit, ask which one. If none exists, create it from `mindvault template <type>` with the placement rules in the schema (a committed outcome is a project, an uncommitted one is an idea).
- Open that note, plus the people and sub-notes it links to. Nothing else.

## 2. Find the gaps

List what is missing, vague or contradictory, in this order. Skip anything already clear.

| Gap | Ask about |
|---|---|
| Purpose | Why this matters now; what happens if it is never done. |
| Done when | The observable state that means it is finished (projects). |
| Scope | What is in, what is explicitly out. |
| Constraints | Budget, deadline, time per week, tools, dependencies. |
| People | Who is involved, who decides, who the owner is waiting on. |
| Open decisions | The options, what is missing to decide, the deadline. |
| Concerns | What worries the owner about it; the smallest step that reduces it. |
| Next action | The one concrete physical action that moves it today. |

For an **idea**: problem, who has it, smallest test, and whether the owner commits. For an **area**: the standard to maintain, and what is not working.

## 3. Ask, one round at a time

- **At most 3 questions per round**, numbered, in the owner's language, highest-value gap first.
- Make each answerable in one line: offer concrete options (A / B / other) when you can, and say why you ask when it is not obvious.
- Never answer for the owner. "I don't know" is a valid answer: record it as a task or an open decision.
- Push back once on vague answers ("soon", "better") with a sharper follow-up.

## 4. Write the answers in after every round

So nothing is lost if the owner stops halfway:

1. Save the round verbatim, questions above the answers, with `mindvault capture --journal` (it writes a processed dump to `journal/YYYY/MM/`). Then add `routed_to: ["[[<note>]]"]` to its frontmatter.
2. Update the note in place, following the body layout in the schema: purpose and **Done when** go to `## Context`; actions to `### Tasks`; waiting-on to `### Waiting on` with a `[[people/x]]` link; choices to `### Open decisions`; worries to `### Concerns`.
3. Facts about people go to `people/`, other topics to their own note; link, never copy. Search first, as in `process-dump`.
4. A decision the owner takes: log it with date and reason, remove it from `Open decisions`, update the tasks it unblocks. A decision that needs more than about 10 lines becomes a `decision` sub-note (`mindvault template decision`).
5. Set `next_action` and `updated`; add one `## Log` line: `YYYY-MM-DD: Iterated: <what got clearer>.`
6. Check, build, push:

```
mindvault lint             # fix every ERROR before continuing
mindvault build
git add -A
git commit -m "edit: iterate <note slug>, round N"
git push                     # if rejected: git pull --rebase, retry; never --force
```

## 5. Loop or stop

Stop when the owner says so, when the gaps table is covered, or after 5 rounds (offer to continue later). If an idea now has a clear commitment, ask the owner before promoting it to a project ("Idea to project" in the schema).

## 6. Reply to the owner (owner's language, short)

- Each round: the next questions only, with one line on what was saved.
- At the end: what is now defined (done when, scope, next action), what is still open, and the single next action.

Do not recap the procedure.
