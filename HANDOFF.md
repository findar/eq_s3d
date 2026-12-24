# Handoff

Written by the lead, whole each time ([`AGENTS.md`](AGENTS.md), "The lead"). History is in git.

## Written
2026-12-24, on master `361d2ec5`. Last batch: over `b9accc1c`, fast corpus 38 of 38, gate 889
passed, full 8578 passed and 1 failed (`test_dense_trees_add_at_most_3s`, 3.11 s against 3 s;
both tree timing tests pass alone). P-9-46 passed in that run and is closed. Since the batch: one
picture in the painted pack (170 pack tests passed).

## In flight
| Step | State | Waits on |
|---|---|---|
| Phase 5 | paused at its step 5; it holds the five paths in `AGENTS.md` | the gap work below, then its step 5 |
| Step 483, accepted packs on the site | task 11 (a doorway's two sides step alike) on `agent/s483frame`: fix read and accepted, a smear on wide stones added, recording now | its merge; look 483.2; task 7's proof (below); a batch; then its close |
| Step 487, ossuary walls | tasks 1 to 3 and 6 in the batch; looks 487.2 and 487.4 passed. 487.1 failed (skulls too big beside a player): task 7 is the art session's, on `agent/s487skulls`. 487.3 failed (the band breaks round the room and distorts at corners; its picture is fine): task 8, not started | tasks 7 and 8, new pictures for the three walls, looks 487.1 and 487.3 again, a batch, then its close |
| Step 488, rough walls | tasks 1 and 2 merged; task 3 (natural walls lean in) on `agent/s488relief`, code written, no report yet | the lead's read; it records after step 483 task 11 and step 487 task 7 |

## Next
1. Merge step 483 task 11, then step 487 task 7, then step 488 task 3. Each merges master before
   it records, one at a time: they change the same goldens.
2. Step 487 task 8 (the band's shape, in `generators/mesh/rooms.py`): start it once step 483
   task 11 has merged, which edits the same file.
3. Step 488 tasks 4 and 5, its look, then a batch over both steps.
4. The rest of the gap work, by priority: the jog trial P-5-350, the five themes' own
   materials P-5-407, the Kenney pack's removal, P-7-201.
5. Then phase 5 step 5 (the owner's choice), before the four steps `GOALS.md` names.
6. If a tree timing test fails in the next batch too, give it P-9-46's fix (`73ab571c`): scale
   the reading by a reference job, keep the budget.

## Waiting on the owner
- Looks: [`docs/acceptance/LOOKS.md`](docs/acceptance/LOOKS.md): 487.1 and 487.3
  again once step 487 tasks 7 and 8 and the new pictures are in;
  427.1, 427.3, 426.2 (these wait on held-file fixes or his local server). 483.2 joins when
  step 483 task 11 merges. The review session brings them, with links.
- Step 483 task 7: installing Playwright under `F:\Dev Projects\eq_s3d-scratch` is agreed, but
  auto mode blocked the worker that would install it and switch the checks on. Asked again.
- Items for review go to the owner through a separate review session that asks in dialogs.

## For the owner
Decisions not yet in [`GOALS.md`](GOALS.md):
- The Kenney pack goes entirely, liquid looks included. Accepted packs become the default now
  that phase 4d has ended; a theme with no pack then: undecided.
- Rough walls are Priority 1 work in this gap: natural walls, lean in only, rooms and
  corridors, ceilings unchanged.
- Priority 4 names P-3-1, the prompt-to-client loop; that item closed on 2026-12-24.
- The colour grade stays; colours are fixed row by row when a look fails.
- Priority 3 says no new look-and-feel slice opens while 10 or more looks wait; 4 wait now.

## Do not
- Edit the painted-liquids slices (419, 421): another session owns them.
- Open `generators/room_layouts.py` for look fixes (P-5-351, S-426 task 5, S-427 task 6)
  outside a slice the lead opened for the gap: phase 5 holds it.
- Merge a branch from the art session without checking its fixture diff.
- Switch on the smoke run's pack checks before they have run once: a fault there stops the
  site deploying, and the owner's looks need every push deployed.
- Edit a waiting row in `OPEN.md` without running `python scripts/roadmap_slices.py --write`.
- Start any test run outside `scripts/heavy.py run`. Re-record the corpus in a `Move:`.
