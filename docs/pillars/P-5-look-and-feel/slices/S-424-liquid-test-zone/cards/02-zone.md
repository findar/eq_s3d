# 2 — The liquid test zone

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-424-Req-2](../requirements.md#s-424-req-2), as [design.md](../design.md#test-zone-task-2) lays out, on the pattern of `scripts/ladder_test_zone.py`. The acceptance file holds only the in-client look ([`AGENTS.md`](../../../../../../AGENTS.md), "Validation never blocks other work").

## Done when
- [ ] `pytest tests/test_liquid_test_zone.py` passes: one basin per rule entry, each with its sign, its fall and a region of its kind; the walk gate passes; the `.eqg` passes `check_eqg`; a liquid added to a copy of the rules adds a basin.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Never write to `F:\everquest_rof2` or `F:\emu\server`; the lead installs into the test client.

## Result
