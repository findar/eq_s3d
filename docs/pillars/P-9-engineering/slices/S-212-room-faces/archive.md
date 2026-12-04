# Archive — S-212 Room faces

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `_faces_in_room` reads its box's x strip from standable centroids sorted once a run (`_StandCentroids`): room pass 96.9 to 79.6 ms over rough seeds 1-5, 1200 rooms and 40 of 40 verdicts identical; step 204's 0.11 s was mostly its bench redoing rooms a real gate reuses | `e1f4e3b1` |

## Decisions

1. **Room faces is step 212** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **The room's faces from a sorted x strip, the same arrays** (task 1). `_RoomFloors` keeps one `_StandCentroids`
   per run (standable faces, centroids, the x order); `_faces_in_room(..., cents)` reads only its Box's x strip, back
   in face order, then the old y, Outline and z tests. Rough 30 rooms, seeds 1-5 (step 204's builds), under the lock:
   the room pass 96.9 to 79.6 ms, `outline_checks` with fresh floors 603 to 589 ms (best of 7); `_faces_in_room`'s
   own time 25 to 9 ms profiled. Seeds 1-40: 1200 rooms' faces and 40 of 40 OutlineResults identical.
3. **Where the 0.11 s was** (task 1): in a real gate `shell_report`'s room pass fills the floors before
   `outline_checks`, which then never works a room out; step 204's bench pickled the floors with a memo keyed by stale
   ids, so its `outline_checks` redid every room. The saving lands in the room pass.

## Follow-ups

- The room pass's remaining cost is `Outline.contains`, ~13 ms a build (30 calls, half of each its fixed cost,
  `generators/outline.py`); a batched contains over many points per Outline would cut it.
- `check_features` (`analyzer/traverse.py`) still scans every standable centroid per room for its own floor; it could
  take the run's `_StandCentroids` too.
