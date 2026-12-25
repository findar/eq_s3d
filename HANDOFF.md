# Handoff

Written by the lead, whole each time ([`AGENTS.md`](AGENTS.md), "The lead"). History is in git.

## Written
2026-12-25, on master `901adad1`. Last batch: over `b9accc1c`, fast corpus 38 of 38, gate 889
passed, full 8578 passed and 1 failed (`test_dense_trees_add_at_most_3s`, 3.11 s against 3 s;
it passes alone). Every merge since then owes a batch. GitHub's Tests run is green on
`901adad1`; look at it after every push.

On 2026-12-24 the owner asked how clear the goals, the slices and the tests are, then left the
choice of work to the lead. Twelve random dungeons, blind judges and four checkers found what
steps 489 to 493 fix. That is more than three open slices at once, on purpose: they repair how
the project tells whether it is right, and share no files.

## In flight
| Step | State | Waits on |
|---|---|---|
| [Step 489](docs/pillars/P-2-traversable/slices/S-489-closed-rooms/tasks.md), closed rooms | task 1 starts now | task 2: step 488 task 4 merged (both re-record the corpus) |
| [Step 490](docs/pillars/P-9-engineering/slices/S-490-true-trackers/tasks.md), true trackers | task 1 starts now | task 2 is the lead's |
| [Step 491](docs/pillars/P-9-engineering/slices/S-491-first-install/tasks.md), first install | task 1 next | a free worker |
| [Step 492](docs/pillars/P-9-engineering/slices/S-492-honest-runs/tasks.md), honest runs | tasks 1 and 3 next | a free worker |
| [Step 493](docs/pillars/P-5-look-and-feel/slices/S-493-roofs-match-walls/tasks.md), roofs match walls | queued | step 489 task 2 |
| Step 488, rough walls | task 4 on `agent/s488relief`, in its last quick tier | its merge; tasks 5 and 6 |
| Steps 483 and 487 | all looks passed, but for the band at corners (P-5-411) | a batch, then their closes |
| Phase 5 | paused at its step 5; it holds the five paths in `AGENTS.md` | the gap work, then its step 5 |

## Next
1. Merge step 488 task 4. Then, one after the other, step 489 task 2 and step 493 task 1.
2. A batch (fast corpus, gate, full) over everything since `b9accc1c`, then the closes of 483 and 487.
3. The gap work left: a general corner trim (P-5-411), the jog trial P-5-350, the painted packs as
   the default with the Kenney pack's removal, the five themes' own materials P-5-407, P-7-201, P-5-408.
4. Then phase 5 step 5 (the owner's choice), before the four steps `GOALS.md` names.

## Waiting on the owner
- Looks: [`docs/acceptance/LOOKS.md`](docs/acceptance/LOOKS.md): 427.1, 427.3 and 426.2, which
  wait on held-file fixes or the owner's local server.
- Items for review go to the owner through a separate review session that asks in dialogs.

## For the owner
Not yet in [`GOALS.md`](GOALS.md):
- No document says when the project, or a first release, is done, or whether cities and
  wilderness are part of it.
- The Kenney pack goes entirely, liquid looks included. Undecided: what a theme, a city or a
  wilderness with no painted pack draws then.
- `README.md` says the licence is MIT, and there is no licence file.
- Priority 4 names P-3-1, which closed on 2026-12-24. The colour grade stays.

## Do not
- Edit the painted-liquids slices (419, 421): another session owns them.
- Open `generators/room_layouts.py` for look fixes outside a slice the lead opened for the gap.
- Merge a branch from the art session without checking its fixture diff.
- Start any test run outside `scripts/heavy.py run`. Re-record the corpus in a `Move:`.
- Delete `F:\Dev Projects\eq_s3d-scratch\evaldraw` before steps 489 and 493 close: their cards read it.
