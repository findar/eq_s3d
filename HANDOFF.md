# Handoff

Written by the lead, whole each time ([`AGENTS.md`](AGENTS.md), "The lead"). History is in git.

## Written
2026-12-26, about 02:30, on master `9d081d13` plus this commit. Last batch: over `6ac2677d`, whole corpus 47 of 47,
gate 889 passed, full 9017 passed and 6 failed: four tests a change made on purpose had left behind (`5fcca166`), one
table already written, and one real fault, a slow search for each carved panel's place (`7ec82daa`).
The next batch covers everything merged after `6ac2677d`.

The target is [the first release](GOALS.md#first-release); [`ROADMAP.md`](ROADMAP.md#first-release)
has its parts. The bar for its look is [the score of real dungeons judged beside ours](docs/acceptance/RESULTS-2026-12-25-control.md): theirs 4.1 of 5, ours 3.3.

## In flight
Worktrees are in `F:\Dev Projects\eq_s3d-worktrees\`. A worker may have been cut off: read its
`git log` and `git status` first.

| Step | State | Left to do |
|---|---|---|
| [500](docs/pillars/P-5-look-and-feel/slices/S-500-misfits/tasks.md) tasks 6 and 11 | with a worker, `agent/s500colours`, scratch `s500c\` (its `driver.py` makes the four themes' stages) | the picked floors first, merged on their own; then the door frames in the wall's colour |
| [496](docs/pillars/P-5-look-and-feel/slices/S-496-theme-materials/tasks.md) tasks 6 and 3 | with a worker, `agent/s496themes`; the pictures are committed there | the four theme files; it lands as one merge |
| [504](docs/pillars/P-5-look-and-feel/slices/S-504-dungeon-light/tasks.md) task 1 | with a worker, `agent/s504file` | read a built file's light with `leadcheck\lights\pick\check504.py` before merging; task 2 is the owner's |
| The early fault look (no score) | three checkers prove the judges' marks on twelve fresh dungeons in `agent-leadbatch` (`output\blind\night1225`); the workflow is `.claude\orchestrator\look.js` | what no open task covers becomes one; then the worktree goes |
| [493](docs/pillars/P-5-look-and-feel/slices/S-493-roofs-match-walls/tasks.md), [494](docs/pillars/P-5-look-and-feel/slices/S-494-stone-edges/tasks.md) | all their code is in and tested | one look section each, once 500 task 6 is in: it changes the floors the looks show; their items go to "Fixed" by `leadcheck\briefs\fixed_later.txt` |
| [499](docs/pillars/P-9-engineering/slices/S-499-opens-in-both/tasks.md) task 1 | done: 36 fresh dungeons walked in Godot | the client's three levels, after the second blind look |
| [488](docs/pillars/P-5-look-and-feel/slices/S-488-rough-walls/tasks.md) | tasks 4 and 5 merged | look 488.1 is held until the rock doorways (step 502) are in: they change its halls |
| Phase 5 | paused at its step 5; it holds the five paths in `AGENTS.md` | the release's work in those files |

## Next
1. The owner's pick of the light, through the review session: one question, five letters, every panel as bright as
   today's, with the picked floors. How bright isn't asked ([measured](docs/pillars/P-5-look-and-feel/slices/S-504-dungeon-light/design.md#how-bright)).
2. Branches that change builds, two or three at a time; the first ready lands, the others merge master and record
   again: 497 task 11 (the rail) after 500 task 6, then 497 tasks 10 and 12; 502 tasks 3 to 5 (rock doorways) when
   none of 497 tasks 10 to 12, 500 task 11 or 504 task 1 is out; 504 task 3 once picked.
   One branch at a time lands in `packs/painted_all/`. 492 task 1 only when none is out.
3. A batch over them, the second blind look (498 task 4) and the closes.
4. Workers' briefs: `F:\Dev Projects\eq_s3d-scratch\leadcheck\briefs\*.full.md`; `python -B base.py <brief>` there puts
   in master's hash. Every card is checked against the code. A worker also runs the slow tests its change can leave behind
   ([`LESSONS.md`](docs/LESSONS.md), "The quick tier is not the full suite").

## Waiting on the owner
Which light the dungeons get ([504 task 2](docs/pillars/P-5-look-and-feel/slices/S-504-dungeon-light/cards/02-pick.md)): the pictures are being drawn.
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
