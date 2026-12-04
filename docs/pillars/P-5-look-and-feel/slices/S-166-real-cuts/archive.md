# Archive — S-166 Real cuts

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | 1362 builds (102218 Props, 6489 in Groups) swept for real cuts: none by a stacked or Group Prop; 4 by a lone floor Prop, each dropped | `78ff6798` |

## Decisions

1. **Real cuts is step 166** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **No stacked or Group Prop cut floor in 1362 builds, so no fixture** (task 1): the sweep (`ZoneBuilder` alone,
   Decor set, the check's named Props logged at `builder.moved_props`) found 4 real cuts, each a lone floor Prop.
   The Group move stays checked on the said cut in `tests/test_decor_cut_drop.py` only.

## Follow-ups

- **No stacked or Group Prop cut floor in 1362 more builds** (step 121's 160 plus these: every dungeon theme at
  large and huge, five races, city and outdoor dungeon small to huge, sparse to dense, dense features and clutter
  10, the classic layout, city and outdoor dungeon seeds 41-120): the Group move is still checked on a said cut only.
- **A lone floor Prop that really cuts floor drops; no spot `move_spots` offers keeps it**, 4 of 4 real cuts:
  `CANDLEABRAUNLIT200` (dungeon corrupted_sanctum, 6 rooms, seed 401, sparse and normal), `CANDLEABRA200`
  (war_city, 7 rooms, dense, seed 610), both `dressing.altar props[0]`, and `LROCK308` (mine_delve, 7 rooms, dense,
  seed 603, `every props[2]`).
