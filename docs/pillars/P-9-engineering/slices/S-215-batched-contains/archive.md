# Archive — S-215 Batched contains

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | One batched `contains_many` for a run's rooms (`_RoomFloors`), `check_features` on the run's centroids: room pass 75-79 to 57-59 ms over rough seeds 1-5, all verdicts identical over seeds 1-40 | `96a82561` |

## Decisions

1. **Batched contains is step 215** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **One batched contains for a run's rooms; `check_features` on the run's centroids** (task 1). `contains_many`
   (`generators/outline.py`) answers many Outlines' point sets in one call: one corner cycle as long as the most corners
   of any Cell (repeats only triangles), `_box_pairs` keeps each point to its own Outline's Cells (a group is its own run
   of columns); `Outline.contains` is its one-Outline form. `_RoomFloors`' first lookup works out every room at once.
   Rough 30 rooms, seeds 1-5, alone, best of 7: the room pass 75-79 to 57-59 ms; `check_features` over 34 feature rooms
   217-231 vs 223-243 ms (the centroid read was not its cost); a generator build's 33 `contains` calls 36.0 to about
   37.2 ms (batch overhead). Seeds 1-40: 1200 rooms' faces, all verdicts and 290 `check_features` verdicts identical.

## Follow-ups

- `check_features`' cost (about 6.5 ms a feature room, 34 rooms over rough seeds 1-5) is not its centroid read; per step
  204 it is mostly `_clear_at` and `_label_free`.
- `Outline.contains` through `contains_many` costs a generator build about 1 ms more over its ~33 calls (the batch's
  list and group set-up); a one-Outline fast path could take it back if it ever matters.
