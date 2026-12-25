# Handoff

Written by the lead, whole each time ([`AGENTS.md`](AGENTS.md), "The lead"). History is in git.

## Written
2026-12-25, about 08:55, on master `36bf18e0` plus this commit. Last batch: over `b9accc1c`, fast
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
| [497](docs/pillars/P-5-look-and-feel/slices/S-497-picked-shapes/tasks.md) | the owner picked the block, the platform and the rail; their cards are exact | Tasks 3, 11, 10 with 12, and 13, in the order under "Next" |
| [498](docs/pillars/P-5-look-and-feel/slices/S-498-blind-look/tasks.md) tasks 7 and 2 | started on `agent/s498look` | The look as a command and a page; then task 3 by the same worker |
| [489](docs/pillars/P-2-traversable/slices/S-489-closed-rooms/tasks.md) tasks 6, 3, 4 | started on `agent/s489closed`; every fix is proven, and `leadcheck\gaps\all_six.py` holds them | All three, then merge |
| [500](docs/pillars/P-5-look-and-feel/slices/S-500-misfits/tasks.md) task 10 | the owner picked worn rock for all four themes and took the other eighteen pictures; the art session is releasing them | They come as `agent/rock-pictures`: check its fixture diff and that only accepted pictures are in it, then merge, best before 501 task 1 records the corpus |
| 483, 487, [499](docs/pillars/P-9-engineering/slices/S-499-opens-in-both/tasks.md) task 1, [495](docs/pillars/P-9-engineering/slices/S-495-licence/tasks.md), [490](docs/pillars/P-9-engineering/slices/S-490-true-trackers/tasks.md), [491](docs/pillars/P-9-engineering/slices/S-491-first-install/tasks.md) | the work is merged | a batch, then their closes |
| [488](docs/pillars/P-5-look-and-feel/slices/S-488-rough-walls/tasks.md) | tasks 4 and 5 merged | look 488.1, asked once 493 is in |
| Phase 5 | paused at its step 5; it holds the five paths in `AGENTS.md` | the release's work in those files |

## Next
1. Merge the branches as they finish: 493, 489, 497.
2. Branches that change builds, two at a time; the first ready lands, the other merges master and
   records the corpus again. Once 493 is in, beside 489 goes
   [501](docs/pillars/P-5-look-and-feel/slices/S-501-painted-default/tasks.md) tasks 1 and 2 (races draw the painted
   pictures from then on). Then 500 tasks 1 to 3 with 497 task 13, beside 494 tasks 1 and 2 with 493
   task 6. Then 494 tasks 3, 4 and 8 beside 497 task 3 (boulder d). Then 497 task 11 (the rail), and after it 10 with 12,
   beside 500 task 6 (the picked colours).
3. Beside them, one at a time, no builds changed: 496 task 1 (after 501 task 1, for the owner to pick from);
   498 task 3; 492 task 3. 492 task 1 only when no branch that changes builds is out.
4. Three faults have no step yet: big empty halls, square holes in rock, the lava forge's floor. A
   traced cause and card for each is coming from a workflow; notes in
   `F:\Dev Projects\eq_s3d-scratch\leadcheck\diag\`.
5. A batch over everything since `b9accc1c`, best after item 1, with no worker testing.
6. Workers' briefs: `F:\Dev Projects\eq_s3d-scratch\leadcheck\briefs\*.full.md` (put master's hash for `@@BASE@@`).

## Waiting on the owner
Six colour picks, asked through the review session at 08:50, sheets in `output/picks/`: the four of
[500 task 5](docs/pillars/P-5-look-and-feel/slices/S-500-misfits/tasks.md), the lava forge's floor and the temple's pools (these two have no task yet).
Looks: [`docs/acceptance/LOOKS.md`](docs/acceptance/LOOKS.md).

## For the owner
Nothing.

## Do not
- Open `generators/room_layouts.py` for look fixes outside a slice the lead opened for the gap.
- Merge a branch from the art session without checking its fixture diff.
- Start any test run outside `scripts/heavy.py run`. Re-record the corpus in a `Move:`.
- Delete `eq_s3d-scratch\evaldraw` or `eq_s3d-scratch\leadcheck` before step 498 closes. The second holds
  the client's art: nothing from it goes into the repository.
