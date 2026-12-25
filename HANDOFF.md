# Handoff

Written by the lead, whole each time ([`AGENTS.md`](AGENTS.md), "The lead"). History is in git.

## Written
2026-12-25, about 12:00, on master `ba0992dd` plus this commit. Last batch: over `b9accc1c`, fast
corpus 38 of 38, gate 889 passed, full 8578 passed and 1 failed (`test_dense_trees_add_at_most_3s`,
passes alone). Every merge since owes a batch. GitHub is watched after each push.

The target is [the first release](GOALS.md#first-release); [`ROADMAP.md`](ROADMAP.md#first-release)
has its parts. The bar for its look is [the score of real dungeons judged beside ours](docs/acceptance/RESULTS-2026-12-25-control.md): theirs 4.1 of 5, ours 3.3.

## In flight
Worktrees are in `F:\Dev Projects\eq_s3d-worktrees\`. A worker may have been cut off: read its
`git log` and `git status` first.

| Step | State | Left to do |
|---|---|---|
| [489](docs/pillars/P-2-traversable/slices/S-489-closed-rooms/tasks.md) tasks 6, 3, 4 | on `agent/s489closed`, the last corrections not committed yet. A run found 24 faults in winding passages, from two of its ten fixes: one is corrected, the other (a drop's thin shelf) is taken out, so such a dungeon is refused | its last run waits for the machine; then it commits and reports; then the lead's own check (`leadcheck\after489\`, with a fresh copy of the code) and the merge |
| [498](docs/pillars/P-5-look-and-feel/slices/S-498-blind-look/tasks.md) task 3 | started on `agent/s498count` | tasks 7 and 2 are merged: [the look](docs/acceptance/BLIND.md) is a command and a page. Task 3 counts the faults a look found |
| [501](docs/pillars/P-5-look-and-feel/slices/S-501-painted-default/tasks.md) tasks 1 and 2 | started on `agent/s501default` | the painted pictures by default. It records the corpus only after the rock pictures and 489 are in master |
| [500](docs/pillars/P-5-look-and-feel/slices/S-500-misfits/tasks.md) task 10 | 23 accepted pictures released onto `agent/rock-pictures` | corpus check and quick tier pass; one check of its ledger waits for the machine; then merge, before 501 task 1 records the corpus. The lead ran its last check too: all 58 fresh. The same session is making two sheets (task 12): quieter ice for the ice keep's walls and roof, and how strong laid stone is drawn |
| 483, 487, [499](docs/pillars/P-9-engineering/slices/S-499-opens-in-both/tasks.md) task 1, [495](docs/pillars/P-9-engineering/slices/S-495-licence/tasks.md), [490](docs/pillars/P-9-engineering/slices/S-490-true-trackers/tasks.md), [491](docs/pillars/P-9-engineering/slices/S-491-first-install/tasks.md) | the work is merged | a batch, then their closes |
| [488](docs/pillars/P-5-look-and-feel/slices/S-488-rough-walls/tasks.md) | tasks 4 and 5 merged | look 488.1 is held until the rock doorways (item 5) are in: they change its halls |
| Phase 5 | paused at its step 5; it holds the five paths in `AGENTS.md` | the release's work in those files |

## Next
1. Merge the branches as they finish: 489, the rock pictures, 498 task 3, then 501.
2. Test runs take turns now (492 task 7, merged). Don't use `heavy.py run --small` while a worktree has
   the older `scripts/heavy.py`: that copy knows nothing of the second place, so a small run would go
   beside its full run. 489 and the rock pictures have it.
3. Branches that change builds, two at a time; the first ready lands, the other merges master and
   records the corpus again:
   500 tasks 1 to 3 with [497](docs/pillars/P-5-look-and-feel/slices/S-497-picked-shapes/tasks.md) task 13, beside
   [494](docs/pillars/P-5-look-and-feel/slices/S-494-stone-edges/tasks.md) tasks 1 and 2 with 493 task 6;
   494 tasks 3, 10, 4 and 8 beside 497 task 3 (the boulder);
   500 tasks 6 and 11 (the picked floors, water and frames) beside 497 task 11 (the rail), then 497 tasks 10 and 12.
4. Beside them, one at a time, no builds changed: 496 task 1 (after 501 task 1, for the owner to pick from);
   492 task 3. 492 task 1 only when no branch that changes builds is out.
5. Two faults have no step yet: big empty halls, and square holes in rock. A traced cause and card for
   each is coming from a workflow; notes in `F:\Dev Projects\eq_s3d-scratch\leadcheck\diag\`.
6. A batch over everything since `b9accc1c`, best after item 1, with no worker testing.
7. Workers' briefs: `F:\Dev Projects\eq_s3d-scratch\leadcheck\briefs\*.full.md` (put master's hash for `@@BASE@@`).

## Waiting on the owner
No pick is open. Next: the ice keep's ice and how strong laid stone is drawn (500 task 13, once its two sheets are
there), and the shape of a doorway cut in rock (once its trace is checked).
Looks: [`docs/acceptance/LOOKS.md`](docs/acceptance/LOOKS.md).

## For the owner
Nothing.

## Do not
- Open `generators/room_layouts.py` for look fixes outside a slice the lead opened for the gap.
- Merge a branch from the art session without checking its fixture diff.
- Start any test run outside `scripts/heavy.py run`. Re-record the corpus in a `Move:`.
- Delete `eq_s3d-scratch\evaldraw` or `eq_s3d-scratch\leadcheck` before step 498 closes. The second holds
  the client's art: nothing from it goes into the repository.
