# 1 — A hub rule for the great hall

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-411-Req-1](../requirements.md#s-411-req-1). First measure how many links stock zones' biggest room has (the stock graphs step 390 or the analyzer reads). Then add or change topology rules so a raced zone's great hall (the huge room the size mix makes the hall) is a hub: a rule that grows side branches off it, or that puts the hall where several branches meet. Keep each base set's size mix and dead-end counts; `python scripts/topology_rules.py check` and `dry-run` stay clean.

## Done when
- [ ] The great hall's link count and its distance from the layout's centre (share of the half diagonal), per race, before and after over seeds 1-20 (moderate, 12 rooms, each race's home theme), against stock's biggest-room link count; link fidelity (planned links kept) per race before and after, none falling; the gate's walk and quality checks 200/200; `python scripts/topology_rules.py check`; quick tier green; goldens and `python scripts/record_rooms.py` / `record_worlds.py --check` re-recorded with what moved named.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 408's archive (placing the hall first does nothing alone; the size draw and tile rounding); step 401's archive; `docs/TOPOLOGY_RULES.md` traps; never loosen a check or swap a seed.

## Result
✔ 1023886a · quick ✔ 5378 passed; gate and full: lead batch; batch d8dbd0e6 gate ✔ 855 passed, full ✔ 7608 passed
