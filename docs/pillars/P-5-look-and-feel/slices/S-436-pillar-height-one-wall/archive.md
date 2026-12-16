# Archive — S-436 Pillar height and one wall

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Pillar height and one wall is step 436** (the user's look at step 397, 2026-12-12: 397.1 "if we have any kind of pillar we should have taller ceilings"). Opened from the user's look.
2. **A pillared room stands one Size_Class step taller** (task 1): `semantics.PILLAR_LIFT`, the height band's class step (x1.41), on a room with a pillar Feature or a boulder whose top reaches half its plain height (`STUMP_SHARE`; goblin warren seed 1 room_8's "pillars" are two such boulders, 0.64 of its 15 u). Stock gives no lift of its own (18 dungeons' pillared chambers over their plain ones: 0.4-1.7, median 1.0), so the step is the user's ask in the band's own unit. Kept in the race's band and a `SLAB` under any room or corridor leg over the room; none in an outdoor dungeon (the hill's cover).
3. **The lift is applied when the Features stand** (task 1), since they are chosen after the room's size and walls: `room_layouts.apply_features` lifts the room and keeps `[plain, lifted]` in its layout record as `pillar_lift`; dressing it again starts from the plain height, and `wall_styles` draws the roof's relief by it, so a re-dress changes nothing. Owns widened for that: `generators/room_layouts.py` (the call) and `generators/wall_styles.py` (the relief's height); the rule is in `generators/semantics.py`.

## Follow-ups

- An outdoor dungeon's pillared rooms take no lift: its rooms stand as high as the hill's cover allows, and the cover isn't on the spec when the Features stand (step 436 task 1; [P-5-384](../../OPEN.md#p-5-384), parked).
- A waterfall pillar in a stairwell (`shafts.py`) is a corridor's, not a room's; its shaft's ceiling is unchanged (step 436 task 1; [P-5-385](../../OPEN.md#p-5-385), parked).
