# 10 — The vent, low

Index entry: [`tasks.md`](../tasks.md) task 10. On [task 3](03-sides.md)'s branch, right after it: both edit `_add_lava`.

## Goal
[S-494-Req-5](../requirements.md#s-494-req-5), as picked in [task 9](09-pick-vent.md): a lava pool's vent is a small cup of rock in its lava, a third of the way up to the floor.

## Done when
- [x] In [`generators/geometry.py`](../../../../../../generators/geometry.py) `VENT_RISE = 1 / 3` replaces `VENT_OVER_H` and `VENT_OVER_MAX`, comment and all. In `_add_lava` ([`generators/mesh/liquids.py`](../../../../../../generators/mesh/liquids.py)) the vent's top is `pool.surface + VENT_RISE * (room.floor_z - pool.surface)`.
- [x] **The cup's inside is a funnel.** [Step 489's task 3](../../../../P-2-traversable/slices/S-489-closed-rooms/cards/03-feet.md) laid a level face of solid rock under the crater's lava. Under the rim that is a floor under lava, which `test_no_floor_under_a_lava_region_and_the_lava_is_passable` refuses. A passable one is refused by the file check. So in `_add_vent` each side of the lip is one solid triangle, from the lip down to one point under the middle, `VENT_FUNNEL = 1.25` of the crater's radius below the lip. It is too steep to stand on (its normal's z is 0.59). The level face goes.
- [x] `test_a_lava_vents_crater_has_a_rock_floor_under_its_lava` in [`tests/test_closed.py`](../../../../../../tests/test_closed.py) holds the funnel instead: rock lies under the whole sheet, solid and too steep to stand on.
- [x] A new test in [`tests/test_lava_pools.py`](../../../../../../tests/test_lava_pools.py), on seeds 1, 6 and 11 of its `specs` fixture. It takes the faces over the lava at the vent's place (`vent_plan`) that are less than 3 over the floor; higher ones are the roof. None is higher over the lava than a third of the way to the floor. It fails before the change: seed 1's `lava_1` stands 15.06 over its lava, and the floor 12.56.
- [x] The judged forge and mine (graph layout, 16 rooms, `lava_forge` seed 1787743069 and `mine_delve` seed 755761110) keep 0 gaps by `analyzer.closed.closed_report`, and `python main.py generate` writes both: its walk gate and its file check pass.
- [x] Before and after pictures from the three places of the sheet, looked at. They are in the judged forge's `room_6`, each an eye and the point it looks at: (270.4, 93.2, -86.9) to (256.2, 79.1, -88.5); (250.7, 74.7, -86.9) to (233.6, 45.1, -95.4); (233.6, 69.3, -86.9) to (233.6, 45.1, -99.4).
- [x] One `Behaviour:` commit. Only cases that hold lava move: `tint_lava`, `dungeon_hewn`, `dungeon_levels`, `districts_abandoned`, `cp_dungeon`, `server_dungeon`.
- [x] Quick tier: with the branch's last task.

## Pitfalls
- Don't run the lip's wall down to the pit's bed instead: its foot then stands on no edge of the bed, and `test_a_pits_bed_meets_its_sides_edge_to_edge` fails.
- An island in the lava is set away from the vent (`generators/semantics.py` reads `vent_plan`). Leave that as it is: no island moves.
- The pool must be deeper than the funnel. In 193 vents of forges and mines, six races among them, its point stayed 13.6 or more over the bed.

## Result

✔ 613e2a50 · quick: 6603 passed, 1 failed (a byte pin, recorded after; its file then passed); gate and full: lead batch
