---
name: iterate
description: Use when the owner explicitly asks to go deeper on one initiative that lives in their mindvault and save the answers there ("iterate X", "vamos a definir X en el vault"). Starts by agreeing the goal of the iteration, asks a few sharp questions per round, writes the answers into the note, then pushes. Never writes to the vault from ordinary conversation.
---
<!-- Generated from mindvault-framework (e7c4456) by scripts/sync_framework.py. Edit the skill in the framework, not here. -->

# iterate: sharpen one initiative through questions

The rules live in the schema (`${CLAUDE_PLUGIN_ROOT}/reference/schema.md`) (note types, body layout, single-home rules, evolving the structure). This skill is the procedure. One run works on **one** note.

## 1. Sync and pick the target

- `git pull --rebase`. Read `INDEX.md`.
- Find the note the owner means (project, idea, area or `decision` sub-note). If two notes fit, ask which one. If none exists, create it from `${CLAUDE_PLUGIN_ROOT}/templates/<type>.md` with the placement rules in the schema (`${CLAUDE_PLUGIN_ROOT}/reference/schema.md`) (a committed outcome is a project, an uncommitted one is an idea).
- Open that note, plus the people and sub-notes it links to. Nothing else.

## 2. Set the goal of the iteration (always the first question)

Every run iterates toward one goal. Ask it first, alone, with these options:

1. **Launch the project**: get it from idea or plan to started (done when, scope, first milestone, first actions).
2. **Define or unblock next steps**: turn a vague or stuck note into concrete tasks and a clear next action.
3. **Clean up predefined solutions**: challenge the solutions already assumed in the note; keep, change or drop each one.
4. **Other**: the owner writes the goal in their own words.

Write the goal in one line, and use it to choose the gaps in step 3 and to know when to stop. Do not ask about gaps that do not serve it.

## 3. Find the gaps for that goal

List what is missing, vague or contradictory, in this order. Skip anything already clear or unrelated to the goal.

| Gap | Ask about |
|---|---|
| Purpose | Why this matters now; what happens if it is never done. |
| Done when | The observable state that means it is finished (projects). |
| Scope | What is in, what is explicitly out. |
| Constraints | Budget, deadline, time per week, tools, dependencies. |
| People | Who is involved, who decides, who the owner is waiting on. |
| Open decisions | The options, what is missing to decide, the deadline. |
| Assumed solutions | Each solution already chosen: what problem it solves, whether a simpler one exists. |
| Concerns | What worries the owner about it; the smallest step that reduces it. |
| Next action | The one concrete physical action that moves it today. |

Focus per goal: **launch** leans on purpose, done when, scope and next action; **next steps** on open decisions, people and next action; **clean up** on assumed solutions and scope.

For an **idea**: problem, who has it, smallest test, and whether the owner commits. For an **area**: the standard to maintain, and what is not working.

## 4. Ask, one round at a time

- **At most 3 questions per round**, numbered, in the owner's language, highest-value gap first.
- Make each answerable in one line: offer concrete options (A / B / other) when you can, and say why you ask when it is not obvious.
- Never answer for the owner. "I don't know" is a valid answer: record it as a task or an open decision.
- Push back once on vague answers ("soon", "better") with a sharper follow-up.

## 5. Write the answers in after every round

So nothing is lost if the owner stops halfway:

1. Save the owner's answers verbatim as a dump: `journal/YYYY/MM/YYYY-MM-DD-HHMM.md` with `type: dump`, `captured`, `status: processed`, `routed_to: ["[[<note>]]"]`, the goal, and the questions above the answers.
2. Update the note in place, following the body layout in the schema (`${CLAUDE_PLUGIN_ROOT}/reference/schema.md`): purpose and **Done when** go to `## Context`; actions to `### Tasks`; waiting-on to `### Waiting on` with a `[[people/x]]` link; choices to `### Open decisions`; worries to `### Concerns`.
3. Facts about people go to `people/`, other topics to their own note; link, never copy. Search first, as in `dump`.
4. A decision the owner takes: log it with date and reason, remove it from `Open decisions`, update the tasks it unblocks. A decision that needs more than about 10 lines becomes a `decision` sub-note (`${CLAUDE_PLUGIN_ROOT}/templates/decision.md`).
5. Set `next_action` and `updated`; add one `## Log` line: `YYYY-MM-DD: Iterated (goal: <goal>): <what got clearer>.`
6. Check, build, push:

```
mindvault lint        # fix every ERROR before continuing
mindvault build
git add -A
git commit -m "edit: iterate <note slug>, round N"
git push                     # if rejected: git pull --rebase, retry; never --force
```

## 6. Loop or stop

Stop when the goal is reached, when the owner says so, or after 5 rounds (offer to continue later). If an idea now has a clear commitment, ask the owner before promoting it to a project ("Idea to project" in the schema (`${CLAUDE_PLUGIN_ROOT}/reference/schema.md`)).

## 7. Reply to the owner (their language, short)

- Each round: the next questions only, with one line on what was saved.
- At the end: whether the goal was reached, what is now defined, what is still open, and the single next action.

Do not recap the procedure.
