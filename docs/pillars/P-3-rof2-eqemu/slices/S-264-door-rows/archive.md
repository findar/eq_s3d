# Archive — S-264 Door rows

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Door rows is step 264** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A door row reads the mesh's cut** (task 1): `sqlexport.corridor_openings` takes the spec and, where `geometry._corridor_openings` cuts that end, centres the opening (and its floor) on the cut's middle; an end on a closed wall (no cut) keeps the route leg's line. Cave and warren graph seeds 1-10 and warren dragon 139951793: openings off their cut 94 of 530 (worst 7.49 u) to 0; Gate door rows moved 8 of 42 (0.93 to 1.68 u, all cave), none changed end.

## Follow-ups
