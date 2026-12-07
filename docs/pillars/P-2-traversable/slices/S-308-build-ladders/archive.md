# Archive — S-308 Build ladders

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Choose ladders: `generators/ladders.py`, `ZoneSpec.ladders`, the sidecar's ladder list | `6b0f43bc` |
| 2 | Build the ladder: ledge, hatch and dry-well ends, the `OBJ_LADDER_<RACE>` model placed in the ZON | `d2e5853a` |
| 3 | Gate climbs: `traverse.find_climbs`, ladder corridors judged by their climb | `b01eebcf` |
| 4 | Acceptance: [step 308](../../../../acceptance/S-308-build-ladders.md) | `24e17557` |

## Decisions

1. **Build ladders is step 308** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A ladder also takes a plain ramp** (task 1, `6b0f43bc`). Our layouts plan no stairs in the 14-45 u band (stairs climb 76-110 u, giants 260 u), so step 240's band alone chose none. A ramp in the band is rebuilt level with a ledge face or a hatch alcove (the "leg" site). A planned stair in the band still becomes a dry well (`shafts.build_shaft`, water None).
3. **Never the only way to ANY room until [P-2-101](../../OPEN.md#p-2-101)** (task 1): `ladders.ways` keeps every room reachable there and back without the ladder (drops count one way only).
4. **Plain corridors only** (task 1): no shaft, pit, bridge, drop, threshold or transition; a ramp also has no roughness, path, wind or entry shape. This is why raced graph moderate makes no ladders (its 14 in-band climbs are all rough, pathed or thresholded).
5. **The builder chooses once** (task 1): `ZoneSpec.ladders` is None until `ZoneBuilder.build` calls `ladders.choose`; after that it is a list (maybe empty) and a rebuild only refreshes it. A built spec's dict gains `"ladders": []`.
6. **Owns widened** (tasks 2 and 3): `generators/geometry.py` beyond the corridor ends (`stair_layout`, `tower_stairwells`, `_shaft_water`, `_ladder_leg`, `add_corridor`, `_add_planned_stair`); `generators/builder.py` `stair_shape` ("ladder"), the connector record, `texture_manifest` and the GLB's "ladders" mesh; `generators/pipeline.py` `_room_gate` (reads the placed models once and reuses a cached Shell only when its ladders match: the Shell cache key ignores placements). No file another worker owns was edited.

## Follow-ups

- Ladders are rare at stock's share: none in the card's named seeds (raced graph moderate 12/16, 2001-2010; dungeon 1-10). Dungeon 12 dramatic, seeds 200 to about 1345: 7 ladders (476, 485, 915, 1012, 1070, 1097, 1345). Consider a share measured over stock's in-band climbs only, or let rough and pathed ramps take one.
- The Map and the eqmap don't mark a ladder corridor (`generators/mapview.py`, owned elsewhere in this batch).
- A dug race's ladder (pole and rungs in a pit) is not built; builder races and the default only.
- The traverse Shell cache key (`SHELLS`) ignores ladder placements; only `pipeline._room_gate` checks `Shell.ladders` before reusing one. Fold the placements into the key.
- Not looked at in the 3D viewer: the ledge and hatch builds (seeds 476, 1012; acceptance 308.1 and 308.2). Only a top-down matplotlib render of seeds 17 and 20 at share 1.
- Still open from step 240: [P-2-101](../../OPEN.md#p-2-101) (in-client climb), [P-2-102](../../OPEN.md#p-2-102) (NPC links), [P-2-103](../../OPEN.md#p-2-103) (the lean field). [P-2-112](../../OPEN.md#p-2-112) is done here: ladders take `spec.dungeon_theme`'s wood and list it in the texture manifest.
