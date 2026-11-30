# Archive — S-41 Web follow-ups

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Run in a parallel session** (the lead, 2026-11-29, on the user's "can we run multiple sessions at once to tackle these issues in parallel?  i want to maximize as much as possible"): this slice's Owns are disjoint from steps
   38 and the other parallel slices'; heavy runs queue on `scripts/heavy.py`; the lead merges and integrates.
2. **Task 2's Owns widened to two test files** (the lead, 2026-11-29): `tests/test_hygiene.py` allows the
   Element select's id `elemental-tint` (P-1-18), the one id exempt from the "element" token; and
   `tests/test_decor_controls.py` expects "a bare tomb" to plan Decor none (P-1-19).
3. **The banner keys on `source_fingerprint` in the page** (task 1): `/api/version`'s `stale` still
   counts a commit move, but the page no longer reads it; the frontend line fires only when the page
   matches neither the server's loaded commit nor its current one.
4. **Task 7 added by the lead** (2026-11-29, on the user's "it would be nice if we could have query strings which coordinated to the attributes filled in the controls and describe block.  that way a test case can be a simple click"): the address contract in [card 7](cards/07-address.md); the two nested fields read flat, `edges=N:river,W:zoneline` and `district_plan=theme[:race],...`, and the rewritten link carries `generate=1`.

## Follow-ups

- [P-1-21](../../OPEN.md#p-1-21): the top-down map labels a District with its raw Purpose ("District 1 — corrupted_sanctum"):
  `generators/mapview.district_label` numbers from 1 but doesn't plain-word it, so the map and the page differ (task 2).
