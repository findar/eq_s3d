# Handoff

Written by the lead, whole each time ([`AGENTS.md`](AGENTS.md), "The lead"). History is in git.

## Written
2026-12-25, about 18:40, on master `ed983e0f` plus this commit. Last batch: over `b9accc1c`, fast
corpus 38 of 38, gate 889 passed, full 8578 passed and 1 failed (`test_dense_trees_add_at_most_3s`,
passes alone). Every merge since owes a batch. GitHub is watched after each push.

The target is [the first release](GOALS.md#first-release); [`ROADMAP.md`](ROADMAP.md#first-release)
has its parts. The bar for its look is [the score of real dungeons judged beside ours](docs/acceptance/RESULTS-2026-12-25-control.md): theirs 4.1 of 5, ours 3.3.

## In flight
Worktrees are in `F:\Dev Projects\eq_s3d-worktrees\`. A worker may have been cut off: read its
`git log` and `git status` first.

| Step | State | Left to do |
|---|---|---|
| [500](docs/pillars/P-5-look-and-feel/slices/S-500-misfits/tasks.md) tasks 1 to 3, [497](docs/pillars/P-5-look-and-feel/slices/S-497-picked-shapes/tasks.md) task 13, [489](docs/pillars/P-2-traversable/slices/S-489-closed-rooms/tasks.md) task 7 | on `agent/s500misfits`; read, built and reviewed: sound | it merges 494 in, records once and runs its quick tier, then the merge |
| [502](docs/pillars/P-5-look-and-feel/slices/S-502-doorways-and-halls/tasks.md) task 1 | on `agent/s502halls`, started 18:33: pillars in halls that stand bare | its report, then the merge |
| [492](docs/pillars/P-9-engineering/slices/S-492-honest-runs/tasks.md) task 3 | on `agent/s492corpus`, started 18:33: a recorded build says what it is there for; no build changes | its report, then the merge |
| [500](docs/pillars/P-5-look-and-feel/slices/S-500-misfits/tasks.md) task 14 | on `agent/s500quiet`, uncommitted, by the art session: the quieter stone and the ice; every picture checked against the accepted files | the lead's hash once 500 is in; it merges master, records and runs the quick tier, then the merge |
| [503](docs/pillars/P-5-look-and-feel/slices/S-503-picked-liquids/tasks.md) | task 1 merged; the three liquids are picked, painted and accepted | task 2, by the art session, on a branch the lead makes once 500 task 14 is in |
| [496](docs/pillars/P-5-look-and-feel/slices/S-496-theme-materials/tasks.md) | the four themes' stone picked, the theme files as they go in written (`candidates/picked/`); the art session makes the last recipe, the warren's | the owner's word on two new door frames, then task 6 (the pictures into the pack, on a branch the lead makes after 503 task 2), then task 3 (brief `s496_3`) |
| [494](docs/pillars/P-5-look-and-feel/slices/S-494-stone-edges/tasks.md), [493](docs/pillars/P-5-look-and-feel/slices/S-493-roofs-match-walls/tasks.md) | 494 tasks 1 and 2 and 493 task 6 merged in `425d81da` | 494 tasks 3, 10, 4 and 8 (brief `s494_348`); 493's look (task 2) once 500 task 14 is in |
| [501](docs/pillars/P-5-look-and-feel/slices/S-501-painted-default/tasks.md), 483, 487, [489](docs/pillars/P-2-traversable/slices/S-489-closed-rooms/tasks.md), [499](docs/pillars/P-9-engineering/slices/S-499-opens-in-both/tasks.md) task 1, [495](docs/pillars/P-9-engineering/slices/S-495-licence/tasks.md), [490](docs/pillars/P-9-engineering/slices/S-490-true-trackers/tasks.md), [491](docs/pillars/P-9-engineering/slices/S-491-first-install/tasks.md) | merged, and what they do is written up | a batch, then their closes: ticks, Done rows, items to "Fixed" |
| [488](docs/pillars/P-5-look-and-feel/slices/S-488-rough-walls/tasks.md) | tasks 4 and 5 merged | look 488.1 is held until the rock doorways (step 502) are in: they change its halls |
| Phase 5 | paused at its step 5; it holds the five paths in `AGENTS.md` | the release's work in those files |

## Next
1. Merge 500, then 500 task 14, then the batch over everything since `b9accc1c`, with no worker testing beside it.
2. Branches that change builds, two or three at a time; the first ready lands, the others merge master and
   record the corpus again: 494 tasks 3, 10, 4 and 8 beside 497 task 3 (the boulder);
   500 tasks 6 and 11 (the picked floors, water and frames) beside 497 task 11 (the rail), then 497 tasks 10 and 12;
   502 tasks 3 to 5 (rock doorways) when none of 494 task 4, 497 tasks 10 to 12 or 500 task 11 is out.
3. Beside them, one at a time, no builds changed: 492 task 3. 492 task 1 only when no branch that changes builds is out.
4. Then the second blind look (498 task 4) and the closes.
5. Workers' briefs: `F:\Dev Projects\eq_s3d-scratch\leadcheck\briefs\*.full.md`; `python -B base.py <brief>` there
   puts in master's hash.

## Waiting on the owner
Two new door frames, asked 2026-12-25: the iron city's round doors, a to e (`output/picks/theme_war_city_door.png`, b
advised), and the shrine's own stone frame, taken or left (`output/picks/theme_sanctum_door.png`, taken advised).
Looks: [`docs/acceptance/LOOKS.md`](docs/acceptance/LOOKS.md).

## For the owner
Nothing.

## Do not
- Open `generators/room_layouts.py` for look fixes outside a slice the lead opened for the gap.
- Merge a branch from the art session without checking its fixture diff.
- Start any test run outside `scripts/heavy.py run`. Re-record the corpus in a `Move:`.
- Delete `eq_s3d-scratch\evaldraw` or `eq_s3d-scratch\leadcheck` before step 498 closes. The second holds
  the client's art: nothing from it goes into the repository.
