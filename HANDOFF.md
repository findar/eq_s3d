# Handoff

Written by the lead, whole each time ([`AGENTS.md`](AGENTS.md), "The lead"). History is in git.

## Written
2026-12-25, about 04:15, on master `2ed49a90` plus this commit. The session stopped at the owner's
usage limit, so three branches are unmerged. Last batch: over `b9accc1c`, fast corpus 38 of 38, gate
889 passed, full 8578 passed and 1 failed (`test_dense_trees_add_at_most_3s`, passes alone). Every
merge since owes a batch. GitHub's Tests run is green on `2ed49a90`.

The target is [the first release](GOALS.md#first-release); [`ROADMAP.md`](ROADMAP.md#first-release)
has its parts. The bar for its look is now [the score of real dungeons judged beside ours](docs/acceptance/RESULTS-2026-12-25-control.md): theirs 4.1 of 5, ours 3.3.

## In flight
Worktrees are in `F:\Dev Projects\eq_s3d-worktrees\`. A worker may have been cut off: read its
`git log` and `git status` first.

| Step | State | Left to do |
|---|---|---|
| [493](docs/pillars/P-5-look-and-feel/slices/S-493-roofs-match-walls/tasks.md) tasks 1 and 5 | built on `agent/s493roofs`, clean, corpus recorded; bent floors 46 to 0, bent roofs 26 to 0 | Five tests outside its Owns, which the lead allows: `test_theme_files` (no row: expect the wall's recipe where the wall is natural), `test_texel_density` (the new material name), `test_texture_gallery` two (run `scripts/texture_gallery.py`, commit the pictures), `test_covered_floors::test_a_sill_opens_no_edge` (a seed whose passage floor is laid). The two triangle-count lines are accepted as measured (temple 32 fewer; seven zones up to 0.9% more): say so in cards 1 and 5. Then quick tier, merge |
| [489](docs/pillars/P-2-traversable/slices/S-489-closed-rooms/tasks.md) task 2 | on `agent/s489doors`; `rooms._hole_edges` and a test are uncommitted, allowed by the lead | Commit it, record the corpus, rebuild the twelve zones, quick tier, Result. Its archive has a decision 3 of its own: renumber at the merge |
| [499](docs/pillars/P-9-engineering/slices/S-499-opens-in-both/tasks.md) task 1 | on `agent/s499godot`: all twelve themes failed because Godot's player couldn't climb our stairs; `STEP` is 0.7 since `9bbfc139` | The run `godot_walk.py --name godot2` must pass all twelve; then Result, Owns, merge |
| [497](docs/pillars/P-5-look-and-feel/slices/S-497-picked-shapes/tasks.md) | tasks 1 and 4 merged; platforms joined it | the owner's picks |
| [498](docs/pillars/P-5-look-and-feel/slices/S-498-blind-look/tasks.md) | tasks 1 and 6 done, task 7 new | a worker for 7, then 2 |
| 483, 487, [490](docs/pillars/P-9-engineering/slices/S-490-true-trackers/tasks.md), [491](docs/pillars/P-9-engineering/slices/S-491-first-install/tasks.md) | the work is merged | a batch, then their closes; 490 also needs 419 and 421 settled |
| [488](docs/pillars/P-5-look-and-feel/slices/S-488-rough-walls/tasks.md) | tasks 4 and 5 merged | look 488.1, asked once 493 is in |
| Phase 5 | paused at its step 5; it holds the five paths in `AGENTS.md` | the release's work in those files |

## Next
1. Finish and merge the three branches. 489 and 493 both record the corpus: the second merges
   master, then records again.
2. [501](docs/pillars/P-5-look-and-feel/slices/S-501-painted-default/tasks.md), the painted pictures by default, before 496; then [500](docs/pillars/P-5-look-and-feel/slices/S-500-misfits/tasks.md) tasks 1 to 3, 494 tasks 1 and 2, 494 tasks 3 and 4,
   493 task 6 with 489 task 3 (its three fixes are proven, in its card), 489 task 4, 494 task 8.
   One such branch at a time. Before 489 task 4: tomb seed 5's `room_6` sees out; trace it.
3. Beside it, one at a time: 498 task 7 then 2, 500 task 4, 497 task 8, 495 task 1, 492 task 3.
4. Three faults have no step yet: big empty halls, square holes in rock, the lava forge's floor
   (counted on the results page). Their tracing was stopped half way; notes in
   `F:\Dev Projects\eq_s3d-scratch\leadcheck\diag\` (`halls`, `rockdoors`, `forgefloor`).
5. A batch over everything since `b9accc1c`, best after item 1, with no worker testing.
6. Workers' briefs: `F:\Dev Projects\eq_s3d-scratch\leadcheck\briefs\*.full.md` (put master's hash for
   `@@BASE@@`). `s493_6_s489_3` still needs card 3's fixes, and `s498_2` is out of date. None yet for
   501, 500 or 497 task 8.

## Waiting on the owner
Asked in dialogs on 2026-12-25 through the review session, no answers yet: the licence, levels in
games that are sold, the name on the copyright line, the mushrooms, the rock painted as set stones
(P-5-418), the boulder, the corner trim, and four old entries. No licence file before the answers.
Looks: [`docs/acceptance/LOOKS.md`](docs/acceptance/LOOKS.md).

## For the owner
Not yet in [`GOALS.md`](GOALS.md): Priority 4 names P-3-1, which closed on 2026-12-24.

## Do not
- Edit the painted-liquids slices (419, 421): another session owns them.
- Open `generators/room_layouts.py` for look fixes outside a slice the lead opened for the gap.
- Merge a branch from the art session without checking its fixture diff.
- Start any test run outside `scripts/heavy.py run`. Re-record the corpus in a `Move:`.
- Delete `eq_s3d-scratch\evaldraw` or `eq_s3d-scratch\leadcheck` before step 498 closes. The second holds
  the client's art: nothing from it goes into the repository.
