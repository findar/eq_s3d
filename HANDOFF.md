# Handoff

Written by the lead, whole each time ([`AGENTS.md`](AGENTS.md), "The lead"). History is in git.

## Written
2026-12-26, about 06:00, on master `30177f21` plus this commit. Last batch: over `6ac2677d`, whole corpus 47 of 47,
gate 889 passed, full 9017 passed and 6 failed, all six mended. The next batch covers everything merged after it.

The target is [the first release](GOALS.md#first-release); [`ROADMAP.md`](ROADMAP.md#first-release)
has its parts. The bar for its look is [the score of real dungeons judged beside ours](docs/acceptance/RESULTS-2026-12-25-control.md): theirs 4.1 of 5, ours 3.3.
[A look for faults](docs/acceptance/RESULTS-2026-12-26-faults.md) in twelve fresh dungeons opened eight tasks, and [a trial of the four new themes](docs/acceptance/RESULTS-2026-12-26-trial.md)
with the planned work built in opened two more: the mine is over the limit of faults seen at once until they are in, and the warren only just under it.

## In flight
Worktrees are in `F:\Dev Projects\eq_s3d-worktrees\`. A worker may have been cut off: read its
`git log` and `git status` first.

| Step | State | Left to do |
|---|---|---|
| [500](docs/pillars/P-5-look-and-feel/slices/S-500-misfits/tasks.md) task 11 | built, `agent/s500colours` at `b75bc84f`, reported | no quick tier has run on it: it goes in with 496 task 3, one record of the corpus and one quick tier behind both |
| [496](docs/pillars/P-5-look-and-feel/slices/S-496-theme-materials/tasks.md) task 3 | with a worker, `agent/s496themes`: four commits, its quick tier is running | then it is put together with 500 task 11 (both edit the pack's `SOURCE.md`, 72 pictures after both, and `tests/test_theme_colours.py`) |
| [504](docs/pillars/P-5-look-and-feel/slices/S-504-dungeon-light/tasks.md) task 1 | with a worker, `agent/s504file` at `0f863c27`: recorded again on master, its last two test files are running | it lands first of the three, since it moves the corpus of every dungeon; read a built file's light with `leadcheck\lights\pick\check504.py`; task 2 is the owner's |
| [493](docs/pillars/P-5-look-and-feel/slices/S-493-roofs-match-walls/tasks.md), [494](docs/pillars/P-5-look-and-feel/slices/S-494-stone-edges/tasks.md), [497](docs/pillars/P-5-look-and-feel/slices/S-497-picked-shapes/tasks.md), [502](docs/pillars/P-5-look-and-feel/slices/S-502-doorways-and-halls/tasks.md) | the new tasks' cards are checked against the code | see "Next"; at their closes, `leadcheck\briefs\fixed_later.txt` has the items for "Fixed" |
| [499](docs/pillars/P-9-engineering/slices/S-499-opens-in-both/tasks.md) task 1 | done: 36 fresh dungeons walked in Godot | the client's three levels, after the second blind look |
| [488](docs/pillars/P-5-look-and-feel/slices/S-488-rough-walls/tasks.md) | tasks 4 and 5 merged | look 488.1 is held until the rock doorways (step 502) are in: they change its halls |
| Phase 5 | paused at its step 5; it holds the five paths in `AGENTS.md` | the release's work in those files |

## Next
1. As places come free (three workers at most, two of them testing), in this order: 497 task 16 (sheets for a pick, no
   tests; started); 497 task 11 (the rail); 500 task 15, 494 task 11 and 502 task 9 on one branch once 496 task 3 is in;
   493 task 7, 500 task 16 and 497 task 18 on one branch, with the small change under a drop's door ([the trial](docs/acceptance/RESULTS-2026-12-26-trial.md#what-the-tracing-found-besides));
   then 497 tasks 10 and 12 on one branch, 14 and 15 on the next; 504 task 3 once the light is picked;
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
