# Handoff

Written by the lead, whole each time ([`AGENTS.md`](AGENTS.md), "The lead"). History is in git.

## Written
2026-12-26, about 00:30, on master `0749dc1b` plus this commit. Last batch: over `b9accc1c`, fast corpus 38 of 38,
gate 889 passed, full 8578 passed and 1 failed (`test_dense_trees_add_at_most_3s`, passes alone). The next runs now over
`6ac2677d`: its corpus is 47 of 47, its gate and full are under way. GitHub is green on `6ac2677d`.
**All workers and the judges were stopped at 00:30: the owner's usage limit was reached.** Their work is in their worktrees.

The target is [the first release](GOALS.md#first-release); [`ROADMAP.md`](ROADMAP.md#first-release)
has its parts. The bar for its look is [the score of real dungeons judged beside ours](docs/acceptance/RESULTS-2026-12-25-control.md): theirs 4.1 of 5, ours 3.3.

## In flight
Worktrees are in `F:\Dev Projects\eq_s3d-worktrees\`. A worker may have been cut off: read its
`git log` and `git status` first.

| Step | State | Left to do |
|---|---|---|
| The batch | in worktree `agent-leadbatch`; logs and `exit.txt` in `eq_s3d-scratch\lead-batch-<hash>\` | read it, then the closes (`leadcheck\briefs\close_batch.py`; 503 by hand) |
| [500](docs/pillars/P-5-look-and-feel/slices/S-500-misfits/tasks.md) tasks 6 and 11 | stopped; `agent/s500colours`, scratch `s500c\` (its `driver.py` makes the four themes' stages) | go on with task 6 (brief `s500_6_11`), merge master, then task 11 |
| [496](docs/pillars/P-5-look-and-feel/slices/S-496-theme-materials/tasks.md) tasks 6 and 3 | stopped; the pictures are committed on `agent/s496themes`, the four theme files are not | merge master first: card 3 now names the 14 cases and the test files that move, and a new rule for the warren's roof test (brief `s496_3`) |
| [504](docs/pillars/P-5-look-and-feel/slices/S-504-dungeon-light/tasks.md) task 1 | stopped; `agent/s504file`: the glTF's lamps are committed (`795c848b`), the export's stored light is not | go on (brief `s504_1`), merge master first; task 2 is the owner's |
| [493](docs/pillars/P-5-look-and-feel/slices/S-493-roofs-match-walls/tasks.md), [494](docs/pillars/P-5-look-and-feel/slices/S-494-stone-edges/tasks.md) | all their code is in | one look section each, once 500 task 6 is in: it changes the floors the looks show |
| [503](docs/pillars/P-5-look-and-feel/slices/S-503-picked-liquids/tasks.md), [501](docs/pillars/P-5-look-and-feel/slices/S-501-painted-default/tasks.md), 483, 487, [489](docs/pillars/P-2-traversable/slices/S-489-closed-rooms/tasks.md), [499](docs/pillars/P-9-engineering/slices/S-499-opens-in-both/tasks.md) task 1, [495](docs/pillars/P-9-engineering/slices/S-495-licence/tasks.md), [490](docs/pillars/P-9-engineering/slices/S-490-true-trackers/tasks.md), [491](docs/pillars/P-9-engineering/slices/S-491-first-install/tasks.md) | merged, and what they do is written up | the batch, then their closes |
| [488](docs/pillars/P-5-look-and-feel/slices/S-488-rough-walls/tasks.md) | tasks 4 and 5 merged | look 488.1 is held until the rock doorways (step 502) are in: they change its halls |
| Phase 5 | paused at its step 5; it holds the five paths in `AGENTS.md` | the release's work in those files |

## Next
1. The batch's result. A failure is fixed forward on master.
2. The early fault look (no score) was stopped part way: the twelve fresh dungeons are in `agent-leadbatch`
   (`output\blind\night1225`), the judges' workflow is `.claude\orchestrator\look.js`; what no open task covers becomes one.
3. The owner's pick of the light, through the review session, with the pictures drawn again: every panel as bright as
   the others, with the picked floors.
4. Branches that change builds, two or three at a time; the first ready lands, the others merge master and record
   again: 504 task 1 (every case moves), 497 task 11 (the rail) after 500 task 6, then 497 tasks 10 and 12;
   502 tasks 3 to 5 (rock doorways) when none of 497 tasks 10 to 12 or 500 task 11 is out; 504 task 3 once picked.
   One branch at a time lands in `packs/painted_all/`. 492 task 1 only when none is out.
5. Then the second blind look (498 task 4) and the closes.
6. Workers' briefs: `F:\Dev Projects\eq_s3d-scratch\leadcheck\briefs\*.full.md`; `python -B base.py <brief>` there puts
   in master's hash. Every card is checked against the code.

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
