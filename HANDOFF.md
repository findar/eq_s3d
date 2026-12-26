# Handoff

Written by the lead, whole each time ([`AGENTS.md`](AGENTS.md), "The lead"). History is in git.

## Written
2026-12-26, about 14:20, on master `2812d55c` plus docs. Last batch: over `6ac2677d`, whole corpus 47 of 47,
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
| [493](docs/pillars/P-5-look-and-feel/slices/S-493-roofs-match-walls/tasks.md) 7, [494](docs/pillars/P-5-look-and-feel/slices/S-494-stone-edges/tasks.md) 11 and 12, [497](docs/pillars/P-5-look-and-feel/slices/S-497-picked-shapes/tasks.md) 18, [500](docs/pillars/P-5-look-and-feel/slices/S-500-misfits/tasks.md) 15 and 16, [502](docs/pillars/P-5-look-and-feel/slices/S-502-doorways-and-halls/tasks.md) 9, [504](docs/pillars/P-5-look-and-feel/slices/S-504-dungeon-light/tasks.md) 3 | merged together in `b07763cd`, one recording | in the next batch |
| 497 task 20 | frames along a passage, merged in `2812d55c` | in the next batch |
| 497 tasks 10, 12, 19 | blocks, platforms, pillars, `agent/s497stone` | records after the pictures: tell its worker when they are on master |
| 502 tasks 3 to 5 | rock doorways, built and unrecorded on `agent/s502doors` (`fabe2f54`) | records last; its worker waits for word |
| 500 task 17 | the painted floors, water and ice wall, final on `agent/s496floors` (`a24844cb`) | a worker records them and runs the quick tier; then the ruin's roof on a branch of its own |
| [496](docs/pillars/P-5-look-and-feel/slices/S-496-theme-materials/tasks.md) | the four picked themes are in (`d731f7fb`) | its close (task 4), after the batch |
| [499](docs/pillars/P-9-engineering/slices/S-499-opens-in-both/tasks.md) task 1 | done: 36 fresh dungeons walked in Godot | the client's three levels, after the second blind look |
| [488](docs/pillars/P-5-look-and-feel/slices/S-488-rough-walls/tasks.md) | tasks 4 and 5 merged | look 488.1 is held until the rock doorways (step 502) are in: they change its halls |
| Phase 5 | paused at its step 5; it holds the five paths in `AGENTS.md` | the release's work in those files |

## Next
1. The branches above land one at a time, in that order; the art session's goes in when its final hash comes.
   Four workers ran at once on 26 December, over the limit of three: start none until fewer than three run.
2. Then 497 tasks 14 and 15 (`s497_1415`); 493 task 8 and 494 task 13, the new faults of twelve fresh dungeons
   (33 of 144 pictures with a fault seen at once, 59 the same morning); 492 task 1 when no branch that changes builds is out.
3. A batch over them, a new look for faults on fresh dungeons, the second blind look (498 task 4) and the closes;
   `leadcheck\briefs\fixed_later.txt` has the items for "Fixed".
4. Workers' briefs: `F:\Dev Projects\eq_s3d-scratch\leadcheck\briefs\*.full.md` (`mk.py` there holds what they share);
   `python -B base.py <brief>` puts in master's hash. An agent that writes code, a trial's draft too, runs on Sonnet or Haiku. A branch that changes a build runs the byte pins before it is
   merged, and has a quick tier behind it: step 500 task 6 went in without one, and GitHub's run found five.

## Waiting on the owner
No question of the lead's is open. The art session asks about painting the special liquids, and about the ruin's new roof when its five are drawn.
Answered yes: the judges of the second blind look start from a session opened in `F:\pictures\look2`, a folder with only the pictures.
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
