# 2 — A linear rule set

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-75-Req-2](../requirements.md#s-75-req-2). Add a rule set that grows a line of rooms with few side rooms, with its own band test, and point the linear prompt words at it.

## Done when
- [x] A band test over seeds 1-40: longest path over rooms at least 0.8 (measures in the commit); every build passes the gate.
- [x] "a linear crypt" plans the linear set; other prompts plan as before.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ eda7219 · longest path ≥ 0.893 of rooms in 3120 graphs; 48/48 builds gated first try · quick ✔ 3880 passed; gate and full: lead batch; full ✔ 5561 passed (lead batch `c4e06901`)
