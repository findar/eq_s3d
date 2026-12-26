# Handoff

Written by the lead, whole each time ([`AGENTS.md`](AGENTS.md), "The lead"). History is in git.

## Written
2026-12-25, about 23:10, on master `3df2ee75` plus this commit. Last batch: over `b9accc1c`, fast
corpus 38 of 38, gate 889 passed, full 8578 passed and 1 failed (`test_dense_trees_add_at_most_3s`,
passes alone). Every merge since owes a batch. GitHub is watched after each push.

The target is [the first release](GOALS.md#first-release); [`ROADMAP.md`](ROADMAP.md#first-release)
has its parts. The bar for its look is [the score of real dungeons judged beside ours](docs/acceptance/RESULTS-2026-12-25-control.md): theirs 4.1 of 5, ours 3.3.

## In flight
Worktrees are in `F:\Dev Projects\eq_s3d-worktrees\`. A worker may have been cut off: read its
`git log` and `git status` first.

| Step | State | Left to do |
|---|---|---|
| [494](docs/pillars/P-5-look-and-feel/slices/S-494-stone-edges/tasks.md) tasks 3, 10, 4, 8 | all four committed on `agent/s494sides`; it merges master once more and runs its last quick tier | its report, then the merge |
| [500](docs/pillars/P-5-look-and-feel/slices/S-500-misfits/tasks.md) tasks 6 and 11 | on `agent/s500colours`: the picked floors and temple water, then the cut frames | task 11 waits for the lead's word that 494 is in; its report, then the merge |
| [496](docs/pillars/P-5-look-and-feel/slices/S-496-theme-materials/tasks.md) task 6 | with the art session, on `agent/s496themes` | then task 3 on the same branch (brief `s496_3`); one merge for both |
| The light | [a finding](#for-the-owner). Five candidates are drawn (scratch `leadcheck\lights\pick\`), and an agent tries to refute the pictures | the owner's pick, then a slice (504) |
| [493](docs/pillars/P-5-look-and-feel/slices/S-493-roofs-match-walls/tasks.md) | tasks 1, 5 and 6 merged | its look (task 2) once 500 task 6 is in: it changes the ice keep's floor |
| [503](docs/pillars/P-5-look-and-feel/slices/S-503-picked-liquids/tasks.md), [501](docs/pillars/P-5-look-and-feel/slices/S-501-painted-default/tasks.md), 483, 487, [489](docs/pillars/P-2-traversable/slices/S-489-closed-rooms/tasks.md), [499](docs/pillars/P-9-engineering/slices/S-499-opens-in-both/tasks.md) task 1, [495](docs/pillars/P-9-engineering/slices/S-495-licence/tasks.md), [490](docs/pillars/P-9-engineering/slices/S-490-true-trackers/tasks.md), [491](docs/pillars/P-9-engineering/slices/S-491-first-install/tasks.md) | merged, and what they do is written up | a batch, then their closes (`leadcheck\briefs\close_batch.py` does all but 503 and 499) |
| [488](docs/pillars/P-5-look-and-feel/slices/S-488-rough-walls/tasks.md) | tasks 4 and 5 merged | look 488.1 is held until the rock doorways (step 502) are in: they change its halls |
| Phase 5 | paused at its step 5; it holds the five paths in `AGENTS.md` | the release's work in those files |

## Next
1. The batch over everything since `b9accc1c`, once 494 is in: `scripts/record_rooms.py --check`
   first, then `leadcheck\batch.sh <hash>` in a worktree `agent-leadbatch` at that hash, no worker testing beside it.
2. Beside it, an early fault look (no score): `leadcheck\faultlook\make.py` builds twelve fresh dungeons before the
   batch starts, `faultlook\look.js` is the judges' workflow; what no open task covers becomes one.
3. Branches that change builds, two or three at a time; the first ready lands, the others merge master and record
   again: the light once picked (every corpus case moves), 497 task 11 (the rail) after 500 task 6, then 497 tasks
   10 and 12; 502 tasks 3 to 5 (rock doorways) when none of 494 task 4, 497 tasks 10 to 12 or 500 task 11 is out.
   One branch at a time lands in `packs/painted_all/`. 492 task 1 only when none is out.
4. Then the second blind look (498 task 4) and the closes.
5. Workers' briefs: `F:\Dev Projects\eq_s3d-scratch\leadcheck\briefs\*.full.md`; `python -B base.py <brief>` there puts
   in master's hash. Every card but 502's three is checked against the code; `apply_fixes.py` puts a check's words in.

## Waiting on the owner
Nothing to pick yet; the light comes next. Looks: [`docs/acceptance/LOOKS.md`](docs/acceptance/LOOKS.md).

## For the owner
Each room has one lamp, coloured by its kind of room, and it beats the stone's own colour: an ice keep reads as tan
stone, a temple's marble as purple. The stills that picks and judges use leave the zone's lights out. The page reads a
stored colour another way than the client and the glTF do, so the three show one zone in different light.

## Do not
- Open `generators/room_layouts.py` for look fixes outside a slice the lead opened for the gap.
- Merge a branch from the art session without checking its fixture diff.
- Start any test run outside `scripts/heavy.py run`. Re-record the corpus in a `Move:`.
- Delete `eq_s3d-scratch\evaldraw` or `eq_s3d-scratch\leadcheck` before step 498 closes. The second holds
  the client's art: nothing from it goes into the repository.
