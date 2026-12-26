# Handoff

Written by the lead, whole each time ([`AGENTS.md`](AGENTS.md), "The lead"). History is in git.

## Written
2026-12-25, about 23:45, on master `528259ca` plus this commit. Last batch: over `b9accc1c`, fast
corpus 38 of 38, gate 889 passed, full 8578 passed and 1 failed (`test_dense_trees_add_at_most_3s`,
passes alone). Every merge since owes a batch: it starts tonight, over this commit. GitHub is watched after each push.

The target is [the first release](GOALS.md#first-release); [`ROADMAP.md`](ROADMAP.md#first-release)
has its parts. The bar for its look is [the score of real dungeons judged beside ours](docs/acceptance/RESULTS-2026-12-25-control.md): theirs 4.1 of 5, ours 3.3.

## In flight
Worktrees are in `F:\Dev Projects\eq_s3d-worktrees\`. A worker may have been cut off: read its
`git log` and `git status` first.

| Step | State | Left to do |
|---|---|---|
| The batch | in worktree `agent-leadbatch`; logs and `exit.txt` in `eq_s3d-scratch\lead-batch-<hash>\` | read it, then the closes (`leadcheck\briefs\close_batch.py`; 503 by hand) |
| [500](docs/pillars/P-5-look-and-feel/slices/S-500-misfits/tasks.md) tasks 6 and 11 | on `agent/s500colours`: the picked floors and temple water, then the cut frames | its report, then the merge |
| [496](docs/pillars/P-5-look-and-feel/slices/S-496-theme-materials/tasks.md) tasks 6 and 3 | the pictures are on `agent/s496themes` (`b062a2f0`), checked against the accepted files | task 3 on the same branch (brief `s496_3`); one merge for both: with the pictures alone a test fails |
| [504](docs/pillars/P-5-look-and-feel/slices/S-504-dungeon-light/tasks.md) task 1 | on `agent/s504file` (brief `s504_1`): the export's stored light. Its design was put right on 26 December | its report, then the merge; task 2 is the owner's |
| [493](docs/pillars/P-5-look-and-feel/slices/S-493-roofs-match-walls/tasks.md), [494](docs/pillars/P-5-look-and-feel/slices/S-494-stone-edges/tasks.md) | all their code is in | one look section each, once 500 task 6 is in: it changes the floors the looks show |
| [503](docs/pillars/P-5-look-and-feel/slices/S-503-picked-liquids/tasks.md), [501](docs/pillars/P-5-look-and-feel/slices/S-501-painted-default/tasks.md), 483, 487, [489](docs/pillars/P-2-traversable/slices/S-489-closed-rooms/tasks.md), [499](docs/pillars/P-9-engineering/slices/S-499-opens-in-both/tasks.md) task 1, [495](docs/pillars/P-9-engineering/slices/S-495-licence/tasks.md), [490](docs/pillars/P-9-engineering/slices/S-490-true-trackers/tasks.md), [491](docs/pillars/P-9-engineering/slices/S-491-first-install/tasks.md) | merged, and what they do is written up | the batch, then their closes |
| [488](docs/pillars/P-5-look-and-feel/slices/S-488-rough-walls/tasks.md) | tasks 4 and 5 merged | look 488.1 is held until the rock doorways (step 502) are in: they change its halls |
| Phase 5 | paused at its step 5; it holds the five paths in `AGENTS.md` | the release's work in those files |

## Next
1. The batch's result. A failure is fixed forward on master.
2. Beside it, an early fault look (no score): `leadcheck\faultlook\make.py` builds twelve fresh dungeons before the
   batch starts, `faultlook\look.js` is the judges' workflow; what no open task covers becomes one.
3. The owner's pick of the light, through the review session, with the pictures drawn again: every panel as bright as
   the others, with the picked floors.
4. Branches that change builds, two or three at a time; the first ready lands, the others merge master and record
   again: 504 task 1 (every case moves), 497 task 11 (the rail) after 500 task 6, then 497 tasks 10 and 12;
   502 tasks 3 to 5 (rock doorways) when none of 497 tasks 10 to 12 or 500 task 11 is out; 504 task 3 once picked.
   One branch at a time lands in `packs/painted_all/`. 492 task 1 only when none is out.
5. Then the second blind look (498 task 4) and the closes.
6. Workers' briefs: `F:\Dev Projects\eq_s3d-scratch\leadcheck\briefs\*.full.md`; `python -B base.py <brief>` there puts
   in master's hash. Every card but 502's three is checked against the code; `apply_fixes.py` puts a check's words in.

## Waiting on the owner
Which light the dungeons get ([504 task 2](docs/pillars/P-5-look-and-feel/slices/S-504-dungeon-light/cards/02-pick.md)); the pictures come in the morning.
Looks: [`docs/acceptance/LOOKS.md`](docs/acceptance/LOOKS.md).

## For the owner
Read from the client's own program and files: in the game every dungeon we have exported is an even, nearly black
grey, and none of its lamps lights a wall ([step 504's design](docs/pillars/P-5-look-and-feel/slices/S-504-dungeon-light/design.md)).
It is put right whatever light is picked, and nobody has compared the two on screen: one level in the client after
task 1 would settle it. On the page each room's one lamp, coloured by its kind of room, beats the stone's own colour:
that is what the pick is about.

## Do not
- Open `generators/room_layouts.py` for look fixes outside a slice the lead opened for the gap.
- Merge a branch from the art session without checking its fixture diff.
- Start any test run outside `scripts/heavy.py run`. Re-record the corpus in a `Move:`.
- Delete `eq_s3d-scratch\evaldraw` or `eq_s3d-scratch\leadcheck` before step 498 closes. The second holds
  the client's art: nothing from it goes into the repository.
