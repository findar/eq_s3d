# Archive — S-117 Stair shapes

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Real flights: Stairs climb in real flights, landings as wide as the stair; Stock-deep landings between flights in a line; Recapture the tomb golden for real flights; Re-record outdoor_tomb_goblin for stock-depth landings | `2bd38152`, `f9ac53fb`, `a07b754f`, `2fb6152e` |
| 2 | Waterfall column: A water column is a waterfall in a dry shaft | `ac4e6ac4` |
| 3 | Smooth ceilings: A spiral stair's ceiling is a smooth sloped lid | `37c5b047` |
| 4 | Acceptance section: Acceptance file, task results, decisions and follow-ups | `d878da42` |
| 5 | The look: dropped 2026-12-21: replaced by step 140, and step 368 for the seed-13 column | — |

## Decisions

1. **Stair shapes is step 117**. Opened from open items whose files no step in flight owns.

2. **A real flight climbs at most 2 H** (task 1, `generators/geometry.py`). `FLIGHT_RISE_H` = 2 (a real flight is
   10-16 risers of about a tenth of a body height, building codes stop it at about 12 ft): a human's flight is 12 u,
   six of stock's 2 u risers, a giant's 44 u. A landing is `LANDING_H × H` deep (stock's p50) and a Switchback's
   turning (far) landing at least its lane: building codes ask a straight run's landing for no more than about
   4 ft, and corridor-wide landings between flights in a line made stairwells ~22 u deeper that stood in rooms
   (the lead's batch: `test_big_races_keep_their_loops[ogre]`, ogre fortress 20 rooms seed 0, corr_8's
   stairwell over room_14 and its spiral over room_7, a loop dropped). A
   Switchback holds an even count of flights (as many per lane), so its second lane no longer starts with a level
   stretch a flight and a landing long. Balanced flights under a 2 H cap are never under 1 H once a stair has two.
3. **A water column is a waterfall in a dry shaft** (task 2, `generators/shafts.py`). The water region is a pillar
   (`column_rect`: 0.6 of the lane on a side, 8 u at least, flush with the leg's edge before the upper square), the
   shaft (`shaft_rect`) the stairwell's two lanes along the leg and two lanes deep, the rest of the stairwell left
   solid; the pillar's falling faces run floor to ceiling, a 0.5 u pool rings its foot (drawn only). Owns widened:
   the water column lives in `generators/shafts.py`, not `builder.py` (no builder edit); `tests/test_shafts.py`.
4. **A spiral's lid is smooth** (task 3, `geometry.spiral_lid`): a corridor height over the higher floor at each
   change of floor, sloping evenly between; the level doorways keep their ceilings, and a stair walked down meets
   its lower doorway under one lintel.
5. **Owns widened for a test the flight rule moves** (task 1): `tests/test_level_sidecar_maps.py`'s spiral record
   reads the spiral fixture's flights (3 -> 6), one line.
6. **The landing fix moves the acceptance spiral** (task 1, after the lead's batch): with stock-deep landings the
   30-room seed 13 climb fits a Switchback, so test 117.3 is now seed 35's corr_15 room_1→room_4 (validated in one
   attempt), and the file's landing wording follows Decision 2 (task 4's file, edited under task 1).
7. **Long stairs turn at each landing** (2026-12-02: a long climb turns at every landing like a real stairwell, rather than going back to fewer, longer flights): step 118 folds them into stair towers.

## Follow-ups

- **A long climb is a long run in each lane.** A Switchback turns once, so a 102 u human climb (17 H) is five
  flights and four landings in a line per lane, a stairwell about 158 u deep (141 u at step 38's flights). Folding it
  more than once without one tread over another (a stair tower's turns) takes the same floor area, so it is no
  shallower beside a leg two lanes long; only narrower lanes in a four-lane fold on a longer leg, or fewer, longer
  flights (the user's open question), shrink it (task 1).
- **The winding test passes by chance.** `test_winding_two_strays_clearly_more_than_one` passes again (wind1 0.2195 ->
  0.2000, wind2 0.2162), but only because cave seed 6 at winding 1 moved a stair and its corridor room_1-room_4 became
  angled. The cave the batch caught (seed 2 at winding 2) still loses its stair room_2-room_5: its stairwell is 4 u
  too deep and shares a 16 u conflict cell with corridor room_9-room_7, and the corridors' `rough` draws shift with
  the count. A fix is longer flights, a narrower four-lane fold the layout tries on a clash, or the user's call (task 1).
- **Risers round down from stock's 2 u.** A Switchback's flights hold as many risers each, so a 102 u climb in ten
  flights is 60 risers of 1.7 u, not 51 of 2 u. Sharing the risers out (some flights a riser longer) keeps 2 u and
  trims the stairwell ~12 u; not done here, as the two batch tests didn't need it (task 1).
- **Spirals are rarer.** Real flights and wide landings lengthen a spiral's walk line, so its square grows and wins
  against a Switchback's stairwell less often: 30-room dungeons, seeds 1-40, 4 of 217 stairs -> 1 of 213 (stock 7 %).
  A spiral could turn more than once (stock's p50 is 434 degrees) if a tread over another were allowed (task 1).
