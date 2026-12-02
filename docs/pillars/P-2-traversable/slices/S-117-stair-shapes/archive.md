# Archive — S-117 Stair shapes

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Stair shapes is step 117** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A real flight climbs at most 2 H** (task 1, `generators/geometry.py`). `FLIGHT_RISE_H` = 2 (a real flight is
   10-16 risers of about a tenth of a body height, building codes stop it at about 12 ft): a human's flight is 12 u,
   six of stock's 2 u risers, a giant's 44 u. A landing is at least `max(LANDING_H × H, corridor width)` deep. A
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

## Follow-ups

- **A long climb is a long run in each lane.** A Switchback turns once, so a 102 u human climb (17 H) is five
  flights and four landings in a line per lane, a stairwell about 180 u deep (143 u before). Folding it more than once
  (a stair tower's turns at every landing) needs a new stairwell shape the layout can clear (task 1).
- **Spirals are rarer.** Real flights and wide landings lengthen a spiral's walk line, so its square grows and wins
  against a Switchback's stairwell less often: 30-room dungeons, seeds 1-40, 4 of 217 stairs -> 1 of 213 (stock 7 %).
  A spiral could turn more than once (stock's p50 is 434 degrees) if a tread over another were allowed (task 1).
