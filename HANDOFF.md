# Handoff

Written by the lead, whole each time ([`AGENTS.md`](AGENTS.md), "The lead"). History is in git.

## Written
2026-12-25, about 07:45, on master `5bf7b70a` plus this commit. Last batch: over `b9accc1c`, fast
corpus 38 of 38, gate 889 passed, full 8578 passed and 1 failed (`test_dense_trees_add_at_most_3s`,
passes alone). Every merge since owes a batch. GitHub is watched after each push.

The target is [the first release](GOALS.md#first-release); [`ROADMAP.md`](ROADMAP.md#first-release)
has its parts. The bar for its look is [the score of real dungeons judged beside ours](docs/acceptance/RESULTS-2026-12-25-control.md): theirs 4.1 of 5, ours 3.3.

## In flight
Worktrees are in `F:\Dev Projects\eq_s3d-worktrees\`. A worker may have been cut off: read its
`git log` and `git status` first.

| Step | State | Left to do |
|---|---|---|
| [493](docs/pillars/P-5-look-and-feel/slices/S-493-roofs-match-walls/tasks.md) tasks 1 and 5 | built on `agent/s493roofs` | Five tests put right, master merged in, the corpus and pins recorded again, the quick tier; then merge |
| [497](docs/pillars/P-5-look-and-feel/slices/S-497-picked-shapes/tasks.md) task 8 | started on `agent/s497blocks` | Two sheets in `output/picks/`, for the owner to pick from (task 9) |
| [489](docs/pillars/P-2-traversable/slices/S-489-closed-rooms/tasks.md) tasks 6, 3, 4 | started on `agent/s489closed`; every fix is proven, and `leadcheck\gaps\all_six.py` holds them | All three, then merge |
| [500](docs/pillars/P-5-look-and-feel/slices/S-500-misfits/tasks.md) task 10 | the art session painted solid rock, five candidates a theme; my sheets of them in built rooms are in `output/picks/rock_*.png` | The owner picks in the review session; then the pictures come as a branch, and task 9 is dropped |
| 483, 487, [499](docs/pillars/P-9-engineering/slices/S-499-opens-in-both/tasks.md) task 1, [495](docs/pillars/P-9-engineering/slices/S-495-licence/tasks.md), [490](docs/pillars/P-9-engineering/slices/S-490-true-trackers/tasks.md), [491](docs/pillars/P-9-engineering/slices/S-491-first-install/tasks.md) | the work is merged | a batch, then their closes |
| [488](docs/pillars/P-5-look-and-feel/slices/S-488-rough-walls/tasks.md) | tasks 4 and 5 merged | look 488.1, asked once 493 is in |
| Phase 5 | paused at its step 5; it holds the five paths in `AGENTS.md` | the release's work in those files |

## Next
1. Merge the branches as they finish: 493, 489, 497.
2. Branches that change builds, two at a time; the first ready lands, the other merges master and
   records the corpus again. Once 493 is in, beside 489 goes
   [501](docs/pillars/P-5-look-and-feel/slices/S-501-painted-default/tasks.md) tasks 1 and 2 (races draw the painted
   pictures from then on). Then 500 tasks 1 to 3 with 497 task 13, beside 494 tasks 1 and 2 with 493
   task 6. Then 494 tasks 3, 4 and 8 beside 497 task 3 (boulder d).
3. Beside them, one at a time, no builds changed, the owner's picks first: 500 task 4;
   496 task 1 (after 501 task 1); then 498 tasks 7, 2 and 3; 492 task 3. 492 task 1 only when no branch that changes builds is out.
4. Three faults have no step yet: big empty halls, square holes in rock, the lava forge's floor. A
   traced cause and card for each is coming from a workflow; notes in
   `F:\Dev Projects\eq_s3d-scratch\leadcheck\diag\`.
5. A batch over everything since `b9accc1c`, best after item 1, with no worker testing.
6. Workers' briefs: `F:\Dev Projects\eq_s3d-scratch\leadcheck\briefs\*.full.md` (put master's hash for `@@BASE@@`).

## Waiting on the owner
Asked in dialogs through the review session on 2026-12-25: the painted pictures' own licence (they say
MIT; the project is now noncommercial), the line below, and six picks of solid rock. Looks: [`docs/acceptance/LOOKS.md`](docs/acceptance/LOOKS.md).

## For the owner
[`GOALS.md`](GOALS.md) Priority 4 still names the prompt-to-client loop (P-3-1), which closed on 2026-12-24.

## Do not
- Open `generators/room_layouts.py` for look fixes outside a slice the lead opened for the gap.
- Merge a branch from the art session without checking its fixture diff.
- Start any test run outside `scripts/heavy.py run`. Re-record the corpus in a `Move:`.
- Delete `eq_s3d-scratch\evaldraw` or `eq_s3d-scratch\leadcheck` before step 498 closes. The second holds
  the client's art: nothing from it goes into the repository.
