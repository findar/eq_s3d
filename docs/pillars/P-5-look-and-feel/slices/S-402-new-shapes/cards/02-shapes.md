# 2 — Dog bone, T and clover as data, weighted by room kind

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-402-Req-1](../requirements.md#s-402-req-1), [S-402-Req-2](../requirements.md#s-402-req-2), [S-402-Req-3](../requirements.md#s-402-req-3). Write the three templates from parts (ellipse, diamond, capsule, rect), using task 1's bands so no two come out alike. The dog bone's two ends are drawn apart, so one can be larger; the T's stem length and the clover's lobe sizes vary too. Every part and neck is at least 4 H wide at the low end of its bands (`min_width_h` is not enforced at draw time yet, [P-5-297](../../../OPEN.md#p-5-297), so size the parts so it holds at every Box the room bands draw). Add the templates to the `[shapes]` tables at small weights for the kinds they fit. If a shape can't hold the contract without a change to `generators/outline.py`, stop and report it rather than widening Owns. Pick a seed per style where a hall draws the dog bone and a hub draws the T or clover, for the look.

## Done when
- [x] The contract property test over the three templates in all three finishes and at their band corners (task 1's helper) finds no breach outside `KNOWN`, at the default profile and at `--hypothesis-profile thorough` (`pytest tests/test_outline_contract.py`). A 2000-draw sweep per template and finish, with breaches by rule, is in the commit.
- [x] Shape share by style and room kind, before and after, over seeds 1-20 (moderate, 12 rooms); the gate's walk and quality checks over the same draws; goldens and `python scripts/record_rooms.py` re-recorded with what moved named; the look's seeds in the commit.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 398's and step 400's archives (the template format, `facet.outline`, the follow-ups P-5-296 and P-5-297); [low poly](../../../../../LESSONS.md): a part adds no more vertices than its Cells need; never loosen a check or swap a seed.

## Result
✔ 28b29b7e · contract default 1 xfailed (KNOWN only); thorough: no breach family beyond today's five (a voronoi bone sliver, P-5-293); quick 5329 passed, 8 xfailed; gate and full: lead batch; batch 6bfe19c0 gate ✔ 855 passed, full 7573 passed, 3 failed (f9 hewn plain and hewn mine_delve: P-5-307, step 404; tomb golden recaptured in ecabc05a); batch fde1f553 gate ✔ 855 passed, full ✔ 7576 passed
