# 1 — Breathing paths

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-259-Req-1](../requirements.md#s-259-req-1). Let a pit whose drawn width sits near the path floor vary visibly: widen in places as well as narrow (the shaft or wall giving way), keeping the floor of `PIT_PATH_LEAST` and the round draw's rise per lap.

## Done when
- [x] Kobold pits over 20 seeds: the path's widest over its narrowest at least 1.3 (now named in the commit); goblin and ogre pits unchanged in kind; `tests/` pit and walk-gate tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 239's archive.

## Result
✔ 08c971de · quick ✔ 4626 passed; gate and full: lead batch; full ✔ 6419 passed (lead batch `971bdaef`)
