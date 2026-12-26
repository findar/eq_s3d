# Handoff

Written by the lead, whole each time ([`AGENTS.md`](AGENTS.md), "The lead"). History is in git.

## Written
2026-12-26, about 04:50, on master `25b70979` plus this commit. Last batch: over `6ac2677d`, whole corpus 47 of 47,
gate 889 passed, full 9017 passed and 6 failed, all six mended. The next batch covers everything merged after it.

The target is [the first release](GOALS.md#first-release); [`ROADMAP.md`](ROADMAP.md#first-release)
has its parts. The bar for its look is [the score of real dungeons judged beside ours](docs/acceptance/RESULTS-2026-12-25-control.md): theirs 4.1 of 5, ours 3.3.
[A look for faults](docs/acceptance/RESULTS-2026-12-26-faults.md) in twelve fresh dungeons opened eight tasks; with all
the open work in, the lead's estimate is 3.85, with the war city and the warren least sure.

## In flight
Worktrees are in `F:\Dev Projects\eq_s3d-worktrees\`. A worker may have been cut off: read its
`git log` and `git status` first.

| Step | State | Left to do |
|---|---|---|
| [500](docs/pillars/P-5-look-and-feel/slices/S-500-misfits/tasks.md) task 11 | with a worker, `agent/s500colours`, scratch `s500c\` | door frames in the wall's colour; task 6 is merged |
| [496](docs/pillars/P-5-look-and-feel/slices/S-496-theme-materials/tasks.md) task 3 | with a worker, `agent/s496themes`; the pictures are committed there | the four theme files; it lands as one merge |
| [504](docs/pillars/P-5-look-and-feel/slices/S-504-dungeon-light/tasks.md) task 1 | with a worker, `agent/s504file` | its quick tier: 6619 passed, 3 byte pins of outdoor dungeons to record again; it is proving that only lamps moved; read a built file's light with `leadcheck\lights\pick\check504.py` before merging; task 2 is the owner's |
| [493](docs/pillars/P-5-look-and-feel/slices/S-493-roofs-match-walls/tasks.md), [494](docs/pillars/P-5-look-and-feel/slices/S-494-stone-edges/tasks.md), [497](docs/pillars/P-5-look-and-feel/slices/S-497-picked-shapes/tasks.md), [502](docs/pillars/P-5-look-and-feel/slices/S-502-doorways-and-halls/tasks.md) | the new tasks' cards are checked against the code | see "Next"; at their closes, `leadcheck\briefs\fixed_later.txt` has the items for "Fixed" |
| [499](docs/pillars/P-9-engineering/slices/S-499-opens-in-both/tasks.md) task 1 | done: 36 fresh dungeons walked in Godot | the client's three levels, after the second blind look |
| [488](docs/pillars/P-5-look-and-feel/slices/S-488-rough-walls/tasks.md) | tasks 4 and 5 merged | look 488.1 is held until the rock doorways (step 502) are in: they change its halls |
| Phase 5 | paused at its step 5; it holds the five paths in `AGENTS.md` | the release's work in those files |

## Next
1. As places come free (three workers at most, two of them testing), in this order: 497 task 16 (sheets for a pick, no
   tests) once 500 task 11 is in; 497 task 11 (the rail); 500 task 15, 494 task 11 and 502 task 9 on one branch once
   496 task 3 is in; 493 task 7; then 497 tasks 10 and 12 on one branch, 14 and 15 on the next; 504 task 3 once the light is picked;
   502 tasks 3 to 5 when no branch of 497 and not 504 task 1 is out; 492 task 1 when no branch that changes builds is out.
   The first ready lands, the others merge master and record again. One branch at a time lands in `packs/painted_all/`.
2. A message to the art session when a place is free: five rock floors for a tomb to pick from, and the rock pictures
   without the small dark spot that repeats.
3. A batch over them, a new look for faults on fresh dungeons, the second blind look (498 task 4) and the closes.
4. Workers' briefs: `F:\Dev Projects\eq_s3d-scratch\leadcheck\briefs\*.full.md` (`mk.py` there holds what they share);
   `python -B base.py <brief>` puts in master's hash. A branch that changes a build runs the byte pins before it is
   merged, and has a quick tier behind it: step 500 task 6 went in without one, and GitHub's run found five.

## Waiting on the owner
Two questions, in the review session's dialog and in the lead's last message: which light the dungeons get
([504 task 2](docs/pillars/P-5-look-and-feel/slices/S-504-dungeon-light/cards/02-pick.md), sheet `output/picks/light_all.png`), and whether a level opens
without the lamp markers and room names. Looks: [`docs/acceptance/LOOKS.md`](docs/acceptance/LOOKS.md).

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
