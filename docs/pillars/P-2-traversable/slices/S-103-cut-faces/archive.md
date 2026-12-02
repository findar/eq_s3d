# Archive — S-103 Cut faces

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A floor face partly under a low ceiling is cut where the ceiling ends: the covered part drops, the clear pieces stay; 320/320 gate builds (with the POI fix), gate time on a 30-room temple 1.35 to 1.51 s | `de23443f`, `1ee6d87e` |
| 2 | The dais check passes on any reached floor of the dais top | `5615857b` |
| 3 | No floor counts inside a solid Feature's plan; no later Feature is placed on a POI, and a throne's boss stands on the dais top | `3a49c444`, `ec9acd57` |

## Decisions

1. **Cut faces is step 103** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A floor face is cut where a low ceiling ends; the pieces are walk floor, not mesh** (task 1): `_low_headroom`
   clips each standable face by every low ceiling over it (the ceiling triangle in XY, and where the gap between the
   two planes is between `HEAD_LID` and the player's height) and keeps the convex clear parts, fanned into triangles
   wound like the face; the face drops and the pieces are appended after the mesh's faces (a face index under the
   mesh's count is still its polygon). Covers and pieces under `HEAD_CUT_AREA` (1e-4 u2) are slivers.
   `HEAD_CORNER_IN` is gone. The pieces are never `solid`, so open-seam, Feature, swim and seam-wall readers see the
   mesh as before; `find_drops`' landing and `check_transition`'s floor read standable faces, pieces included.
   Owns widened: those two readers, `tests/test_properties_core.py` (M1-P4 hands the frozen reference the cut mesh)
   and `tests/test_geometry_feature_tops.py` (compares mesh faces and pieces apart). Readers that index the walk
   surface by the TER's polygons follow it: `generators/mapgeom.py` `extract_outline` reads the reached floor on the
   surface's faces (pieces are floor when it maps reached floor only), and the stock surveys (`scripts/wall_survey.py`,
   `dungeon_vertical_survey.py`, `outdoor_dungeon_survey.py`, `stock_outdoor_area.py`) pad their per-polygon masks.
3. **The dais check probes any reached floor on the dais top** (task 2): a reached face's centroid inside the plan,
   within a step of the top; the plan's centre can be under a plinth.
4. **No walk floor inside a solid Feature** (task 3): with a spec, each Feature's plan (fanned from its centre, as the
   builder caps it) cuts out floor from a step under the room's floor to `HEAD_LID` under its top; a dais's own top
   stays.
5. **Owns widened to `generators/room_layouts.py`** (tasks 1 and 3; no step in flight owns it): the honest walk
   surface showed POIs inside solids. A later Feature no longer stands on a POI placed before it (`_covers_poi`, a
   body's radius round the solid), and a throne room's boss moves from the dais's centre, under the throne, to the
   dais top in front of it toward the steps (`_before_solid`). 12 of 320 sweep specs change; the ogre golden in
   `tests/test_topology_levels.py` is recaptured (its room_6 boss moves, nothing else).
6. **Measurements** (seeds 1-40, one build each; dungeon, cave, outdoor dungeon; temple 12 dramatic, temple outdoor
   dense 5, warren temple 10 dramatic, classic_eq temple 10 dramatic; temple): master 320/320; task 1 alone 190/320
   (dais probe, and 3 altars in later plinths); tasks 1-2 317/320; tasks 1-3 311/320 (6 more altars under later
   pillars); fresh builds with Decision 5, 320/320 with master's gate and with this one. Gate on a 30-room temple,
   seed 1, min of 3: 1.35 s master, 1.43 s task 1, 1.51 s tasks 1-3.

7. **Lead batch fixes** (task 3): the room corpus is re-recorded for Decision 5 (three throne bosses move; one
   sunken-ruin pillar within a body's radius of an altar is no longer placed), and `room_feature_survey` reads floor
   under a solid as stock's (`build_walk_surface(..., cut_solids=False)`): it finds a solid by its walls over that
   floor, so the cut hid every solid from it (f9 built 0.067 -> 0.333). Owns widened to both.

## Follow-ups

- The shrine's `on_dais` plinth carries `poi = "altar"`, but `place()`'s `on_dais` branch never places a POI, so a
  shrine has no altar POI (`generators/room_layouts.py`, `rules/rooms/layouts.toml`).
