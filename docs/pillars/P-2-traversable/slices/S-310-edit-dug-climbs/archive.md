# Archive — S-310 Edit dug climbs

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Step 304's dug straight ramp already takes an edit's short joined climb (the pit flag): 14 of 14 short climbs dug; a test pins it | `73c550e8`, `e795c7ce` |

## Decisions

1. **Edit dug climbs is step 310** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **Step 304 already digs the short joined climbs** (task 1): its dug straight ramp rides the pit
   flag (`StairLayout.pit` with `dug_ramp`), so `_join_loop`'s "first hall that holds its pit" takes it
   with no route change; `edits.py` only names it (docstrings) and a test pins it. 14 of 14 short (2-24u)
   joined climbs went flight to dug ramp; a tall one whose first hall is straight (goblin 6 rooms seed 7,
   95u) is now a dug ramp instead of a pit, as step 304 made the layout's own preference. No
   `geometry.py` change was needed.

## Follow-ups

1. No edit-dug ramp seen in 3D yet (goblin outdoor dungeon dramatic 5 rooms seed 1, "more loops": a 13u
   dug ramp; 6 rooms seed 7: a 95u one).
