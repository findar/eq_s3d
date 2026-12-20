# 2 — Adjoining rooms

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-459-Req-2](../requirements.md#s-459-req-2). A theme's entry takes `adjoin` (absent = 0); the spring placement makes that share of eligible links throats, as the bearing placement does ([design](../design.md#adjoining-rooms)).

## Done when
- [ ] A test: over seeds 1-16 at 30 rooms, each adjoining theme's throat share is within 0.1 of its `adjoin`, every throat joins two rooms on one Level, and none is a stair, Bridge, drop or the entrance's link.
- [ ] The adjoining themes build and pass the walk gate over seeds 1-16 at 16 and 30 rooms (commit body).
- [ ] quick tier.

## Pitfalls
- [LESSONS](../../../../../LESSONS.md). A jogged short corridor fails the gate's outline check: keep the doors in line (`throat_slack`).

## Result
✔ fcf6c1a4 · test_a_themes_rooms_adjoin 6 passed; walk gate 153/160 (7 open seams, the pre-existing shaped-room class: commit body); quick ✔ 6135 passed (the 11 failing are other sessions'); gate and full: lead batch 4a7a88be ✔ (gate 933 passed; full only the known failures)
