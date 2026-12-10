# 1 — Hewn rooms from template parts; shape list from the rules

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-400-Req-1](../requirements.md#s-400-req-1), [S-400-Req-2](../requirements.md#s-400-req-2). Cut a facet room's polygon from the template's parts when the parts are non-convex (keeping today's five exactly as drawn: their `facet` shares stay), and read the topology shape list from the rules. Extend step 398's sixth-template test: the T drawn hewn reads as a T and passes step 396's contract (`tests/test_outline_contract.py`) outside the known slot families.

## Done when
- [x] `python scripts/record_rooms.py --check` and the goldens unchanged (today's five); the T hewn passes the contract in a property run; the topology rules accept a template added only in a temporary rules file.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 398's [archive](../../S-398-shape-templates/archive.md) decisions (why `SHAPES` loads late; the `facet` shares); [low poly](../../../../../LESSONS.md).

## Result
✔ 190b135d · quick ✔ 5262 passed; gate and full: lead batch; batch 6bfe19c0 gate ✔ 855 passed, full 7573 passed, 3 failed (f9 hewn plain and hewn mine_delve: P-5-307, step 404; tomb golden recaptured in ecabc05a); batch fde1f553 gate ✔ 855 passed, full ✔ 7576 passed
