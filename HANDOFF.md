# Handoff

Written by the lead, whole each time ([`AGENTS.md`](AGENTS.md), "The lead"). History is in git.

## Written
2026-12-24, after the merge of step 487 (`e0a0233f`). Last batch: over `54aec35e`, fast corpus
38 of 38, gate 889 passed, full 8555 passed and 1 failed (the texture timing test, P-9-46: it
fails under load and passes alone). Since the batch: step 487, which still owes a gate and a
full run.

## In flight
| Step | State | Waits on |
|---|---|---|
| Phase 5 | paused at its step 5; it holds the five paths in `AGENTS.md` | the gap work below, then its step 5 |
| Step 483, accepted packs on the site | tasks 1 to 6 and 8 merged; task 7: the smoke run's two pack checks are off by default, never run (`--pack-checks`) | task 7's proof (below); look 483.1; a batch; then its close |
| Step 487, ossuary walls and stone cornice | merged; three `Behaviour:` commits | a batch; looks 487.1 to 487.3 |
| P-9-46, the timing test | a worker on `agent/p946` | its cause and proof |
| Step 488, rough walls | being drafted on `agent/roughopen`, not opened yet | the lead's read |

## Next
1. Merge P-9-46's fix, then one batch (gate and full) over it and step 487.
2. Read step 488's draft, rule on its questions, open it (Priority 1; it needs paths phase 5
   holds, allowed in this gap). Walls lean in only, mines too; it closes P-7-202.
3. The rest of the gap work, by priority: the jog trial P-5-350, the five themes' own
   materials P-5-407, the Kenney pack's removal, P-7-201.
4. Then phase 5 step 5 (the owner's choice), before the four steps `GOALS.md` names.
5. The painted pack's next update: the tomb's five bone and trim pictures, being painted; read
   it before it goes out. `python scripts/pack_ledger.py packs/painted_all` says what is stale.

## Waiting on the owner
- Looks: [`docs/acceptance/LOOKS.md`](docs/acceptance/LOOKS.md): 483.1 (a painted zone on the
  site), 487.1 to 487.3 (an ossuary), 427.1, 427.3, 426.2 (the last three wait on held-file
  fixes or his local server). The review session brings them, with links.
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
- Priority 3 says no new look-and-feel slice opens while 10 or more looks wait; 7 wait now.

## Do not
- Edit the painted-liquids slices (419, 421): another session owns them.
- Open `generators/room_layouts.py` for look fixes (P-5-351, S-426 task 5, S-427 task 6)
  outside a slice the lead opened for the gap: phase 5 holds it.
- Merge a branch from the art session without checking its fixture diff.
- Switch on the smoke run's pack checks before they have run once: a fault there stops the
  site deploying, and the owner's looks need every push deployed.
- Edit a waiting row in `OPEN.md` without running `python scripts/roadmap_slices.py --write`.
- Start any test run outside `scripts/heavy.py run`. Re-record the corpus in a `Move:`.
