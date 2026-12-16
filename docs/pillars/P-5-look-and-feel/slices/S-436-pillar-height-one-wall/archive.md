# Archive — S-436 Pillar height and one wall

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Pillar height and one wall is step 436** (the user's look at step 397, 2026-12-12: 397.1 "if we have any kind of pillar we should have taller ceilings"). Opened from the user's look.
2. **A room's drawn finish shapes it; its rules' finish dresses it** (task 2). A room's wall style still comes from the finish it drew, but its surfaces' look (theme or rock) comes from `look_finish` on its layout record (`room_scales._set_look_finish`): the middle (lower) drawn finish of its dungeon's rooms (one District, theme and wing), so a dungeon's walls match and a wide or two-humped blend (a themeless dungeon) still draws its look afresh each zone. A room whose own Layers (its type: vault, throne, dragon_lair...) move its peak finish into another style's band (`room_scales.apart`) wears that peak's look instead. Before/after over seeds 1-40 x 8 races and themes: 726 -> 0 rooms of 3840 off their dungeon's wall. A record without `look_finish` (a spec saved before S-436) keeps its drawn style's look. Owns widened to `generators/room_scales.py` and `generators/wall_styles.py`'s `apply_walls_by_finish` (the pick lives there, not in `textures/library.py`).

## Follow-ups
