# Archive — S-239 Uneven pits

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A pit is drawn slightly oval (1.1 to 1.25 along a seeded axis, rounder where it can't fit) and its path narrows along the climb in two slow waves, never under 1 H of its race nor 6 u; 540-zone pit sweep 0 failures, 742 pits before and after | `c6d1066a`, `90f568c0` |

## Decisions

1. **Uneven pits is step 239** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The oval keeps the round pit's short radius** (task 1): aspect drawn in `PIT_ASPECT` 1.1-1.25 along a drawn axis, so
   the shaft keeps its drawn least radius and the square grows to hold the long one; the wall's whole-lap waves move from
   2, 3, 5 to 3, 4, 5 a lap (the oval is the 2-a-lap term). Where the drawn oval's square doesn't fit, the pit tries 1.1,
   then round, before a built stair (pits laid in the 540-zone sweep stay 742).
3. **The path narrows only, from the lap-periodic width toward a floor** (task 1): walkable (wall to the lip's foot) at
   least `PIT_PATH_H` 1 H of the corridor's race (the bigger of the two it joins) and `PIT_PATH_LEAST` 6 u, by two slow
   waves along the climb (periods 1.4-2.5 and 0.65-0.9 laps), eased in over 1 rad from each doorway. The climb per radian
   stays the round draw's, so every lap rises the same; a narrower ledge moves the walk line out, longer and gentler.

## Follow-ups

- Step 239's oval pits and narrowing paths are not checked in 3D (seed 2033 and seed 3, the step 218 acceptance links).
- A kobold pit's ledge is already near the 6 u floor, so its path barely narrows; only bigger races' pits show it.
