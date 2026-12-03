---
name: process-dump
description: Files every raw dump waiting in a mindvault inbox/ into the knowledge layer (projects, areas, people, ideas, resources) without duplicates, then pushes. The dump skill always runs it after capturing; use directly when the owner asks to process or file the inbox ("process dumps", "process inbox", "procesa el inbox").
---

# process-dump: turn raw dumps into structure

`dump` captures. `process-dump` does the thinking. It runs the same way every time, whether `dump` called it or the owner did. The rules are in the schema, `${CLAUDE_PLUGIN_ROOT}/reference/schema.md` (layout, note types, placement decision tree, single-home rules); read it if you have not in this session. This skill is the procedure. Follow every step.

## 1. Orient

- Work from the vault root. If the SessionStart hook did not report a pull, `git pull --rebase`.
- Read `INDEX.md`. List `inbox/`: every dump with `status: new` is processed in this run, oldest first. A dump that already holds `## Questions` is processed again only for the pieces the owner has now answered.
- If the owner's message holds new text that is not captured yet, capture it first with `mindvault capture` as in the `dump` skill.

## 2. Untangle

Dumps jump between topics, repeat themselves, and correct themselves halfway. Before filing anything:

1. Read the whole dump once without writing.
2. **Cluster by theme.** Group sentences by what they are about (a project, an area, a person, an idea), even when they are scattered.
3. **Collapse repeats.** When the owner says the same thing twice, keep the clearest version. When they correct themselves, the later statement wins.
4. **Ignore transcription noise** (filler words, false starts), but never drop a fact, a name, a date or a feeling.
5. Split each cluster into atomic pieces and classify each one: action, waiting-on, open decision, decision made, person fact, idea, reference, life direction, concern, or unclear.

## 3. Shape the structure

Map each cluster to a home in `INDEX.md` before creating anything:

- **Existing note fits:** use it. This is the normal case.
- **Several actions share an outcome with a done state, and no project fits:** create a project (`mindvault template project`), with `area` and `priority` set and `Done when:` filled from what the owner said.
- **An uncommitted possibility:** create or extend `ideas/<slug>` (`mindvault template idea`). Do not turn it into a project unless the owner commits to it.
- **An ongoing responsibility with no end that fits no area:** do not create the area. Put the pieces where they fit best and ask (step 7). New areas are rare.
- **A large decision** (more than about 10 lines of options and tradeoffs): create a `decision` sub-note (`mindvault template decision`) under the project folder, with `parent`.
- **Links between initiatives:** when an idea feeds a project, or a project depends on another, link both ways in `## Context` with one line saying why.

## 4. Route each piece (search before writing)

For each piece:

1. Translate it into clear English.
2. Find its home with the placement decision tree in the schema.
3. **Search first** (`INDEX.md`, then `grep -ril` with 2-3 keywords across `areas projects people ideas resources`):
   - **Exists:** update that line in place (wording, status, date). Do not add another.
   - **Partly exists or conflicts:** update the existing note; the newer statement wins; log the change.
   - **New:** write it in its single home. Create the note from `mindvault template <type>` if needed.
4. Write tasks with the task syntax in the schema: one line, imperative verb, concrete and physical. Turn vague intentions ("should sort out the van") into the smallest next physical step, and keep the vague goal in `## Context`.
5. Worries go under `### Concerns` with the smallest step that would reduce them. Do not reduce a worry to a task.
6. Link instead of copying: people, projects and areas are referenced with `[[path]]`.
7. Update `next_action` and `updated` on every note touched, and add one `## Log` line saying what came in.

Never invent facts, names, dates, prices or decisions. Keep the owner's intent.

## 5. Close each dump

- **Everything routed:** `mindvault close inbox/<file>.md <note> <note> ...` with every note it fed (for example `projects/camper-van-repairs people/plumber`). It moves the dump to `journal/YYYY/MM/`, sets `status: processed` and writes `routed_to`.
- **Some pieces unclear:** leave the file in `inbox/`, append a `## Questions` section (one short question per item) below the verbatim text, and route everything else. This is the one edit a raw dump may receive.

## 6. Check, build, push

```
mindvault lint       # fix every ERROR before continuing
mindvault build
git add -A
git commit -m "dump: <one-line summary of what was filed>"
git push             # if rejected: git pull --rebase, retry; never --force
```

Nothing is filed until the push succeeds. If it fails, say so plainly.

## 7. Reply (owner's language, short)

- What you found: one line per theme, with the note it landed in, marking notes **created** versus **updated**.
- Anything merged, or any newer statement that replaced an older one.
- Questions (at most 3), including any proposed new area.
- The single most important next action now.

Do not recap the procedure or echo the dump back.
