# Handoff

Written by the lead, whole each time ([`AGENTS.md`](AGENTS.md), "The lead"). History is in git.

## Written
2026-12-25, on master `0477cb8a`. Last batch: over `b9accc1c`, fast corpus 38 of 38, gate 889
passed, full 8578 passed and 1 failed (`test_dense_trees_add_at_most_3s`, 3.11 s against 3 s;
it passes alone). Every merge since then owes a batch. GitHub's Tests run is green up to
`6c871944` and its Install run on `0477cb8a`; look at both after every push.

The target is [the first release](GOALS.md#first-release), set by the owner on 2026-12-25.
[`ROADMAP.md`](ROADMAP.md#first-release) has its parts, each with a proof and its slices. More
than three slices are open at once on purpose: the owner asked for independent pieces that
workers take side by side, and their files don't meet. Every open card was tried against the
code on 2026-12-25 and put right, so a worker can take one as it stands.

## In flight
| Step | State | Waits on |
|---|---|---|
| [489](docs/pillars/P-2-traversable/slices/S-489-closed-rooms/tasks.md), closed rooms | task 2, the doorway fix, on `agent/s489doors`: corpus recorded, tests left | |
| [493](docs/pillars/P-5-look-and-feel/slices/S-493-roofs-match-walls/tasks.md), roofs match walls | tasks 1 and 5 on `agent/s493roofs`: task 1 recording | |
| [497](docs/pillars/P-5-look-and-feel/slices/S-497-picked-shapes/tasks.md), picked shapes | tasks 1 and 4, two sheets of five, on `agent/s497sheets` | then the owner's picks |
| [498](docs/pillars/P-5-look-and-feel/slices/S-498-blind-look/tasks.md), blind look | task 1 merged | a worker for task 2 |
| [490](docs/pillars/P-9-engineering/slices/S-490-true-trackers/tasks.md), true trackers; [491](docs/pillars/P-9-engineering/slices/S-491-first-install/tasks.md), first install | the work is merged | a batch, then their closes; 490 also needs 419 and 421 settled |
| [488](docs/pillars/P-5-look-and-feel/slices/S-488-rough-walls/tasks.md), rough walls | tasks 4 and 5 merged | the owner's look, asked once 493's roofs are in: the mine's roof changes |
| 483 and 487 | all looks passed, but for the band at corners (P-5-411, now step 497) | a batch, then their closes |
| Phase 5 | paused at its step 5; it holds the five paths in `AGENTS.md` | the first release's work in those files |

## Next
`python scripts/task_status.py --ready` lists what can start, by priority. The order here:
1. Look and feel, one branch at a time in the files the builds come from, two tasks a branch:
   494 tasks 1 and 2 (after 493), 494 tasks 3 and 4, 493 task 6 with 489 task 3, 489 task 4, 494
   task 8. This goes before Priority 0's tasks: it is the longest chain to the release.
2. Beside it, one at a time: 498 task 2, 499 task 1, 495 task 1, 492 task 3; 492 task 1 once no
   behaviour branch is out (it marks 25 test files), then 6, 5 and 2. 496 task 1 after 493.
3. A corpus record is taken by one branch at a time: the first ready goes in, the other merges
   master, then records again.
4. A batch (fast corpus, gate, full) over everything since `b9accc1c`, when the owner is away
   and no worker tests. Then the closes of 483, 487, 490 and 491.
5. Outside the release: the jog trial P-5-350, P-7-201, P-5-408; the painted packs as the
   default with the Kenney pack's removal. Then phase 5 step 5, the owner's choice.

## Waiting on the owner
- Asked in dialogs on 2026-12-25, through the review session: the licence, levels in games that
  are sold, the name on the copyright line, the mushrooms, and the rock painted as set stones
  (P-5-418). No licence file is written before the answers.
- To ask with the next questions: drop step 408's look (nothing was built), drop step 437's
  question (the list has been in use for ten days), and close 419 and 421 (their liquids were
  approved on 2026-12-15). The two sheets of step 497 go with them.
- Looks: [`docs/acceptance/LOOKS.md`](docs/acceptance/LOOKS.md): 427.1 and 426.2, which wait on
  held-file fixes, 427.3's throne, and 488.1.

## For the owner
Not yet in [`GOALS.md`](GOALS.md): Priority 4 names P-3-1, which closed on 2026-12-24.

## Do not
- Edit the painted-liquids slices (419, 421): another session owns them.
- Open `generators/room_layouts.py` for look fixes outside a slice the lead opened for the gap.
- Merge a branch from the art session without checking its fixture diff.
- Start any test run outside `scripts/heavy.py run`. Re-record the corpus in a `Move:`.
- Delete `F:\Dev Projects\eq_s3d-scratch\evaldraw` before step 498 closes: it holds the first
  look's twelve zones and the kit that counts their faults ([step 494's design](docs/pillars/P-5-look-and-feel/slices/S-494-stone-edges/design.md)).
