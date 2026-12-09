# 1 — Break the hole

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-336-Req-1](../requirements.md#s-336-req-1), [S-336-Req-2](../requirements.md#s-336-req-2). At raced seed 2002 (room_2 to room_7) find what step 314 left square: the opening's outline, the wall's end pieces (the lone thin post), the slab caps, the floor strip's straight edge. Cut the hole as a ragged outline through the whole wall's depth (no jamb faces at right angles, no pieces thinner than the wall left standing), put a rubble spill at its foot ([blend by material](../../../../../LESSONS.md#design-calls-already-settled-dont-relitigate): a spill is a cause, so the dirt may blend onto the floor there), and stop the goblin materials at the hole.

## Done when
- [x] Seed 2002 and raced seeds 2001-2010: per breach, the opening's square corners and any wall piece thinner than the wall before and after (none after), in the commit; the walk gate reaches what it did; the geometry, covered and breach tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Steps 281 and 314 archives; the walk gate must still pass through the hole.

## Result
✔ 4443e271 · quick ✔ 5054 passed; gate ✔ 815 passed; full ✔ 7317 passed (lead batch `90823c9a`; its 1 failure, `test_elevation_grade_cap`, was the master bug step 351 fixed, passed in lead batch `df5af516`)
