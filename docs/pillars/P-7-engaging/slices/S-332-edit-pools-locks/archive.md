# Archive — S-332 Edit pools and locks

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Edits add and remove basins, slime pools and fissures; a lock keeps its key out of rooms behind a secret panel | `3d1bc673` |

## Decisions

1. **Edit pools and locks is step 332** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A floor pool is an edit region kind** (task 1): `basin`, `slime` and `fissure` join `REGION_KINDS`, each cut by
   `semantics.place_lava` on the room as it stands (a fissure is `FISSURE_COUNT` cracks), a full build. A room takes one
   feature pool, as its draw gives it: a second is refused, and so is a basin or slime pool in a room with water.
   Removing `water` drains every water region (basins and slime too), `lava` takes fissures too; a pool's own kind takes
   only that pool. A liquid's material goes when no region left draws it.
3. **No key behind a secret room's panel** (task 1): `edits.behind_panels` is the rooms the entrance reaches only
   through a `secret` hidden wall; `add_lock` keeps its key out of them, and `solvable` is false for a key in one. No
   natural build put a key there in seeds 1-24 (random add_lock chains); the test makes the secret room shallowest to
   show the rule bites.

## Follow-ups
