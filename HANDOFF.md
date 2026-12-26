# Handoff

Written by the lead, whole each time ([`AGENTS.md`](AGENTS.md), "The lead"). History is in git.

## Written
2026-12-25, about 16:20, on master `dba02145` plus this commit. Last batch: over `b9accc1c`, fast
corpus 38 of 38, gate 889 passed, full 8578 passed and 1 failed (`test_dense_trees_add_at_most_3s`,
passes alone). Every merge since owes a batch. GitHub is watched after each push.

The target is [the first release](GOALS.md#first-release); [`ROADMAP.md`](ROADMAP.md#first-release)
has its parts. The bar for its look is [the score of real dungeons judged beside ours](docs/acceptance/RESULTS-2026-12-25-control.md): theirs 4.1 of 5, ours 3.3.

## In flight
Worktrees are in `F:\Dev Projects\eq_s3d-worktrees\`. A worker may have been cut off: read its
`git log` and `git status` first.

| Step | State | Left to do |
|---|---|---|
| [500](docs/pillars/P-5-look-and-feel/slices/S-500-misfits/tasks.md) tasks 1 to 3, [497](docs/pillars/P-5-look-and-feel/slices/S-497-picked-shapes/tasks.md) task 13 | on `agent/s500misfits`; read, built and looked at by the lead: sound | merge master, record the corpus, the snapshot and the tomb's brief again, one quick tier, then the merge |
| [494](docs/pillars/P-5-look-and-feel/slices/S-494-stone-edges/tasks.md) tasks 1 and 2, [493](docs/pillars/P-5-look-and-feel/slices/S-493-roofs-match-walls/tasks.md) task 6 | on `agent/s494laid`; read, built and measured by the lead: sound | the same, after 500 or before it: whichever is ready first |
| [500](docs/pillars/P-5-look-and-feel/slices/S-500-misfits/tasks.md) task 14 | on `agent/s500quiet`, uncommitted, by the art session: the quieter stone and the ice; the lead checked every picture against the accepted files | the lead's hash once 494 and 500 are in; it merges master, records and runs the quick tier, then the merge |
| [489](docs/pillars/P-2-traversable/slices/S-489-closed-rooms/tasks.md) tasks 7 and 8 | 7 (a one-way drop's floor hangs open over the room below) goes with 500 on `agent/s500misfits`; 8 (the page says why a seed was refused) has its worktree `agent/s489refused` and brief `s489_8` | 8 starts at the next free place |
| [496](docs/pillars/P-5-look-and-feel/slices/S-496-theme-materials/tasks.md) task 5 | the stage (task 1) is merged; the art session paints five sets for each of four themes | a sheet a theme, looked at by the lead, then the owner's pick through the review session |
| [503](docs/pillars/P-5-look-and-feel/slices/S-503-picked-liquids/tasks.md) | the owner picked lava 3, dark water 2 with its falling form, and slime 3; painted and accepted | task 1 (a pack names one liquid and its size) is on `agent/s503liquids`; then the art session's release on a branch the lead makes |
| [501](docs/pillars/P-5-look-and-feel/slices/S-501-painted-default/tasks.md), 483, 487, [489](docs/pillars/P-2-traversable/slices/S-489-closed-rooms/tasks.md), [499](docs/pillars/P-9-engineering/slices/S-499-opens-in-both/tasks.md) task 1, [495](docs/pillars/P-9-engineering/slices/S-495-licence/tasks.md), [490](docs/pillars/P-9-engineering/slices/S-490-true-trackers/tasks.md), [491](docs/pillars/P-9-engineering/slices/S-491-first-install/tasks.md) | merged, and what they do is written up | a batch, then their closes: ticks, Done rows, items to "Fixed" |
| [488](docs/pillars/P-5-look-and-feel/slices/S-488-rough-walls/tasks.md) | tasks 4 and 5 merged | look 488.1 is held until the rock doorways (step 502) are in: they change its halls |
| Phase 5 | paused at its step 5; it holds the five paths in `AGENTS.md` | the release's work in those files |

## Next
1. Merge 500 and 494, then the batch over everything since `b9accc1c`, with no worker testing beside it.
2. [502](docs/pillars/P-5-look-and-feel/slices/S-502-doorways-and-halls/tasks.md) task 1 (pillars in halls that stand bare) as soon as a place is free; its brief is ready.
3. Branches that change builds, two or three at a time; the first ready lands, the others merge master and
   record the corpus again: 494 tasks 3, 10, 4 and 8 beside 497 task 3 (the boulder);
   500 tasks 6 and 11 (the picked floors, water and frames) beside 497 task 11 (the rail), then 497 tasks 10 and 12;
   502 tasks 3 to 5 (rock doorways) when none of 494 tasks 1, 2, 4, 493 task 6, 497 tasks 10 to 12 or 500 task 11 is out.
4. Beside them, one at a time, no builds changed: [503](docs/pillars/P-5-look-and-feel/slices/S-503-picked-liquids/tasks.md) task 1 (before 502 tasks 3 to 5), 489 task 8, 492 task 3.
   492 task 1 only when no branch that changes builds is out.
5. Then the second blind look (498 task 4) and the closes.
6. Workers' briefs: `F:\Dev Projects\eq_s3d-scratch\leadcheck\briefs\*.full.md`; `python -B base.py <brief>` there
   puts in master's hash.

## Waiting on the owner
Nothing now. The next picks are the four themes' own stone (step 496).
Looks: [`docs/acceptance/LOOKS.md`](docs/acceptance/LOOKS.md).

## For the owner
Nothing.

## Do not
- Open `generators/room_layouts.py` for look fixes outside a slice the lead opened for the gap.
- Merge a branch from the art session without checking its fixture diff.
- Start any test run outside `scripts/heavy.py run`. Re-record the corpus in a `Move:`.
- Delete `eq_s3d-scratch\evaldraw` or `eq_s3d-scratch\leadcheck` before step 498 closes. The second holds
  the client's art: nothing from it goes into the repository.
