# Archive — S-252 Floor joins

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `_trim_door_floors` cuts a corridor's floor at its room's wall plane: same-height floor overlap at doors 2088 u² over 58 doors to 0 (dungeon seeds 1-10), every flush door still meets the plane across its width | `9952e754` |
| 2 | A lava pit's bed runs through every side's bottom corner, fanned from its middle: no T-junctions (lava_forge seeds 1-20) | `6e789b88`, `4de7567e` |

## Decisions

1. **Floor joins is step 252** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A corridor's end floor is cut at the room's wall plane after it is built** (task 1, `_trim_door_floors`): one pass after every builder, so no route, draw, wall or ceiling moves; only faces lying on the room's floor past the plane are cut. Dungeon seeds 1-10: coplanar overlap 2088 u^2 over 58 doors to 0. `_corridor_openings` takes an optional corridor list (a door-opening helper, outside the end floor, one argument).
3. **A lava pit's bed is fanned from its centroid over every side's foot** (task 2), so its ring has the sides' split points as corners.

## Follow-ups

- **A ramp or rough corridor that starts its slope at the door point, 2 u inside the room**, still crosses the room's floor (not coplanar: it rises out of it or dips under it, up to 0.44 u at the plane; dungeon 2 corr 3, 7 corr 3). Starting the slope at the wall plane moves the route's run-out.
- **The corridor's walls (and ceiling) still run 2 u into the room** past the door's jambs; only the floor was trimmed.
