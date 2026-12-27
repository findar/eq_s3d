# Handoff

Written by the lead, whole each time ([`AGENTS.md`](AGENTS.md), "The lead"). History is in git.

## Written
2026-12-27, about 01:10, on master with `agent/oldstock` in. Last batch: over `6ac2677d`, whole corpus 47 of 47,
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
| 497 tasks 10, 12, 19 and 500 task 17 | blocks, platforms, pillars, the ruin's roof and nine liquids, merged in `fdff20fa` | in the next batch |
| 493 task 8, 494 task 13 | roof strips, stair undersides, sills, stair rails, twin doorways, merged in `2d7c8286` | in the next batch |
| 497 tasks 14 and 15 | stone round every drop, step fronts, timber posts, iron frames, merged in `62cb4674` | in the next batch |
| [492](docs/pillars/P-9-engineering/slices/S-492-honest-runs/tasks.md) tasks 1 and 6 | timed tests are marked and run alone; `python scripts/tier.py quick`, `gate` or `full` runs a tier whole and takes the lock itself | in the next batch; tasks 2 and 5 are ready after it |
| The unused stock textures | 77 of 117 gone | in the next batch |
| [A look for faults](docs/acceptance/RESULTS-2026-12-27-faults.md) | done on twelve fresh dungeons of `62cb4674`: 21 of 144 pictures show a proven fault, 30 the time before | [502 task 10](docs/pillars/P-5-look-and-feel/slices/S-502-doorways-and-halls/cards/10-mouths.md) and [497 task 21](docs/pillars/P-5-look-and-feel/slices/S-497-picked-shapes/cards/21-platform-slips.md) are merged; the batch runs over them |
| [496](docs/pillars/P-5-look-and-feel/slices/S-496-theme-materials/tasks.md) | the four picked themes are in (`d731f7fb`) | its close (task 4), after the batch |
| [499](docs/pillars/P-9-engineering/slices/S-499-opens-in-both/tasks.md) task 1 | done: 36 fresh dungeons walked in Godot | the client's three levels, after the second blind look |
| [488](docs/pillars/P-5-look-and-feel/slices/S-488-rough-walls/tasks.md) | tasks 4 and 5 merged | look 488.1 is re-pointed by 502 task 6: the rock doorways are in |
| Phase 5 | paused at its step 5; it holds the five paths in `AGENTS.md` | the release's work in those files |

## Next
1. The batch over `00a9568c` (2026-12-27): corpus 47 of 47 and gate 889 clean; full 9610 passed, 1 failed, mended by [492 task 5](docs/pillars/P-9-engineering/slices/S-492-honest-runs/tasks.md), which also makes every run draw the same random cases. GitHub now runs the whole suite each night and on a pushed `batch-*` tag: its first run, over `1b5b1fda`, passed 9567 tests with none failed; two corpus cases differ there by the machine, being looked into. A batch here now needs only the whole corpus, the `timed` tests and the 60 that need an install. The next one runs over that and [505 task 1](docs/pillars/P-5-look-and-feel/slices/S-505-rock-rooms/tasks.md).
2. 40 stock textures stay in `assets/textures/kenney-retro-fantasy/`.
   They go once cities and open country are painted: both still draw them, and some geometry reads them.
   [Readings of the waiting looks](docs/acceptance/RESULTS-2026-12-27.md) by a cloud session, not the owner's answers: the mine's halls (488.1) read dug;
   both throne looks (426.2, 427.3) don't draw the eye to the throne, which stands off the middle. That goes with the throne fixes 426.2 and 427.1.
3. [The second blind look](docs/acceptance/RESULTS-2026-12-27-blind.md): six of twelve themes pass. Next is [step 505](docs/pillars/P-5-look-and-feel/slices/S-505-rock-rooms/tasks.md), bare rock that reads as a cave: tasks 1 and 2 run (`agent/s505nobox`, `agent/s505mouths`), then the owner picks a mouth; [497 task 22](docs/pillars/P-5-look-and-feel/slices/S-497-picked-shapes/tasks.md) after task 1; then the closes;
   `leadcheck\briefs\fixed_later.txt` has the items for "Fixed".
4. Workers' briefs: `F:\Dev Projects\eq_s3d-scratch\leadcheck\briefs\*.full.md` (`mk.py` there holds what they share);
   `python -B base.py <brief>` puts in master's hash. An agent that writes code, a trial's draft too, runs on Sonnet or Haiku. A branch that changes a build runs the byte pins before it is
   merged, and has a quick tier behind it: step 500 task 6 went in without one, and GitHub's run found five.

## Waiting on the owner
No question is open. The top edge of platforms is settled (2026-12-27): version a, upright stones over a thin slant, which is in as `a91ff7bc`.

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
