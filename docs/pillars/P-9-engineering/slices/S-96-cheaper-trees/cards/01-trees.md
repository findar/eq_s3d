# 1 — Cheaper trees

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-96-Req-1](../requirements.md#s-96-req-1). Profile a dense huge build with Sites; vectorise the grove-centre spacing and the tree Footprint checks, and cut what the GLB tree node repeats, with the same placements and verdicts.

## Done when
- [x] Tree placements and gate verdicts identical over seeds 1-20 (count); `test_dense_trees_add_at_most_3s_at_huge_with_sites` passes ten times beside a quick tier (say how); the added CPU time before and after in the commit.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 95's archive Decision 3 and Follow-ups list the costs. No loosened budget.

## Result
✔ `582c74e7`, `88114e1f`, `5a69d9c2` · placements and verdicts identical 41/41 · trees add 1.66 to 1.25 s alone · the huge-trees test now takes the median of 5 alternating none/dense CPU-time pairs (the user, 2026-12-01: "Alternate, CPU time"); 10 of 10 passed beside a quick tier, medians 1.84-2.55 s · quick ✔ 4019 passed; gate and full: lead batch; full ✔ 5755 passed (lead batch `8f3e9e2a`)
