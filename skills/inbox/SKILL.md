---
name: inbox
description: Use when the owner explicitly asks for their mindvault task list ranked by priority ("inbox del vault", "my vault tasks", "backlog del vault"). Writes views/inbox.md with every open task in tiers, then pushes. Filing raw dumps is `process-dump`; picking today's 3 is `today`. Never writes to the vault from ordinary conversation.
---
<!-- Generated from mindvault-framework (70e1cb5) by scripts/sync_framework.py. Edit the skill in the framework, not here. -->

# inbox: every open task, ranked

`today` answers "what 3 things now". `inbox` answers "what is on my plate, in what order". It reads the same sources and uses the same scoring, but ranks the whole backlog instead of stopping at three. It never changes a task: project and area notes stay the single home (rules in the schema (`${CLAUDE_PLUGIN_ROOT}/reference/schema.md`)).

1. `git pull --rebase`, then `mindvault build` so `INDEX.md`, `views/tasks.md` and `views/waiting.md` are current.
2. Read `INDEX.md`. If it reports unprocessed dumps in `inbox/`, say so first and offer to run `process-dump`, which processes them; their tasks are not in the list until they are filed.
3. Read `views/tasks.md` and `views/waiting.md`. Open a project or area note only when you need context to rank (a concern, an open decision, `### Concerns`).
4. Score every open task with the order in `today` step 3 (due or overdue, unblocks others, removes a worry, high-priority project). Break ties by note priority, then by the order tasks appear in their note.
5. Put each task in one tier:
   - **Now:** overdue, due within 7 days, or blocking someone else. At most 5.
   - **Next:** the next step of an active project or area. At most 10.
   - **Later:** everything else still open.
   - **Waiting on others:** every `#waiting` task, oldest first, with who.
   Flag, without fixing, any task that is vague (no clear physical action) and any active project with no open task.
6. Write `views/inbox.md`:

```markdown
---
type: view
generated: YYYY-MM-DD
---
# Inbox, YYYY-MM-DD

## Now
1. <task> ([[projects/x]]) 📅 YYYY-MM-DD

## Next
1. <task> ([[projects/x]])

## Later
- <task> ([[areas/x]])

## Waiting on others
- <who>: <what> ([[projects/x]])

## Needs attention
- <vague task, or project with no next step> ([[projects/x]])
```

7. Copy task text as written; `inbox.md` only points at notes. Omit empty sections.
8. `git add -A && git commit -m "inbox: YYYY-MM-DD" && git push`. If rejected: `git pull --rebase`, retry; never `--force`.
9. Reply to the owner in their language: the Now tier, the count per tier, and the "Needs attention" items as at most 3 short questions. Nothing else.
