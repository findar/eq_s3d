# 1 — Edits know the entryway

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-361-Req-1](../requirements.md#s-361-req-1). Go through each edit (move, resize, add, remove, swap, re-link, and the rest) at plain seed 1 and raced seed 2001: what each does to the entryway; fix the ones that cut it off, float it, or count it as a room (`add_room`'s median run).

## Done when
- [x] A table of every edit and its entryway outcome, before and after (all joined and walkable after), in the commit; the edit tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 346's archive; step 332's (edit pools and locks).

## Result
✔ 3d295f40 · quick ✔ 5146 passed; edit-importing files in full 558 passed; gate ✔ 815 passed; full ✔ 7367 passed (lead batch `95e10a91`)
