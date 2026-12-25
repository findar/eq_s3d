# Handoff

Written by the lead, whole each time ([`AGENTS.md`](AGENTS.md), "The lead"). History is in git.

## Written
2026-12-24, on master `669bc00f`. Last batch: over `b9accc1c`, fast corpus 38 of 38, gate 889
passed, full 8578 passed and 1 failed (`test_dense_trees_add_at_most_3s`, 3.11 s against 3 s;
it passes alone). Every merge since then owes a batch. GitHub's Tests run had been red on lint
all day; it is green since `ea7b0e21`. Look at it after every push.

## In flight
| Step | State | Waits on |
|---|---|---|
| Phase 5 | paused at its step 5; it holds the five paths in `AGENTS.md` | the gap work below, then its step 5 |
| Step 483, accepted packs on the site | tasks 7 and 11 merged; the pack checks pass on every deploy | look 483.2; a batch; then its close |
| Step 487, ossuary walls | tasks 7 (skull sizes, with new pictures in the pack) and 8 (one level stone band, brick above it, lintels through it) merged; looks 487.2 and 487.4 passed | looks 487.1 and 487.3 again; a batch; then its close |
| Step 488, rough walls | task 4 (8 u corridor sections, cut outer corners) is recording on `agent/s488relief`. Task 3 (leaning or jutting room walls) is held: tried up to 7 u deep in the viewer, the shapes hardly show, while the painted pack makes flat walls read as rock | the owner's answer on dropping task 3; then tasks 5 and 6 |

## Next
1. Merge step 488 task 4 when its quick tier passes.
2. A batch (fast corpus, gate, full) over everything since `b9accc1c`, then the closes of steps
   483 and 487 once their looks pass.
3. Step 488 task 5 and its look, with the painted pack. If the owner drops task 3, mark it `[~]`
   and amend requirements 1, 2 and 6.
4. The rest of the gap work, by priority: the jog trial P-5-350, the painted packs as the
   default with the Kenney pack's removal, the five themes' own materials P-5-407, P-7-201,
   P-5-408.
5. Then phase 5 step 5 (the owner's choice), before the four steps `GOALS.md` names.
6. If a tree timing test fails in the next batch too, give it P-9-46's fix (`73ab571c`): scale
   the reading by a reference job, keep the budget.

## Waiting on the owner
- Looks: [`docs/acceptance/LOOKS.md`](docs/acceptance/LOOKS.md): 483.2, 487.1 and
  487.3 are ready;
  427.1, 427.3, 426.2 (these wait on held-file fixes or the owner's local server). The review
  session brings them, with links.
- Whether to drop step 488 task 3 (above). Recommended: drop it.
- Items for review go to the owner through a separate review session that asks in dialogs.

## For the owner
Decisions not yet in [`GOALS.md`](GOALS.md):
- The Kenney pack goes entirely, liquid looks included. Accepted packs become the default now
  that phase 4d has ended; a theme with no pack then: undecided.
- Rough walls are Priority 1 work in this gap: natural walls, lean in only, rooms and
  corridors, ceilings unchanged.
- Priority 4 names P-3-1, the prompt-to-client loop; that item closed on 2026-12-24.
- The colour grade stays; colours are fixed row by row when a look fails.
- Priority 3 says no new look-and-feel slice opens while 10 or more looks wait; 5 wait now.

## Do not
- Edit the painted-liquids slices (419, 421): another session owns them.
- Open `generators/room_layouts.py` for look fixes (P-5-351, S-426 task 5, S-427 task 6)
  outside a slice the lead opened for the gap: phase 5 holds it.
- Merge a branch from the art session without checking its fixture diff.
- Edit a waiting row in `OPEN.md` without running `python scripts/roadmap_slices.py --write`.
- Start any test run outside `scripts/heavy.py run`. Re-record the corpus in a `Move:`.
