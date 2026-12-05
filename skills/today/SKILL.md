---
name: today
description: Use when the owner explicitly asks what to do today from their mindvault ("today", "qué hago hoy según mi vault", "my vault priorities"). Writes views/today.md with at most 3 priorities, then pushes. Never writes to the vault from ordinary conversation.
---
<!-- Generated from mindvault-framework (70e1cb5) by scripts/sync_framework.py. Edit the skill in the framework, not here. -->

# today: at most three priorities

1. `git pull --rebase`, then `mindvault build` so `views/tasks.md` and `views/waiting.md` are current.
2. Read `INDEX.md`, `views/tasks.md` and `views/waiting.md`. Open a project or area note only when you need context to choose.
3. Pick **at most 3** priorities, scoring in this order:
   1. Due today or overdue (`📅`).
   2. Unblocks other things or other people (a call, a booking, a reply).
   3. Short and removes a recurring worry (`### Concerns`).
   4. Advances a `priority: high` project.
4. Write `views/today.md`:

```markdown
---
type: view
generated: YYYY-MM-DD
---
# Today, YYYY-MM-DD

## Top 3
1. <task> ([[projects/x]])
2. ...
3. ...

## If there is time
- (at most 3 items)

## Waiting on others
- <who>: <what> ([[projects/x]])
```

5. Do not change task text in project notes; `today.md` only points at them.
6. `git add -A && git commit -m "today: YYYY-MM-DD" && git push`.
7. Reply to the owner in their language with the three priorities and nothing else.
