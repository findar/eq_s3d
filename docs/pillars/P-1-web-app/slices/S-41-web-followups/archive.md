# Archive — S-41 Web follow-ups

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The stale-code banner keys on the server's source fingerprint, so a docs-only merge doesn't flag it, and sits in the top bar with a × to dismiss; the open Controls are a 344 px column beside the 3D view | `624c36a`, `394ed1e` |
| 2 | `/api/controls` lists the rule sets (read from `rules/topology/` each call), themes, races and elements, and the page fills its selects from it; a new Element select sends `elemental_tint`; Districts numbered from 1 and Purposes in plain words on the panel and in warnings; "bare" plans Decor none | `3e08838`, `bf7954d` |
| 3 | Gate 750/750 inside the full suite (4684 passed); only build change: a "bare" prompt builds no Props | `05cdacf` |
| 4 | [Acceptance section](../../../../acceptance/S-41-web-followups.md), every case a link | `818ef44` |
| 7 | The page fills the Controls and Describe fields from the address (the `/api/generate` body's names; `generate=1` builds; bad keys and values warn), and rewrites the address to the rebuild link after each generate; ⟳ reproduce copies it | `3a11261`, `22db216` |
| 5 | The user's look: "Step 41 passes" (2026-11-29) | — |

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
