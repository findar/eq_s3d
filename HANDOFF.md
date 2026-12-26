# Handoff

Written by the lead, whole each time ([`AGENTS.md`](AGENTS.md), "The lead"). History is in git.

## Written
2026-12-26, about 10:50, on master `2328aa38` plus docs. Last batch: over `6ac2677d`, whole corpus 47 of 47,
gate 889 passed, full 9017 passed and 6 failed, all six mended. The next batch covers everything merged after it.

The target is [the first release](GOALS.md#first-release); [`ROADMAP.md`](ROADMAP.md#first-release)
has its parts. The bar for its look is [the score of real dungeons judged beside ours](docs/acceptance/RESULTS-2026-12-25-control.md): theirs 4.1 of 5, ours 3.3.
[A look for faults](docs/acceptance/RESULTS-2026-12-26-faults.md) in twelve fresh dungeons and [a trial of the four new themes](docs/acceptance/RESULTS-2026-12-26-trial.md)
opened eleven tasks: the mine is over the limit of faults seen at once until they are in, and the warren only just under it.

## In flight
Worktrees are in `F:\Dev Projects\eq_s3d-worktrees\`. A worker may have been cut off: read its
`git log` and `git status` first.

| Step | State | Left to do |
|---|---|---|
| [504](docs/pillars/P-5-look-and-feel/slices/S-504-dungeon-light/tasks.md) | tasks 1, 2 and 7 are in. Task 3, half the colour in a room's lamps, is built on `agent/s504rooms` (`3c681976`) | goes in with the roofs' branch, then its look (tasks 4 to 6) |
| 500 task 15, [494](docs/pillars/P-5-look-and-feel/slices/S-494-stone-edges/tasks.md) task 11, [502](docs/pillars/P-5-look-and-feel/slices/S-502-doorways-and-halls/tasks.md) task 9 | built and read by the lead on `agent/s500rooms` (`cac8aad3`): floors, pools, room rules | goes in with the roofs' branch |
| [497](docs/pillars/P-5-look-and-feel/slices/S-497-picked-shapes/tasks.md) | task 20, frames along a passage, with a worker, `agent/s497frames`; tasks 10, 12 and 19 (blocks, platforms, pillars) with a worker, `agent/s497stone`, which already holds the rooms' branch | each records after the shared merge: tell both workers when it is in |
| [493](docs/pillars/P-5-look-and-feel/slices/S-493-roofs-match-walls/tasks.md) task 7, 500 task 16, 497 task 18, 494 task 12 | built on `agent/s493roof`: rock roofs, lava out of cracks, blunter boulders, small slips at doors | its worker merges master, the rooms and the light, makes the one recording for all three and runs one quick tier. Then the lead merges it and runs `leadcheck\design_next.py` and `landed_next.py <merge>` |
| [496](docs/pillars/P-5-look-and-feel/slices/S-496-theme-materials/tasks.md) | the four picked themes are in (`d731f7fb`) | its close (task 4), after the batch |
| [499](docs/pillars/P-9-engineering/slices/S-499-opens-in-both/tasks.md) task 1 | done: 36 fresh dungeons walked in Godot | the client's three levels, after the second blind look |
| [488](docs/pillars/P-5-look-and-feel/slices/S-488-rough-walls/tasks.md) | tasks 4 and 5 merged | look 488.1 is held until the rock doorways (step 502) are in: they change its halls |
| Phase 5 | paused at its step 5; it holds the five paths in `AGENTS.md` | the release's work in those files |

## Next
1. As places come free (three workers at most, two of them testing), in this order: 502 tasks 3 to 5, the rock doorways (`s502_345`, cards checked again on 26 December);
   497 tasks 14 and 15 (`s497_1415`) after 20 and the roofs; 492 task 1 when no branch that changes builds is out.
   Doorways cut bare in rock are the fault seen at once most often, so 502 goes early.
   The first ready lands, the others merge master and record again. One branch at a time lands in `packs/painted_all/`: the art session's now.
2. The art session checks the dungeon textures, asked by the owner on 26 December before anything new is begun. The lead sent it what to paint:
   the four floors our own code draws (temple, forge, ice keep, ruin), a rock floor for the tomb, the ruin's blue water, the rock pictures without the dark
   smudge that repeats, the iron without straight cuts. It sends a branch and records nothing: the lead merges and records.
3. A batch over them, a new look for faults on fresh dungeons, the second blind look (498 task 4) and the closes;
   `leadcheck\briefs\fixed_later.txt` has the items for "Fixed".
4. Workers' briefs: `F:\Dev Projects\eq_s3d-scratch\leadcheck\briefs\*.full.md` (`mk.py` there holds what they share);
   `python -B base.py <brief>` puts in master's hash. An agent that writes code, a trial's draft too, runs on Sonnet or Haiku. A branch that changes a build runs the byte pins before it is
   merged, and has a quick tier behind it: step 500 task 6 went in without one, and GitHub's run found five.

## Waiting on the owner
No question is open: the last four (a room's light, the page's start, the pillar, the passage) were answered on 26 December.
One level is ready to load in the client, if the owner wants to: `output/client_light/`, its steps in `INSTALL.txt`.
Looks: [`docs/acceptance/LOOKS.md`](docs/acceptance/LOOKS.md).

## For the owner
Read from the client's own program and files: in the game every dungeon we have exported is an even, nearly black
grey, and none of its lamps lights a wall ([step 504's design](docs/pillars/P-5-look-and-feel/slices/S-504-dungeon-light/design.md)).
It is put right whatever light is picked, and nobody has compared the two on screen: one level in the client after
task 1 would settle it.

## Do not
- Open `generators/room_layouts.py` for look fixes outside a slice the lead opened for the gap.
- Merge a branch from the art session without checking its fixture diff.
- Start any test run outside `scripts/heavy.py run`. Re-record the corpus in a `Move:`.
- Delete `eq_s3d-scratch\evaldraw` or `eq_s3d-scratch\leadcheck` before step 498 closes. The second holds
  the client's art: nothing from it goes into the repository.
