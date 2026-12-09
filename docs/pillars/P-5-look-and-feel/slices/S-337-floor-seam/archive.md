# Archive — S-337 Floor seam

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A library floor's variety seeded by its pack picture (seed 2031's seam: 36 u to 0) and its landmarks taken out; goldens recaptured | `972fbdc4`, `c4c8259b` |
| 2 | Acceptance: [step 337](../../../../acceptance/S-337-floor-seam.md) | `d4b4830e` |

## Decisions

1. **Floor seam is step 337** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The seam was a variant, not a UV phase break** (task 1, `972fbdc4`): seed 2031's `corr_5` (room_2 to room_5) runs on `mine_delve_rock_floor`, then past its Seam on `mine_delve_floor`; both draw `floor_ground_dirt` in one colour, but S-317 seeded each by its name. A library floor's variety is now seeded by its pack picture (S-317 decision 3 superseded): one picture in one colour is one texture. Lines between same-picture floors over seed 2031 and graph moderate 12 seeds 1-10: 36 u before, 0 after.
3. **Room 11's repeat is broken by taking out its landmarks** (task 1, `972fbdc4`, the user's second answer, given to this step by the lead): the 28 u repeat stays; the cover mask's periods go from (4, 16) to (16, 48), tile warmth from +-0.025 to +-0.01, stains from (3, 12) to (6, 16). `variety.landmark_share` measures it: a whole floor's dirt 0.363 to 0.117.
4. **Goldens and one test bar moved outside Owns** (task 1, `c4c8259b`): 12 `.eqg` hashes in `tests/test_layout_engine.py`, `tests/test_walls_mixed.py` and `tests/test_site_builds.py`, the floor `.dds` entries alone (each layout-engine build is the old hash with the changes undone). `tests/test_library_textures.py` lets a plain floor's wrap step 1 % past its biggest inside row (`EDGE_JOINT`): the wrap is one of the art's joint rows, and with the new seed the blue small tiles' tops its siblings by 0.86 %.

## Follow-ups

1. **A corridor that turns right at a door between two rooms of its floor material, on different grids, has no room for a sill** (`_cut_sill`: run under `SILL_MIN`), so its tiles still jump on the door line: graph moderate 12 seed 7, `corr_10` into room_11, 18 u, the only same-material UV break over 11 builds (419 785 u of joins). Picking the corridor's grid from the door that can't take a sill (`geometry.corridor_grids`) would move the jump onto a sill; `generators/geometry.py` was step 330's.
2. **With Textures procedural, a mine's rock and dirt floors are two recipes** (`cave_rock`, `flagstone`), so seed 2031's Seam is still a line there; natural-to-natural should fade (blend by material).
3. Not looked at in 3D or the client: seed 2031's hall and room 11 (checked in a top-down render of the build's GLB only).
