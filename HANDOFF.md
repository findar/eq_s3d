# Handoff

Written by the lead, whole each time ([`AGENTS.md`](AGENTS.md), "The lead"). History is in git.

## Written
2026-12-23, master `56a33283`. Last batch: over `58846d34`, gate 889 passed, full 8397 passed
(1 failed, the timing test P-9-46, and passes alone). Not yet covered by a batch: step 479's
merge `56a33283`.

## In flight
| Step | State | Waits on |
|---|---|---|
| 478 theme flags (phase 4d step 4) | worker on `agent/s478`, tasks 1 and 2 | its report; then tasks 3 to 8, one merge |
| 479 brief structure for vaults | merged `56a33283` | the next batch, then its PLAN and Done rows and its close |
| 459 hall variety, task 10 | worker on `agent/s459mine` (a `Behaviour:` change) | its report, the merge, the batch, then look 459.3 |
| 417 rule editor, task 6 | worker on `agent/s417save` | its report, the merge, then look 417.3 |
| Leftover closes | a worker in the main checkout, one commit a slice | its report; verify, push |

## Next
1. Verify and merge what the four workers bring; one batch over all of it.
2. Step 478 tasks 3 to 8, then its close: a fresh session runs the whole corpus and the commit
   check over phase 4d so far (the plan's stop point is a report, not a wait).
3. Phase 4d step 5 as step 480, opened after the art session's theme changes are in (below).

## Waiting on the owner
- Looks: the running list, [`docs/acceptance/LOOKS.md`](docs/acceptance/LOOKS.md), and one
  sitting of it, [`docs/acceptance/SITTING.md`](docs/acceptance/SITTING.md). New since
  2026-12-23: PB.2 and PB.3 (rewritten), and the five fixed looks 455.1, 455.3, 378.1, 401.1,
  406.3.
- Items for review go to the owner through a separate review session that asks in dialogs.

## For the owner
Decisions of 2026-12-23 not yet in [`GOALS.md`](GOALS.md):
- The Kenney pack goes entirely (pictures and code path, the liquid looks made from it too),
  after phase 4d ends and once a pipeline-made pack committed to the repo is good enough to be
  the default. Which of the two gates it if they come apart is not settled.
- Rough walls (half the texture scale for natural walls, walls that lean in) open as
  Priority 1 work after phase 4d. Scope: `.claude/orchestrator/reports/` on the lead's machine.
- The temple's walls stay at 10 rows of stone. The fortress floor becomes worn flagstone and
  the tomb's ceiling long roof slabs, both during phase 4d.
- In a default build no tomb or wizard's lair wall gets a carved panel: the library's wall
  picture has no courses. Not filed apart; it goes with the Kenney pack.

## Do not
- Edit the painted-liquids slices (419, 421): another session owns them.
- Open `generators/room_layouts.py` for the throne-room fixes (S-426 task 5, S-427 task 6):
  phase 5 holds it and is paused until phase 4d ends.
- Merge a branch from the art session ("Fable Evaluation") without checking its moved-file
  rule in the fixture diff; after step 478 merges it brings the fortress floor and the tomb
  ceiling as one `Behaviour:` commit each.
- Start a quick tier beside another test run: wrap every test run in `scripts/heavy.py run`.
- Re-record the corpus in a `Move:`; phase 4d has had re-records only from `Behaviour:`
  commits between its steps (the look fixes, the panel bond).
