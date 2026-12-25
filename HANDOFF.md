# Handoff

Written by the lead, whole each time ([`AGENTS.md`](AGENTS.md), "The lead"). History is in git.

## Written
2026-12-25, on master `25b40eb6`. Last batch: over `b9accc1c`, fast corpus 38 of 38, gate 889
passed, full 8578 passed and 1 failed (`test_dense_trees_add_at_most_3s`, 3.11 s against 3 s;
it passes alone). Every merge since then owes a batch. GitHub's Tests run is green up to
`f5fcc1f9` and its Install run on `31846766`; look at both after every push.

The target is [the first release](GOALS.md#first-release), set by the owner on 2026-12-25.
[`ROADMAP.md`](ROADMAP.md#first-release) has its parts, each with a proof and its slices. More
than three slices are open at once on purpose: the owner asked for independent pieces that
workers take side by side, and their files don't meet.

## In flight
| Step | State | Waits on |
|---|---|---|
| [489](docs/pillars/P-2-traversable/slices/S-489-closed-rooms/tasks.md), closed rooms | task 2, the doorway fix, on `agent/s489doors` | |
| [490](docs/pillars/P-9-engineering/slices/S-490-true-trackers/tasks.md), true trackers | tasks 1 and 2 done; the rules and the design written | a batch, then its close |
| [491](docs/pillars/P-9-engineering/slices/S-491-first-install/tasks.md), first install | task 1 done, green on GitHub | a worker for task 3 (what is early says so), a small job |
| [493](docs/pillars/P-5-look-and-feel/slices/S-493-roofs-match-walls/tasks.md), roofs match walls | tasks 1 and 5 on `agent/s493roofs` | |
| [498](docs/pillars/P-5-look-and-feel/slices/S-498-blind-look/tasks.md), blind look | task 1 on `agent/s498stills` | |
| [488](docs/pillars/P-5-look-and-feel/slices/S-488-rough-walls/tasks.md), rough walls | task 4 merged | a worker for task 5 (docs), then the owner's look |
| 483 and 487 | all looks passed, but for the band at corners (P-5-411, now step 497) | a batch, then their closes |
| Phase 5 | paused at its step 5; it holds the five paths in `AGENTS.md` | the first release's work in those files |

## Next
`python scripts/task_status.py --ready` lists what can start, by priority. The order here:
1. 493 and 498 first, before the Priority 0 tasks: the sheets the owner picks from (496, 497)
   need both, and that is the longest chain to the release.
2. 491 task 3 with 488 task 5 (one small worker); then 492 tasks 1 and 3, 495 task 1, 494 tasks
   3 and 4, as workers come free. 489 task 2 and 493 both re-record the corpus: whichever is
   ready first goes in first, the other merges master, then records.
3. A batch (fast corpus, gate, full) over everything since `b9accc1c`, when the owner is away
   and no worker tests. Then the closes of 483 and 487.
4. Outside the release: the jog trial P-5-350, P-7-201, P-5-408; the painted packs as the
   default with the Kenney pack's removal. Then phase 5 step 5, the owner's choice.

## Waiting on the owner
- Asked in dialogs on 2026-12-25, through the review session: the licence, levels in games that
  are sold, the name on the copyright line, the mushrooms, and the rock painted as set stones
  (P-5-418). No licence file is written before the answers.
- To ask with the next questions: drop step 408's look (nothing was built), drop step 437's
  question (the list has been in use for ten days), and close 419 and 421 (their liquids were
  approved on 2026-12-15).
- Looks: [`docs/acceptance/LOOKS.md`](docs/acceptance/LOOKS.md): 427.1 and 426.2, which wait on
  held-file fixes, and 427.3's throne.

## For the owner
Not yet in [`GOALS.md`](GOALS.md): Priority 4 names P-3-1, which closed on 2026-12-24.

## Do not
- Edit the painted-liquids slices (419, 421): another session owns them.
- Open `generators/room_layouts.py` for look fixes outside a slice the lead opened for the gap.
- Merge a branch from the art session without checking its fixture diff.
- Start any test run outside `scripts/heavy.py run`. Re-record the corpus in a `Move:`.
- Delete `F:\Dev Projects\eq_s3d-scratch\evaldraw` before step 498 closes: its cards, and those
  of 489, 493 and 494, read it.
