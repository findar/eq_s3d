# Archive — S-371 Basin symmetry

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Place built basins on the axis: A built basin sits square in its room, lined up with its dais or altar | `9ba71677` |
| 2 | Acceptance section: Step 371 basin symmetry | `03ba383d` |
| 3 | The look: retired 2026-12-23: its tests prove it | — |

## Decisions

1. **Basin symmetry is step 371**. Opened from open items whose files no step in flight owns.

2. **A built basin is seated on its room's axes only** (task 1, `semantics._axis_spots`): the
   room's middle, then the lines between facing walls, nearest the middle first; none that fits,
   no basin (none dropped over temple 1-40 and mine_delve,temple 2031-2040). Dug and hewn pools,
   lava and flooded rooms' pools keep the old search.
3. **The basin keeps its room's recipe Features** (task 1): a dais is predicted where
   `room_layouts._dais` would stand it in the room as it is (`_dais_room`) and reserved at the
   basin's full size, its axis tried first; else the basin goes where the dais still stands
   somewhere; a `centre` Feature (an inner sanctum's altar) keeps the middle (`_centre_box`).
   Daises in built-basin rooms 12 to 26, plinths 17 to 36.
4. **Recaptured** (task 1): the temple golden in `tests/test_topology_levels.py` (`pool_3` and
   `basin_4` move onto their rooms' axes; room_3's dais grows) and the room recording
   `tests/fixtures/rooms/sunken_ruin_lizardman.json` (room_4's built ossuary pool moves). Owns
   widened to that fixture, re-recorded with `scripts/record_rooms.py --only`.

## Follow-ups

- Stock built pools against their room's axes (Kaesora, Karnor, Sebilis) were not measured: the
  floor-feature survey reads liquid pieces without the rooms they sit in.
- An inner sanctum's basin beside its altar can sit inside the pillar ring: 8 of the 50 zones'
  sanctums stand 1 to 2 fewer ring pillars.
