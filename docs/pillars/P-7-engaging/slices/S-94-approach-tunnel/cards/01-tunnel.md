# 1 — Tunnel blockers

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-94-Req-1](../requirements.md#s-94-req-1). Count Switchback stairwells among the Tunnel's blockers; first check over seeds whether any Tunnel crosses one today.

## Done when
- [x] Crossings over 600 outdoor Draws before and after (count in the commit); a test pins one crossing case if any; plans with no crossing byte-identical.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 93 edits the topology pass-through in `generators/outdoor_dungeon.py`: touch only `_plan_entrance_at`.

## Result
✔ 3d3de177 · quick ✔ 3980 passed; gate and full: lead batch; full ✔ 5710 passed (lead batch `8d5d5847`)
