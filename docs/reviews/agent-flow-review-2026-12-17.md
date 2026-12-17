# Review: how the agent makes its own work (2026-12-17)

A read-only review of how the lead agent in this repo decides what to work on, measured at
master `4696803`. It changes no rules. The changes it proposes in
[Recommended changes](#4-recommended-changes) are for the owner to pick; until then
[`AGENTS.md`](../../AGENTS.md) stands as written.

**Short answer:** the agent's backlog grows by itself. Every slice files about 2.4 follow-ups,
the close rules turn each one into an open item, and a standing "keep working" instruction lets
the lead open a new slice from any open item. In a sample of 41 recent slices, 7 moved a stated
goal or priority directly, 22 were real but low-priority polish, and 12 did not serve the goals.

## 1. The goals, as the repo states them

The north star is in [`AGENTS.md`](../../AGENTS.md#north-star-intent-from-the-user-dont-drift-from-these):

- a zone **indistinguishable from a hand-crafted one**, favouring natural geometry;
- the **Classic to PoP look** by default;
- **navigable**: walkable floors, proved by the walk gate;
- **no manual modelling**, **no API key needed**, **random by default**;
- the output is **a starting point for a manual pass**, not a finished zone
  ([`README.md`](../../README.md)).

The current priorities are in [`ROADMAP.md`](../../ROADMAP.md#next) ("Priorities (2026-12-12)"):

1. **High:** layouts that feel hand-made at the graph level (step 390's proposals, then step
   372's graph layer).
2. **High:** test zones for look and feel (liquids, materials).
3. The look queue in [`docs/acceptance/LOOKS.md`](../acceptance/LOOKS.md).
4. **Low:** the prompt-to-client loop, and room or decor tuning toward stock bands.
5. **Not wanted:** writing Classic `.s3d`.

The working order is top down: area map, then dungeon graph, then rooms, then decor
([`docs/pillars/README.md`](../pillars/README.md#working-order)).

## 2. How new work is made today

The loop has four parts, each written into the rules:

1. **Every slice files follow-ups.** A slice's `archive.md` has a "Follow-ups" list
   ([`AGENTS.md`](../../AGENTS.md#slices-and-cards)). Across 441 archives there are 1,060
   follow-ups: **2.4 per slice** on average, 152 slices filed three or more, only 47 filed none.
2. **Closing a slice makes every follow-up an open item.** Close rule 3 says every follow-up must
   be in its pillar's `OPEN.md` and the root [`OPEN.md`](../../OPEN.md) with an ID
   ([`AGENTS.md`](../../AGENTS.md#closing-a-slice)). There is no step where a follow-up is judged
   and dropped. Of the open items whose source is recorded, **507 came from a step archive**;
   about 15 came from the owner or the owner's looks.
3. **Open items become slices.** The roadmap's "In flight" list shows batches "opened from open
   items no other step's files touch" and "opened from unblocked open items"
   ([`ROADMAP.md`](../../ROADMAP.md#in-flight)), and `scripts/task_status.py` lists whatever is ready.
4. **A standing instruction says never stop.** 287 of 444 slices (65%) give the same line as
   their reason in their requirements header: "Keep working, never stop unless I say so". Read
   literally, it means the lead always has a reason to open the next item.

Because each slice files more than one follow-up, the list can only grow. On 2026-11-28 there
were 157 open items. Today there are **554** (431 open), even though **468** items have been
fixed since.

Two more effects:

- **Looks pile up faster than one person can check them.** 36 slices sit at "waiting on the
  user's look", 2 more on a client check, and `LOOKS.md` is 2,901 lines.
- **Bookkeeping is more than half the commits.** Of 2,086 commits since 2026-11-29, **1,144 (55%)
  touch only Markdown.** The docs hold about 1.07 million words in 3,188 files, against about
  139,000 lines of Python and 80,000 lines of tests. One small slice (step 409) is six files and
  1,324 words of plan, cards and archive.

The rules also disagree on one point: [`docs/pillars/README.md`](../pillars/README.md#working-order)
says "A failed look files an item; it doesn't open a step by itself", but ROADMAP's priority 3
says "A failed look becomes a fix step at once".

### It has already slowed

New slices per day ran at 24 to 52 from 2026-11-30 to 2026-12-06, then 10 to 26 from 2026-12-07
to 2026-12-12, after the top-down rule was restated and `parked (low value)` was added. Only 5
were opened on 2026-12-15 and 2026-12-16. But it slowed in the mix less than in the count:
after 2026-12-09, 46 of 64 new slices were P-5 look-and-feel and 9 were P-7 graph work, though
the graph is the top priority.

### Which agent this is about

The loop above is the repo's own lead agent (the Claude Code session on the owner's PC that
follows `AGENTS.md`). The Claude Duet threads that worked on this repo (lava, liquids, rule
editor, Pages site, textures, foliage, look runs) were each started from one of the owner's own
requests and did not file slices or open items, so they are not the source of the growth.

## 3. A sample judged against the goals

Every tenth slice opened since 2026-11-29 (41 slices), judged from its first requirement against
section 1. **Needed** moves a north-star goal or a High priority directly. **Nice** is real but
low priority now (polish, or a finer layer than the one with open work). **Not needed** is a
measure, a speed or record tweak nobody asked for, or a follow-up of a follow-up.

| Verdict | Count | Share |
|---|---|---|
| Needed | 7 | 17% |
| Nice to have | 22 | 54% |
| Not needed | 12 | 29% |

<details>
<summary>The 41 slices and the verdicts</summary>

| Step | Slice | Verdict | Why |
|---|---|---|---|
| 41 | web follow-ups (stale banner) | nice | page polish |
| 51 | preview water | needed | textured preview reads as water |
| 59 | room view lists Sites | nice | page polish |
| 71 | stair records in the sidecar | nice | advisory metadata |
| 80 | edit tint coverage | not needed | cosmetic edit overlay |
| 89 | planner follow-ups | nice | readout wording |
| 100 | room view kept warm | nice | speed |
| 107 | deep scarps | not needed | edge case of a tunnel bar |
| 123 | prompt words | nice | prompt coverage |
| 127 | gate speed | nice | speed, same output |
| 139 | water sources | nice | decor detail |
| 147 | timing flake | nice | test upkeep |
| 161 | District sync after edits | nice | edit records |
| 167 | lone cuts | nice | decor placement |
| 182 | stair survey on every stock zone | not needed | measurement tooling |
| 188 | tree cost, second pass | not needed | follow-up speed pass |
| 198 | replay words | not needed | warning wording |
| 209 | far doors | not needed | note wording on an edit |
| 219 | library textures | needed | look and feel |
| 227 | near seats | nice | layout detail |
| 239 | uneven pits | nice | natural look |
| 249 | door-line seams | nice | surface detail |
| 258 | local redraw | nice | edit speed |
| 268 | ground blend | needed | wilderness look |
| 280 | wall seams measured | not needed | follow-up measure of step 249 |
| 289 | earth recipe | nice | surface detail |
| 299 | seat count | not needed | internal counter |
| 313 | race homes as data | nice | rule data |
| 319 | ruin debris fade | nice | decor, a parked layer |
| 329 | hidden walls | needed | layout feature (secrets, shortcuts) |
| 339 | cracks and basins | nice | room detail |
| 349 | prop facing | nice | decor, a parked layer |
| 359 | sunk stalagmites | not needed | decor matched to stock, parked layer |
| 369 | entry turns | needed | layout feels hand-made |
| 379 | route reuse | not needed | internal speed |
| 389 | intruder links | nice | District detail |
| 399 | contract fixes | nice | outline rule upkeep |
| 409 | varied roofs | not needed | tuning toward stock bands (Low) |
| 419 | painted lava | needed | asked for; look and feel |
| 429 | roof variety | not needed | follow-up of 409, stock bands (Low) |
| 440 | climax size | needed | graph priority (step 390) |

</details>

The judgment is from each slice's first requirement, not a full read, so single rows can be
argued. The shape is the finding: about one slice in six moved a goal or priority directly.

## 4. Recommended changes

Ordered by how much each cuts self-made work. None is applied; the owner picks.

1. **Add a short goals file the lead must cite.** A one-page `GOALS.md` at the root, owned by
   the owner: the north star, the current top three priorities, and what is not wanted. Each new
   slice names the goal or priority it serves in its header, and "keep working" alone is not a
   reason. *Why:* 65% of slices cite only that line, so nothing ties them to the goals.
2. **Make "keep working" mean "work the priority list".** When no open item serves a listed
   priority, the lead stops and reports what it would do next, instead of opening the next ready
   item. *Why:* "never stop" plus a list that always grows means work never runs out, whatever
   its value.
3. **Make follow-ups opt-in.** Drop close rule 3's "every follow-up becomes an open item". A
   follow-up goes to `OPEN.md` only if it is a bug a player or the owner would see, or it blocks
   a listed priority; the rest stays as a note in the slice's archive. Aim for under one filed
   item per slice. *Why:* at 2.4 per slice the list grows with every slice closed.
4. **Cap the looks waiting.** Open no slice that adds a human look while more than about 10
   looks wait; work only on slices that need no look until the queue drops. *Why:* 36 slices
   are stuck on looks, and new ones bury the important ones.
5. **Settle the failed-look rule.** Keep the pillar README's version (a failed look files an
   item, and the lead opens from the highest layer) and remove "becomes a fix step at once" from
   ROADMAP priority 3. *Why:* the two rules point opposite ways, and the second pulls work down
   to surfaces and decor.
6. **Park at filing time, not only at opening time.** Stock-band tuning, speed passes with the
   same output, wording tweaks, and follow-ups of follow-ups go in as `parked (low value)` when
   filed. *Why:* 12 of the 41 sampled slices were of these kinds.
7. **Trim the paperwork for small changes.** A change of one or two files can be one commit with
   a `Task:` trailer, with no `requirements.md`, cards or archive. Generate the ROADMAP slice
   table and the `OPEN.md` summary from data instead of editing them by hand. *Why:* 55% of
   commits change only Markdown.
8. **Triage the open list once.** Move every open item that serves no listed priority to a
   "someday" file, leaving `OPEN.md` with a few dozen items. *Why:* at 431 open items, the list
   can't guide anyone.
9. **Add a weekly goal check.** Once a week, count slices opened by goal and priority, and flag a
   week where most went to Low or unlisted work. *Why:* the drift on 2026-12-09 was found by
   hand, after 23 of 38 slices had gone to surfaces and decor.

## How the numbers were taken

Read-only, at master `4696803` with full history: slice open dates from the first commit that
added each slice's `tasks.md` or `requirements.md`; follow-ups counted from each `archive.md`
"Follow-ups" section; item sources and statuses from the `OPEN.md` tables; docs-only commits are
non-merge commits since 2026-11-29 whose changed files are all `.md`.
