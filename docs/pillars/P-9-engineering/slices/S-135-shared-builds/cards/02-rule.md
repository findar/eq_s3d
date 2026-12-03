# 2 — The rule

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-135-Req-2](../requirements.md#s-135-req-2). Add the rule: a new test reuses a shared build when one fits, and a card that adds its own build says why.

## Done when
- [x] The rule in AGENTS.md's Tests section; `python scripts/check_links.py` clean.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ 0f0db70 · check_links clean · quick ✔ 4120 passed; gate and full: lead batch; full ✔ 5832 passed (lead batch `b4342a7c`)
