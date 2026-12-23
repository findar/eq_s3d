# 2 — Small zones keep their wings

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-440-Req-2](../requirements.md#s-440-req-2). When a zone has no free 2-4 room branch, let an always-on wing claim a lone dead end (with its gate room when that keeps it off the way), or a branch gated at a room next to the entrance; never the entrance, the climax or the climax's branch. Measure the wing shows at 6, 8 and 12 rooms, seeds 1-60, for a giant and a human fortress, a temple and a mine delve, before and after.

## Done when
- [ ] Each always-on wing shows in at least 2 of 3 zones at 6, 8 and 12 rooms (before and after in the commit body); 16-30 room draws unchanged (side, loop and great hall counts per 100 zones as step 439 measured); walk and quality 200/200 on the 10 races, seeds 1-20; `record_rooms --check` clean; quick tier under `scripts/heavy.py` (gate and full: the lead's batch).
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Depends on task 1 so the two re-pin sets don't collide; keep to the claim.

## Result
✔ bd7fb97a, 23ab3bdb, 03209b6b · garrison, crypt and workings 41-60 of 60 at 6, 8 and 12 rooms; mine delve's drowned 29 and 27 of 60 at 6 and 8 (follow-up), 51 at 12; walk and quality 200/200; quick ✔ 5959 passed; gate and full: lead batch `d69a8b60` ✔ (gate 887 passed; full 8289 passed, 5 failed, all 5 pass alone)
