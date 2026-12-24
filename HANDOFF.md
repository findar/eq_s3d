# Handoff

Written by the lead, whole each time ([`AGENTS.md`](AGENTS.md), "The lead"). History is in git.

## Written
2026-12-23 (late), master `0aed8799`. Last batch: over `9d5d6f83`, fast corpus 38 of 38, gate
889 passed, full 8458 passed and 1 failed (the texture gallery, stale from the fortress floor;
regenerated in `4d5e630b`, its file then passed). Not yet covered by a batch: step 482
(`66b7eab5`), step 484 (the merge before `0aed8799`), the gallery fix, docs.

## In flight
| Step | State | Waits on |
|---|---|---|
| Phase 4d | steps 1 to 5 closed (476, 477, 478, 481); step 6 merged as step 484, tasks 1 to 3 done | the next batch, then its close (task 4, fresh full corpus); then steps 7 and 8 |
| Step 482, tomb roof slabs | merged; the drawn ceiling is lighter than the walls | the art session's `Behaviour:` commit, ceiling row `[72, 70, 68]`; then the batch, its close, look TC.1 |
| Step 480, brief structure for bone walls and trims | the art session's branch `agent/s480brief`, a byte-same painter split | its hand-over: master merged in, fast corpus line, hash proof in the commit body |
| Painted pack update (52 pictures) | the art session prepares it after the ceiling colour lands | read it before it goes out; standing approval covers accepted pictures only |

## Next
1. Merge step 480 and the step 482 colour commit when handed over; check the fixture diff of
   each (480 moves no build; the colour moves the three tomb cases, the snapshot, one pin).
2. One batch over everything above, then close 484 and 482. Regenerate nothing by hand: a
   theme row change needs `python scripts/texture_gallery.py` in its own commit.
3. Open phase 4d step 7 (the checks) and step 8 (the brief reads theme files), one at a time.
   S-481's archive decision 10 and S-484's Notes list what step 7 still finds in quotes.
4. Open step 483, Priority 3: the site link setting for committed packs
   (`builder.pack_folders()` reads only `packs/fixture` unless `EQ_S3D_PACKS` is set), a test
   that fails when a theme changed under an accepted picture, a 12-zone baseline page.
5. Close S-347 (task 4); its questions were answered.
6. After phase 4d, before phase 5's next step: rough walls with P-7-202 (mine gallery walls),
   the jog trial P-5-350, the five themes' own materials P-5-407, the Kenney pack's removal.

## Waiting on the owner
- Looks: [`docs/acceptance/LOOKS.md`](docs/acceptance/LOOKS.md) (15 sections) and one sitting
  of it, [`docs/acceptance/SITTING.md`](docs/acceptance/SITTING.md). 224.1 needs a moving eye.
- TC.1 was walked by a cloud session (`docs/acceptance/RESULTS-2026-12-24.md`): slabs pass,
  colour fails. Not his verdict yet; ask after the colour commit.
- Not asked yet: whether the colour grade (`conformance.grade` makes smooth pictures warmer
  than jointed ones) gets its own work; whether a mine wall's outline may step out as well as
  in (P-7-202), given the rough walls lean in only.
- Items for review go to the owner through a separate review session that asks in dialogs.

## For the owner
Decisions not yet in [`GOALS.md`](GOALS.md):
- The Kenney pack goes entirely, liquid looks included. Accepted packs are shown through a
  link setting and become the default when phase 4d ends; a theme with no pack then: undecided.
- Rough walls are Priority 1 work in the gap after phase 4d: natural walls, lean in only,
  rooms and corridors, ceilings unchanged.
- Priority 3 says no new look-and-feel slice opens while 10 or more looks wait; 15 wait.
  P-5-407 and P-5-351 are filed, not opened.

## Do not
- Edit the painted-liquids slices (419, 421): another session owns them.
- Open `generators/room_layouts.py` for look fixes (P-5-351, S-426 task 5, S-427 task 6):
  phase 5 holds it. `generators/semantics.py` is free again (P-7-201 can be opened).
- Merge a branch from the art session without checking its fixture diff. No art pack changes
  a default build before phase 4d ends.
- Edit a waiting row in `OPEN.md` without running `python scripts/roadmap_slices.py --write`.
- Start any test run outside `scripts/heavy.py run`.
- Re-record the corpus in a `Move:`.
