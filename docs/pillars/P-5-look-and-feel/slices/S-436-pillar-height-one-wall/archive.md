# Archive — S-436 Pillar height and one wall

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A room with a pillar, or a boulder half its height, stands one size-class step taller (`semantics.PILLAR_LIFT`), kept in its race's band; pillared rooms under their median plain peer 447 to 0 of 611 | `1a1b3062`, `aa120a4a`, `cbfd0e0b` |
| 2 | One dungeon, one wall: a room's surfaces take the look of its dungeon's middle drawn finish (`look_finish`), unless its own type sets it apart; rooms off their dungeon's wall 726 to 0 of 3840 | `5ff10939` |
| 3 | The look section | `dce56f51` |
| batch fixes | The cases the wing layers and the batch moved: tag looks stay on their rooms, an outdoor dungeon's rooms dressed as its own, a pool clear of other pools' rims, a treasury's dead ends, re-pins | `8a880d19`, `9944a25d`, `8963d8a9`, `9dcddb31`, `e0ac34dd`, `ee8d8cac`, `a88fdd54`, `a8872b64` |
| 4 | The look: 436.1 passed 2026-12-16; a plinth lifts its room as a pillar does after the first look; 436.2 passed 2026-12-23, both rooms stand clear over their pillars and plinths | `5f48bd29` |

Committed on master (16 commits). Batch over `a88fdd54`: gate 855 passed; full 8095 passed. The lead's batch over `d69a8b60` holds it: gate 887 passed; full 8289 passed, 5 failed, all 5 pass alone.

## Decisions

1. **Pillar height and one wall is step 436** (step 397's look, 2026-12-12: 397.1, any room with a pillar wants a taller ceiling). Opened from that look.
2. **A pillared room stands one Size_Class step taller** (task 1): `semantics.PILLAR_LIFT`, the height band's class step (x1.41), on a room with a pillar Feature or a boulder whose top reaches half its plain height (`STUMP_SHARE`; goblin warren seed 1 room_8's "pillars" are two such boulders, 0.64 of its 15 u). Stock gives no lift of its own (18 dungeons' pillared chambers over their plain ones: 0.4-1.7, median 1.0), so the step is the user's ask in the band's own unit. Kept in the race's band and a `SLAB` under any room or corridor leg over the room; none in an outdoor dungeon (the hill's cover).
3. **The lift is applied when the Features stand** (task 1), since they are chosen after the room's size and walls: `room_layouts.apply_features` lifts the room and keeps `[plain, lifted]` in its layout record as `pillar_lift`; dressing it again starts from the plain height, and `wall_styles` draws the roof's relief by it, so a re-dress changes nothing. Owns widened for that: `generators/room_layouts.py` (the call) and `generators/wall_styles.py` (the relief's height); the rule is in `generators/semantics.py`.
4. **A room's drawn finish shapes it; its rules' finish dresses it** (task 2). A room's wall style still comes from the finish it drew, but its surfaces' look (theme or rock) comes from `look_finish` on its layout record (`room_scales._set_look_finish`): the middle (lower) drawn finish of its dungeon's rooms (one District, theme and wing), so a dungeon's walls match and a wide or two-humped blend (a themeless dungeon) still draws its look afresh each zone. A room whose own Layers (its type: vault, throne, dragon_lair...) move its peak finish into another style's band (`room_scales.apart`) wears that peak's look instead. Before/after over seeds 1-40 x 8 races and themes: 726 -> 0 rooms of 3840 off their dungeon's wall. A record without `look_finish` (a spec saved before S-436) keeps its drawn style's look. Owns widened to `generators/room_scales.py` and `generators/wall_styles.py`'s `apply_walls_by_finish` (the pick lives there, not in `textures/library.py`).
5. **A plinth lifts its room as a pillar does** (the look, 2026-12-16). Human fortress seed 1 room_5 read cramped: two plinths, 7.5 and 6 u, in a 15.3 u room, each carrying a statue or centrepiece that stands well over its own top. `semantics.pillared` now counts any plinth, so room_5 stands 21.6 u. The look's fortress room_8 had moved since the look was written (the wing layers re-drew the plan): its four-pillar rooms are now room_1 and room_2, and the look points there.

## Follow-ups

- An outdoor dungeon's pillared rooms take no lift: its rooms stand as high as the hill's cover allows, and the cover isn't on the spec when the Features stand (step 436 task 1; [P-5-384](../../OPEN.md#p-5-384), parked).
- A waterfall pillar in a stairwell (`shafts.py`) is a corridor's, not a room's; its shaft's ceiling is unchanged (step 436 task 1; [P-5-385](../../OPEN.md#p-5-385), parked).
- The wing layers (fixed forward on master after step 436): a wing drawn first in a stage crowds out the base set's side rooms ([P-7-186](../../../P-7-engaging/OPEN.md#p-7-186)), and the rule loader doesn't refuse a boss room type off the deep room ([P-7-187](../../../P-7-engaging/OPEN.md#p-7-187)).
