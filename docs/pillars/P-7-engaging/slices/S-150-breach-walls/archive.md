# Archive — S-150 Breach walls

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A pair with no breach left tries a flat U-shaped detour out of other walls of both rooms, checked like any breach: pairs with no breach 66 to 41 of 2354, none made worse, 42 changed builds pass the gate | `6d36859b`, `cfee0310` |

## Decisions

1. **Breach walls is step 150** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A breach with no way past its own link takes another wall** (task 1, `6d36859b`): a pair still with no
   breach after the tiers tries its candidates as detours, a flat U-route (`_u_cor`, steps 0) out of the two
   walls across the pair's exit axis, nearest first, within the pair's bound by built length, judged as any
   breach (step 149). 66 -> 41 of 2354 (raced 43 -> 34, race-less 23 -> 7); 21 of the 25 own-link pairs, the
   3 made-worse pairs and 4 others fixed, none worse; 42 builds change, all pass the gate. The detour lives in
   `_detours` by room ids, and every planner of a corridor within a Level reads it (`_flat_route`,
   `_detour_cor`). Zones with a pair short of a breach 3.15 -> 3.27 s a build; others unchanged (3.5 s).
3. **The made-worse pairs needed no reordering** (task 1): race-less classic moderate 24 seed 2036's only
   candidate traded places with its own Threshold (an own-link pair); seed 2037's lost to the other pair's
   first breach, not a second. Every first is already laid before any second; detours fix all three.
4. **Widened past Owns** (task 1): the crossing tests, route legs, built corridor and stacked shape in
   `generators/layout.py` read the detour, outside the breach and conflict passes; and
   `tests/test_mapview_layers.py`'s no-return zone re-pinned 2023 -> 2033 (seed 2023 now takes a detour and
   lays no drop).

## Follow-ups

- 41 of 2354 intrusion pairs still have no breach: 18 out of reach, 9 hosts at the degree cap, 4 every
  candidate clashes with its own link (3 on stacked graph builds, raced graph moderate 16 seed 2005, moderate 24
  seed 2030, dramatic 24 seed 2032; and race-less classic dramatic 16 seed 2022), 4 a clean candidate lost to
  another pair's breach laid first, 3 bridges, 2 past grade, 1 a room in the way.
- The Threshold's door was not moved (the card's alternative); a detour alone fixed 21 of the 25.
