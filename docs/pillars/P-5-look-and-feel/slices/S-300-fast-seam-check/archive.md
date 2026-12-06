# Archive — S-300 Fast seam check

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `floor_seams._ground_cells` in numpy and only cells that could form a seam rastered: the same seams on 41 builds, 44.8 s to 3.4 s (a 30-room build 0.07-0.20 s) | `5917385b`, `2e946dea` |

## Decisions

1. **Fast seam check is step 300** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **The seam check rasters as numpy arrays** (task 1, `5917385b`): `_ground_cells` works every face at once (`_rects`
   lists each box's cells in the old face, i, j order) and is bit for bit the per-face loop (`np.linalg.norm(axis=1)`,
   not `einsum`, matches the 1-D norm). 41/41 builds give the same seams.
3. **Only points that can pair are rastered** (task 1): `floor_seams` calls `_ground_cells(meeting=True)`; `_meets`
   keeps faces, then cells, then points with the other kind in or beside their cell within `SEAM_DZ` (a superset,
   order kept). 30 rooms: 0.07-0.20 s (was 0.4-4.6 s); step 298's 7.2 s was not reproduced (worst found 6.9 s, now 0.29 s).

## Follow-ups

