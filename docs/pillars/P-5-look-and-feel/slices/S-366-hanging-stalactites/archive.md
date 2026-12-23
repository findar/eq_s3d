# Archive — S-366 Hanging stalactites

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Hang them, thin the rocks: Stalactites hang, nothing floor to ceiling; rocks to stock's count | `ef666d6b` |
| 2 | Acceptance section: Acceptance for hanging stalactites and stock's rock count | `9d899235` |
| 3 | The look: dropped 2026-12-21: the look passed; what was left is P-5-267 | — |

## Decisions

1. **Hanging stalactites is step 366**. Opened from open items whose files no step in flight owns.
2. **Nothing stands floor to ceiling; the column mode is gone** (task 1): step 348's scale-to-ceiling, 357's buried
   ends and 359's column fits and wall moves are removed. A blunt-topped column (catalogue `column` share >= 0.5,
   `column.points` top under `POINT_MIN` 1 u: KDSTALAG200, CDSTALAG101, WARRENSTALAG200) stands in no room with a
   ceiling and no such room's chooser draws it; a pointed-top one (SLCSTALAG404, CDSTALAG102) stands free. A
   stalagmite (kind `stalactite` on the floor) keeps 359's sunk foot and shows at most `HANG_SHARE` (0.75) of the
   room's height over it; a stalactite on the ceiling is at most that long. Too long, a stalactite-kind model takes a
   smaller scale, never under stock's `observed.scale` p10; any other ceiling model hangs only where it fits as is.
3. **Rocks and rubble are capped at stock's p90 count for the room's floor** (task 1): kinds rock, mound, debris and
   brick, at Sparse and Normal decor, in rooms (not corridors or Sites); `STOCK_ROCKS` by reached floor: under 4000
   u^2 2, 8000 3, 16000 4, 32000 8, else 15, the p90 by area of finding 1's 15 dungeons' rooms (decor_survey's room
   split). A line drawing more places what is left and logs a `stock's count` drop. A room's Dressing counts but is
   placed whole. Dungeon bands stay in at four roll salts (furniture .120-.133, raised .040-.059, debris .471-.489).

## Follow-ups

- A large floor rock can still nearly fill a low spot: TRTSTONE101 (kind rock, 3.25 scale) stood 15.6 u in a 16.2 u
  spot in one Dense cave over seeds 1-40 (and one Normal before). Only stalactite-kind models keep to 0.75 of the room.
- A boss's `behind` stalagmite drops where its only fit is past 0.75 of the room at stock's smallest scale
  (SLCSTALAG404's p10 is its one stock scale, 1.0): cave seed 7's room_4 lost it. Not seen in 3D.

## Notes

- The P-5 DESIGN's column mode (`_column_sink`) was to be rewritten at the close: it is gone from the DESIGN, which now says
  nothing stands floor to ceiling, so nothing is filed (2026-12-23).
