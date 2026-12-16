# 2 — One dungeon, one wall

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-436-Req-2](../requirements.md#s-436-req-2). Rebuild human fortress seed 1 and find why rooms 2, 5 and 9 take another wall material than the rest (a room type's look, a mixed-walls pick, a District). Fix the root cause so a dungeon's walls match unless a cause in the rules sets a room apart; say the cause in the commit body.

## Done when
- [x] A test over seeds 1-40 (several races and themes) finds no room whose wall material differs from its dungeon's (or District's) without a rule naming why, before and after counts in the commit body; fortress seed 1 rooms 2, 5 and 9 match; `record_rooms --check` clean.
- [x] quick tier under `scripts/heavy.py` (gate ✔ 855, full ✔ 8095 passed at a88fdd54 (lead batch), AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Task 1 owns the height code; keep to the material pick.

## Result
✔ 5ff10939 · quick ✔ 5780 passed; gate ✔ 855, full ✔ 8095 passed at a88fdd54 (lead batch)
