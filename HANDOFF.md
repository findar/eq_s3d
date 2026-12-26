# Handoff

Written by the lead, whole each time ([`AGENTS.md`](AGENTS.md), "The lead"). History is in git.

## Written
2026-12-26, about 08:20, on master `7011ffea` plus docs. Last batch: over `6ac2677d`, whole corpus 47 of 47,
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
| [504](docs/pillars/P-5-look-and-feel/slices/S-504-dungeon-light/tasks.md) | task 1 is in (`7011ffea`, with [500](docs/pillars/P-5-look-and-feel/slices/S-500-misfits/tasks.md) task 11): the file holds its light, and a stone frame is cut from its wall | the owner picked: a lamp keeps its hue at half its colour, and a level opens without markers. Tasks 3 and 7 are ready for one worker (`leadcheck\briefs\s504_3.full.md`); read a built file's light with `leadcheck\lights\pick\check504.py` |
| 500 task 15, [494](docs/pillars/P-5-look-and-feel/slices/S-494-stone-edges/tasks.md) task 11, [502](docs/pillars/P-5-look-and-feel/slices/S-502-doorways-and-halls/tasks.md) task 9 | with a worker, `agent/s500rooms`: four of its commits are in, the room rules are left | merges master `7011ffea` or later, then records; [500](docs/pillars/P-5-look-and-feel/slices/S-500-misfits/tasks.md) task 16 is with the roofs |
| [497](docs/pillars/P-5-look-and-feel/slices/S-497-picked-shapes/tasks.md) task 11 | with a worker, `agent/s497rail`: the picked rail is built and recorded; 14 quick tests failed, all from it: a check took a timber rail's top for a floor | the mend is read and approved, its quick tier runs again; it lands first of the three. The owner picked the eight-sided pillar and the stone frames along a passage (pit props in a mine): the lead writes task 19 from the trial in `eq_s3d-scratch\s497_19\` |
| [493](docs/pillars/P-5-look-and-feel/slices/S-493-roofs-match-walls/tasks.md) task 7, 500 task 16, 497 task 18, 494 task 12 | with a worker since 07:00, `agent/s493roof`, from `7011ffea`: rock roofs, lava out of cracks, blunter boulders, small slips at doors | merges master last, records once |
| [496](docs/pillars/P-5-look-and-feel/slices/S-496-theme-materials/tasks.md) | the four picked themes are in (`d731f7fb`) | its close (task 4), after the batch |
| [499](docs/pillars/P-9-engineering/slices/S-499-opens-in-both/tasks.md) task 1 | done: 36 fresh dungeons walked in Godot | the client's three levels, after the second blind look |
| [488](docs/pillars/P-5-look-and-feel/slices/S-488-rough-walls/tasks.md) | tasks 4 and 5 merged | look 488.1 is held until the rock doorways (step 502) are in: they change its halls |
| Phase 5 | paused at its step 5; it holds the five paths in `AGENTS.md` | the release's work in those files |

## Next
1. As places come free (three workers at most, two of them testing), in this order: 502 task 3 (no build changes) once the rooms are in, then 502 tasks 4 and 5 after the rail;
   497 tasks 10 and 12 on one branch, 14 and 15 on the next; 504 tasks 3 and 7 on one, in the first free place;
   492 task 1 when no branch that changes builds is out. Doorways cut bare in rock are the fault seen at once most often, so 502 goes early.
   The first ready lands, the others merge master and record again. One branch at a time lands in `packs/painted_all/`.
2. A message to the art session when a place is free: five rock floors for a tomb to pick from, the rock pictures
   without the small dark spot that repeats, and the iron pictures without hard cuts inside a plate.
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
