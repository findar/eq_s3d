# 1 — Race-less seats

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-133-Req-1](../requirements.md#s-133-req-1). Seat race-less intruders with the same hall bound as raced ones.

## Done when
- [ ] Step 120's 1440-zone sweep: pairs with no breach before and after, raced and race-less; every changed build passes the gate (no failure master doesn't have); goblin lengths and intrusion tests pass; goldens recaptured and listed.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 120's archive has the sweep scripts.

## Result
✘ `c01df99c` · quick 4113 passed; not landable yet: 241 -> 152 no-breach pairs, but 2 changed builds fail the gate where master passes (archive Follow-ups); gate and full: lead batch
