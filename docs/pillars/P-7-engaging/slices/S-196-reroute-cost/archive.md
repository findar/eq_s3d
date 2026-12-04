# Archive — S-196 Reroute cost

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `_reroute_stair` plans a stair's routes one by one in its old sort order, stock-width lanes first, and stops at its pick: zones short of a breach 1.95 to 1.67 s a build, dramatic 24 set 1.16 to 1.05 s, 1440 of 1440 layouts identical (after the lead's `838d2943`, step 193's `well_drop` leaving the walls unbuilt: 14.2 to 1.95 s) | `6e50b1d4` |

## Decisions

1. **Reroute cost is step 196** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A reroute plans a stair's routes only as far as its pick** (task 1): `_reroute_stair` tries each route of
   stock's lanes as soon as it is planned and holds the narrow ones until all of those fail, the stable sort's own
   order, so the same pick. Timed alone on master `838d2943` (step 193's `well_drop` fix): zones short of a breach
   1.95 -> 1.67 s a build, dramatic 24 set 1.16 -> 1.05 s; 1440 of 1440 specs identical.

## Follow-ups
