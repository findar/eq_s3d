# Archive — S-192 Moved loop note

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A `rooms_seed` rebuild that re-cuts a hill loop on another pair warns `edit_not_replayed`, naming both pairs: 3 of step 184's 5 zones warn | `70cf4b41` |

## Decisions

1. **Moved loop note is step 192** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A moved loop rides the existing `edit_not_replayed` warning (task 1).** `rebuild.replay` turns only `replay_edits`'s `rejected` into version warnings, and `generators/rebuild.py` is outside Owns, so `replay_edits` lists the moved join in `rejected` too (it was not replayed as asked), its reason naming both pairs: `edit_not_replayed:set_topology: the loop joining a and b is cut between c and d instead: <why>`. The page shows it verbatim, as other unmapped warnings; no page change.

## Follow-ups

1. The page shows the moved-loop warning as its raw token (`edit_not_replayed:set_topology: ...`); `warningToWords` in `web/src/main.ts` maps no `edit_not_replayed` warning to plain words.
