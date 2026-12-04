# 1 — Plain words

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-198-Req-1](../requirements.md#s-198-req-1). Turn each `edit_not_replayed:<op>: <why>` warning into a plain sentence naming the edit and why, the moved loop's both pairs included; build the frontend.

## Done when
- [x] Each `edit_not_replayed` shape the server sends (named from `generators/edits.py` and `generators/rebuild.py`) shown before and after; a web test; the frontend builds; not checked in the browser noted.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 192's archive has the warning.

## Result
✔ 83e08314 · quick ✔ 4222 passed; gate and full: lead batch; not checked in the browser; full ✔ 5970 passed (lead batch `41bfb667`)
