# 1 — Pick the door

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-307-Req-1](../requirements.md#s-307-req-1). Survey the stock mine-like zones beyond Classic-PoP (read only) for a wide door model that suits a mine (timber, a gate), and give `mine_delve` its own; if none exists, leave a mine's wide opening doorless rather than a cave door, and say which.

## Done when
- [x] The survey (zones and door models, in the commit); `mine_delve`'s wide door named or none, and its SQL row in a mine build; the door tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 173's archive.

## Result
✔ 3230e8b3 · none (a mine's giant and dragon doorways left open); quick ✔ 4875 passed; door tests in full 59 passed; gate and full: lead batch; full ✔ 6695 passed (lead batch `8282fca7`)
