---
name: review
description: Use when the owner explicitly asks for a weekly review or a clean-up of their mindvault ("weekly review", "revisa el vault"). Closes finished work, merges duplicates, surfaces stale items, writes views/week.md. Never writes to the vault from ordinary conversation.
---
<!-- Generated from mindvault-framework (70e1cb5) by scripts/sync_framework.py. Edit the skill in the framework, not here. -->

# review: weekly review and vault health

1. `git pull --rebase`. Run `mindvault lint` and `mindvault build`.
2. **Inbox:** process anything left in `inbox/` with `process-dump`, or ask the questions it holds.
3. **Active projects and areas:** for each, check the next action is still right, tick finished tasks (`- [x] ... ✅ YYYY-MM-DD`), and move resolved decisions to `## Log`.
4. **Finish and archive:** projects with every task done become `status: done` and move to `archive/projects/`. Update links.
5. **Stale:** list active notes not updated in 14+ days and every project with an empty `next_action`. Ask the owner whether each is still alive. Do not archive without their answer.
6. **Duplicates and drift:** merge notes that cover the same thing, fix broken links, and make sure every fact has one home (rules in the schema (`${CLAUDE_PLUGIN_ROOT}/reference/schema.md`)).
7. **Ideas:** list `seed` ideas older than 30 days and ask the owner: promote, keep, or drop.
8. Write `views/week.md`: the 3 outcomes that matter most this week, open decisions blocking progress, waiting-on items older than 7 days, and what was archived.
9. `git add -A && git commit -m "review: week of YYYY-MM-DD" && git push`.
10. Reply to the owner in their language: the 3 outcomes, the open questions, and what you archived or merged.
