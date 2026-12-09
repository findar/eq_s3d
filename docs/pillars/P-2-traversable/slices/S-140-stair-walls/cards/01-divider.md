# 1 — Divider and lane width

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-140-Req-1](../requirements.md#s-140-req-1), [S-140-Req-2](../requirements.md#s-140-req-2). Survey turning stairs in a few stock zones (stair width, the divider wall's thickness, how many are open with no divider). Then give each Switchback and tower a divider of stock thickness between its lanes, or (at stock's share) an open well with no wall, and lanes no narrower than stock's; the stairwell grows to hold them, and the layout keeps it clear of rooms as now.

## Done when
- [x] The stock survey's numbers (lane width, divider thickness, open share) in the commit message.
- [x] Step 118's stair sweep (240 builds): lane widths and divider thickness before and after; every build passes the gate; stairs lost to a stairwell that no longer fits counted (none, or each named with its cause).
- [x] Goldens recaptured and listed.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 118's archive has the sweep. Steps 136 and 139 edit the water column in `generators/shafts.py` and its call in `generators/geometry.py`: stay out of those.

## Result
✔ 5a0d0b08, b2afb2fd, ae73ae18 · quick ✔ 4126 passed; gate ✔ 815 passed; full ✔ 7317 passed (lead batch `90823c9a`; its 1 failure, `test_elevation_grade_cap`, was the master bug step 351 fixed, passed in lead batch `df5af516`)
