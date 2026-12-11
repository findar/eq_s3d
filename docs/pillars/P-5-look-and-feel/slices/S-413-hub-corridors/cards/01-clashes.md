# 1 — Resolve clashes round the hall without dropping links

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-413-Req-1](../requirements.md#s-413-req-1). Find which corridor pairs clash near a hub (step 411's `F:\Dev Projects\eq_s3d-scratch\s411\` probes: hop distance and drop attribution) and why the pass drops rather than reroutes: try another opening on the room's free wall, a dog-leg round the neighbour, or nudging the smaller room before giving up the link. Then re-measure step 412's branch (`agent/s412`, its a3 hook patch) on top, to report whether its fidelity loss is gone.

## Done when
- [x] Links dropped by the conflict pass, by hop distance from the hall, and link fidelity per race, master against after, pooled over seeds 1-160 (step 411 decision: block noise about 0.0035 at 160 seeds): conflict drops round the hall back to master's or fewer, and no race's fidelity falling past the band; halls with 3+ links not falling; walk and quality 200/200 on seeds 1-20 and walk at least master on 21-80; quick tier green; goldens and `python scripts/record_rooms.py` / `record_worlds.py --check` re-recorded with what moved named; step 412's fidelity on top reported.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Steps 411's and 412's archives; the conflict pass's old decisions in `docs/LESSONS.md` (Z-route corridors); never loosen a check or swap a seed except as AGENTS.md allows with proof.

## Result

✔ 6455d053, 8fb5b844, d7d5f934, 7f7159d4 · conflict drops 498 to 205 (1-160), every race's fidelity up, walk and quality 200/200, walk 540/540; quick ✔ 5379 passed, layout test files (slow) ✔ 2185 passed; gate and full: lead batch; batch c1a5e3ee gate ✔ 855 passed, full ✔ 7609 passed
