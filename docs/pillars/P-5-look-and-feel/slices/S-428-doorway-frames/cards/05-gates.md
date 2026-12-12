# 5 — Frames never read the Gates

Index entry: [`tasks.md`](../tasks.md) task 5.

## Goal
Batch `d805aa45`'s full run failed `test_locks_do_not_touch_geometry` (s=0, dungeon, 4 rooms, 1 lock): task 1 frames a Gate's corridor at its door end (`gate_door_ends`), so a lock changes the TER. Gates and locks are advisory and never alter geometry ([`AGENTS.md`](../../../../../../AGENTS.md) north star; [LESSONS](../../../../../LESSONS.md), "Design calls already settled"; step 425). The lead's ruling: a frame is drawn only where the rules want a door (`door = true`, the vault), never by a Gate; a Gate's door hangs in its doorway as our own door model (step 423), which is already its own material. Remove the Gate frame, restore the tests task 1 moved to 3 locks or pinned on a Gate's frame (re-pin only with proof, assertions unchanged), and rewrite the acceptance file's locked-door test to look at a locked door in its plain doorway and a vault's framed doorway.

## Done when
- [x] `pytest tests/test_properties_build.py -n 0` passes, with `@example(s=0, zone_type="dungeon", n=4, locks=1)` added to `test_locks_do_not_touch_geometry`; locks 0 and 3 build byte-identical TERs over seeds 1-20 (10 races); walk 200/200 on seeds 1-20; `record_rooms --check` clean.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks, no seed swaps without proof, root causes.

## Result
✔ b68d73c8 · quick ✔ 5597 passed; gate and full: lead batch; batch `2dce522f` gate ✔ 855 passed, full ✔ 7827 passed
