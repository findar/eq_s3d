# 1 — The climax takes the climax's sizes

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-440-Req-1](../requirements.md#s-440-req-1). Measure first, as step 438 did: over the six layouts' graph zones, seeds 1-160, how many climaxes stand under their District's biggest room past the 1.6 footprint bias (408 of 1231 at step 438). Then size each District's deepest room from the climax's sizes, or trade size classes with the biggest room before Job A places them, so the zone's size mix stays as drawn. Another agent is reshaping the rules format: run `git fetch; git log master..origin/master -- rules/ generators/` before you start and before you finish.

## Done when
- [ ] Climaxes under their District's biggest room past the 1.6 bias, before and after (in the commit body), under 1 in 20; size mix bands and quality unchanged (seeds 1-20 per layout, under `scripts/heavy.py`); walk 200/200 on the 10 races, seeds 1-20; `record_rooms --check` and `record_worlds --check` clean; quick tier under `scripts/heavy.py` (gate and full: the lead's batch).
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Task 2 owns the wing claim; keep to the sizes. Seed re-pins need proof: the old seed lost its case, the new one is the first from it that has it.

## Result
bade3ef9..386bd27a · graph off-bias 453/1262 -> 32/1262; quick 5945 passed, 3 failed (archive follow-up 3; not ticked); gate and full: lead batch
