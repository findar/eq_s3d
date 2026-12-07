# 1 — Cover the halls

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-316-Req-1](../requirements.md#s-316-req-1). Where a room's whole floor is covered (an abandoned temple, seed 2031), lay the same covered style on the corridors and stairs of that District, fading only where it meets another District's natural ground ([LESSONS](../../../../../LESSONS.md), blend by material).

## Done when
- [x] Seed 2031 (mine_delve,temple sequential, graph moderate 12) and the abandoned Districts over seeds 2001-2040: corridors and stairs with the covered style (counts before and after, in the commit); the covered and geometry tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 281's archive.

## Result
✔ 8192b264 · quick ✔ 4941 passed (1 failed on the base too: test_edits_outdoor short joined climb; test_server version went stale on a commit mid-run, passes alone); gate and full ✔ 7166 passed (lead batch `c6a48746`)
