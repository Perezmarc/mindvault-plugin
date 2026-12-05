---
name: roadmap
description: Use when the owner explicitly asks for the big picture from their mindvault: vision, direction, where things are heading ("roadmap del vault", "hacia dónde vamos según mi vault"). Synthesizes direction per area into views/roadmap.md, flags misalignment, then pushes. Never writes to the vault from ordinary conversation.
---
<!-- Generated from mindvault-framework (70e1cb5) by scripts/sync_framework.py. Edit the skill in the framework, not here. -->

# roadmap: the big picture and where it is heading

The rules live in the schema (`${CLAUDE_PLUGIN_ROOT}/reference/schema.md`). This skill is the procedure. It answers "where is all of this going?", not "what do I do today" (`today`) or "is the vault tidy" (`review`).

**Where direction lives.** The vision is knowledge, so it has a single home in the knowledge layer, never in the view:

- Overall vision, values and long-term goals: `## Context` of `[[areas/life-roadmap]]`.
- Where each area is heading: a `**Direction:**` line (1-3 sentences, with a horizon such as "by end of 2027") at the top of that area's `## Context`.

`views/roadmap.md` only points at these notes and summarises them. It is rewritten on every run and never holds original information.

## 1. Sync and orient

- `git pull --rebase`, then `mindvault build`.
- Read `INDEX.md`, then `areas/life-roadmap.md` and every active area note. Open project and idea notes only when their `summary` and `next_action` in `INDEX.md` are not enough to place them.

## 2. Capture new direction first (if any)

If the owner's message states vision, goals or direction ("in two years I want...", "the house is for..."):

1. Save it verbatim as a dump in `inbox/` (see the `dump` skill, step 2).
2. Write it in English in its single home (above). If a direction already exists, update it in place; the newer statement wins; add a `## Log` line with the date.
3. Close the dump into `journal/` as the `dump` skill does.

Never invent a vision, goal, horizon or date. If an area has no stated direction, leave it empty and ask (step 5).

## 3. Build the map

For each active area, from broad to specific:

- **Direction:** the area's `**Direction:**` line, or "not stated".
- **Now:** active projects (`area` points here), highest priority first, with their `next_action`.
- **Next:** projects with status `waiting` or `paused`, and ideas with status `exploring` that fit the area.
- **Later:** `seed` ideas that fit the area.

Ideas have no `area` field: place one by its content, and skip it if the fit is unclear.

## 4. Check alignment

List, briefly:

- **Drift:** active projects that do not serve their area's direction, or whose area has none.
- **Gaps:** a stated direction with no active project moving it.
- **Overload:** more than 3 `priority: high` active projects across the vault.
- **Unattended areas:** active areas with no active project and no task.

Report these. Do not change priorities, statuses or tasks on your own: that is `review` (housekeeping) or the owner's decision. When an initiative needs deeper definition, suggest the `iterate` skill.

## 5. Write `views/roadmap.md`

```markdown
---
type: view
generated: YYYY-MM-DD
---
# Roadmap, YYYY-MM-DD

## Vision
<2-4 lines from [[areas/life-roadmap]], or "Not stated yet.">

## By area
### <Area title> ([[areas/x]])
**Direction:** <line from the area, or "not stated">
- **Now:** <project> ([[projects/y]]): <next action>
- **Next:** ...
- **Later:** ...

## Alignment
- Drift: ...
- Gaps: ...
- Overload: ...
- Unattended: ...

## Questions for the owner
1. (at most 3, the ones that would most sharpen direction)
```

Omit empty lines and sections, except `## Vision`.

## 6. Check, build, push

```
mindvault lint        # fix every ERROR before continuing
mindvault build
git add -A
git commit -m "review: roadmap YYYY-MM-DD"
git push                     # if rejected: git pull --rebase, retry; never --force
```

## 7. Reply to the owner (their language, short)

- The vision in one or two lines, or that it is not stated yet.
- One line per area: direction and the project that moves it most.
- The top alignment issue.
- The questions (at most 3).
