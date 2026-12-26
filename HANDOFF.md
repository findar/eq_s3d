# Handoff

Written by the lead, whole each time ([`AGENTS.md`](AGENTS.md), "The lead"). History is in git.

## Written
2026-12-25, about 20:25, on master `7578cae5` plus this commit. Last batch: over `b9accc1c`, fast
corpus 38 of 38, gate 889 passed, full 8578 passed and 1 failed (`test_dense_trees_add_at_most_3s`,
passes alone). Every merge since owes a batch. GitHub is watched after each push.

The target is [the first release](GOALS.md#first-release); [`ROADMAP.md`](ROADMAP.md#first-release)
has its parts. The bar for its look is [the score of real dungeons judged beside ours](docs/acceptance/RESULTS-2026-12-25-control.md): theirs 4.1 of 5, ours 3.3.

## In flight
Worktrees are in `F:\Dev Projects\eq_s3d-worktrees\`. A worker may have been cut off: read its
`git log` and `git status` first.

| Step | State | Left to do |
|---|---|---|
| [500](docs/pillars/P-5-look-and-feel/slices/S-500-misfits/tasks.md) task 14 | tasks 1 to 3 merged in `b976d916`. Task 14 (the quieter stone and the ice) is on `agent/s500quiet`, by the art session | it merges master, records and runs the quick tier; the lead checks the fixture diff, then the merge |
| [492](docs/pillars/P-9-engineering/slices/S-492-honest-runs/tasks.md) task 3 | merged in `00601016`. On `agent/s492corpus` again: nine stale room recordings made again (the long run fails on one), true words for `districts_switchback` | then a seed that redraws for `generate_dungeon`, once 500 task 14 is in |
| [494](docs/pillars/P-5-look-and-feel/slices/S-494-stone-edges/tasks.md) tasks 3, 10, 4, 8 | on `agent/s494sides`: pit sides, the low vent, carvings shown whole, panels in the bond | tell it when 500 task 14 is in; its report, then the merge |
| [502](docs/pillars/P-5-look-and-feel/slices/S-502-doorways-and-halls/tasks.md) | task 1 merged in `7578cae5` | tasks 3 to 5, rock doorways |
| [503](docs/pillars/P-5-look-and-feel/slices/S-503-picked-liquids/tasks.md) | task 1 merged; the three liquids are picked, painted and accepted | task 2, by the art session, on a branch the lead makes once 500 task 14 is in |
| [496](docs/pillars/P-5-look-and-feel/slices/S-496-theme-materials/tasks.md) | everything picked and painted, the two new door frames too; the theme files as they go in are in `candidates/picked/` | task 6 (the pictures into the pack, on `agent/s496themes`, which the lead makes after 503 task 2), then task 3 on the same branch (brief `s496_3`) |
| [493](docs/pillars/P-5-look-and-feel/slices/S-493-roofs-match-walls/tasks.md) | tasks 1, 5 and 6 merged | its look (task 2) once 500 task 14 is on the site |
| [501](docs/pillars/P-5-look-and-feel/slices/S-501-painted-default/tasks.md), 483, 487, [489](docs/pillars/P-2-traversable/slices/S-489-closed-rooms/tasks.md), [499](docs/pillars/P-9-engineering/slices/S-499-opens-in-both/tasks.md) task 1, [495](docs/pillars/P-9-engineering/slices/S-495-licence/tasks.md), [490](docs/pillars/P-9-engineering/slices/S-490-true-trackers/tasks.md), [491](docs/pillars/P-9-engineering/slices/S-491-first-install/tasks.md) | merged, and what they do is written up | a batch, then their closes (`leadcheck\briefs\close_batch.py` does seven of them) |
| [488](docs/pillars/P-5-look-and-feel/slices/S-488-rough-walls/tasks.md) | tasks 4 and 5 merged | look 488.1 is held until the rock doorways (step 502) are in: they change its halls |
| Phase 5 | paused at its step 5; it holds the five paths in `AGENTS.md` | the release's work in those files |

## Next
1. Merge 500 task 14 and the room recordings (492) as they come. Then the batch over everything since `b9accc1c`:
   `leadcheck\batch.sh <hash>`, in a worktree `agent-leadbatch` at that hash, with no worker testing beside it.
2. Beside the batch, an early fault look (no score): `leadcheck\faultlook\make.py` builds twelve fresh dungeons and
   their pictures before the batch starts, `faultlook\look.js` is the judges' workflow; what no open task covers
   becomes one.
3. Branches that change builds, two or three at a time; the first ready lands, the others merge master and
   record the corpus again: 497 task 3 (the boulder) beside 494's;
   500 tasks 6 and 11 (the picked floors, water and frames) beside 497 task 11 (the rail), then 497 tasks 10 and 12;
   502 tasks 3 to 5 (rock doorways) when none of 494 task 4, 497 tasks 10 to 12 or 500 task 11 is out.
   492 task 1 only when no branch that changes builds is out.
4. A small change: the quality gate asks a 6-room mine for four kinds of room, and it has three, so every such
   zone spends 32 draws and is marked degraded (`generators/quality.py`, `_GRAPH`). Count every theme and size first.
5. Then the second blind look (498 task 4) and the closes.
6. Workers' briefs: `F:\Dev Projects\eq_s3d-scratch\leadcheck\briefs\*.full.md`; `python -B base.py <brief>` there
   puts in master's hash. Their cards are being checked against the code; `apply_fixes.py` there puts a check's
   corrections in, before a worker starts.

## Waiting on the owner
Nothing to pick. Looks: [`docs/acceptance/LOOKS.md`](docs/acceptance/LOOKS.md).

## For the owner
Nothing.

## Do not
- Open `generators/room_layouts.py` for look fixes outside a slice the lead opened for the gap.
- Merge a branch from the art session without checking its fixture diff.
- Start any test run outside `scripts/heavy.py run`. Re-record the corpus in a `Move:`.
- Delete `eq_s3d-scratch\evaldraw` or `eq_s3d-scratch\leadcheck` before step 498 closes. The second holds
  the client's art: nothing from it goes into the repository.
