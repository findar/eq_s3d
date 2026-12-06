# 1 — Flag edit stairs

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-306-Req-1](../requirements.md#s-306-req-1). When an edit adds a stair for a digging race (an `add_room` with a climb, or a set_verticality change), decide its pit flag the way the layout does for its own stairs.

## Done when
- [x] A test: an edit that adds a climb to a goblin dungeon makes a pit where the layout would; a non-digging race's stays a flight; the edit tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 218's archive; step 85's archive.

## Result
✔ da2404d1 · quick ✔ 4875 passed; edit test files in full 489 passed; gate and full: lead batch; full ✔ 6695 passed (lead batch `8282fca7`)
