# Handoff

Written by the lead, whole each time ([`AGENTS.md`](AGENTS.md), "The lead"). History is in git.

## Written
2026-12-23, master `79d1fe56`. Last batch: over `f84b49e8`, gate 889 passed, full 8442 passed
(3 failed and pass alone: the timing test P-9-46, a deadline in `test_eqmap.py`, and a stale
roadmap table since fixed). Not yet covered by a batch: nothing but docs.

## In flight
| Step | State | Waits on |
|---|---|---|
| Phase 4d | steps 1 to 4 closed (476, 477, 478); at the plan's stop point after step 4 | step 5, opened as step 481 |
| Art session's `agent/themefix` | local, unmerged: the fortress floor and the tomb ceiling, one `Behaviour:` commit each | its hand-over with the list of builds that move |
| Art session's step 480 | not branched yet: the brief's structure for trims, bones and surrounds | its branch |

## Next
1. Merge `agent/themefix` when handed over: check that only fortress and tomb builds move.
2. Open step 481 (phase 4d step 5: a default row for each table keyed by theme under `rules/`).
   Check origin for a change to the `rules/` format first. S-478 decision 22: the default
   Archetype must reach `semantics.ARCHETYPES` before `generators.districts` builds its tables.
3. S-459 task 11 (a mine gallery's walls and floor read dug). Ready; its files are not held.
4. The 54 slices with only their close left: close them as bookkeeping (the "mark fixed" lines
   are relaxed; the items stay as they are). S-413 closes with nothing filed. The six slices
   whose looks passed today (455, 406, 62, 417, 378, 126) and S-401 close the same way.
5. New slices, Priority 3, after step 481 is out: accepted art packs committed under `packs/`
   and shown on the site through a link setting; a test that fails when a theme changed under
   an accepted picture; a baseline page of 12 zones, one per dungeon theme.

## Waiting on the owner
- Looks: [`docs/acceptance/LOOKS.md`](docs/acceptance/LOOKS.md) (15 sections) and one sitting
  of it, [`docs/acceptance/SITTING.md`](docs/acceptance/SITTING.md). 224.1 needs a moving eye.
- The step 347 suggestions in `docs/acceptance/RESULTS-2026-12-23-pm.md` are drafts he has
  not confirmed.
- Items for review go to the owner through a separate review session that asks in dialogs.

## For the owner
Decisions of 2026-12-23 not yet in [`GOALS.md`](GOALS.md):
- The Kenney pack goes entirely, liquid looks included. Accepted pipeline packs are committed
  now and shown through a link setting; they become the default when phase 4d ends. What a
  theme with no accepted pack defaults to then is not settled.
- Rough walls open as Priority 1 work in the gap after phase 4d and before phase 5's next
  step: natural walls at half the texture scale, leaning in only, rooms and corridors, all
  natural walls, ceilings unchanged.
- The temple's walls stay at 10 rows. The fortress floor becomes worn flagstone and the tomb's
  ceiling long roof slabs, during phase 4d.
- Five themes draw the same plain dungeon wall, floor and frieze, so they will look alike in
  their materials whatever is painted. Whether they get their own is not asked yet.

## Do not
- Edit the painted-liquids slices (419, 421): another session owns them. S-424's design and
  requirements still say the liquid tables are code; only its task 1 card was amended.
- Open `generators/semantics.py` or `generators/room_layouts.py` for look fixes (P-7-201,
  S-426 task 5, S-427 task 6): phase 4d and phase 5 hold them.
- Merge a branch from the art session ("Fable Evaluation") without checking its moved-file
  rule in the fixture diff. No art pack changes a default build before phase 4d ends.
- Edit a waiting row in `OPEN.md` without running `python scripts/roadmap_slices.py --write`.
- Start a quick tier beside another test run: wrap every test run in `scripts/heavy.py run`.
- Re-record the corpus in a `Move:`; phase 4d has had re-records only from `Behaviour:`
  commits between its steps (the look fixes, the panel bond, the mine galleries).
