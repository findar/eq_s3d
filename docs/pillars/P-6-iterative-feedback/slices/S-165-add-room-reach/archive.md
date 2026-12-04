# Archive — S-165 Add room reach

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `add_room` tries a Z hall (the layout's own route) where the straight flat one is blocked, and a ramped hall under a hill: refused adds 9 to 7 of 36, all 34 applied adds pass the gate; every op of P-6-1 is supported | `7629821f` |

## Decisions

1. **Add room reach is step 165** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A blocked add reaches by a Z, or under a hill a ramp (task 1, P-6-13).** When no straight, level hall fits, `_reach_room` tries the same walls, doors and sizes (gaps to twice the median) with the new room shifted along the wall up to two of its widths each way, so its hall is the layout's own Z route; every anchor is tried straight first, so a step 85 add and any saved replay draw the same rooms. An L can't arise: `routing.exit_axis_x` gives both ends of a pair the same axis. A ramp (10-40 up or down, at most `max_grade` over the carrying run) is tried only under a hill, where the Envelope bounds a room in height; in a dungeon or city clearance is judged in plan whatever the heights, so a ramp frees nothing.
3. **The sweep (task 1).** Step 85's script wasn't kept; it was rebuilt as 9 zones (classic locks dramatic, districted graph dramatic, cave graph, graph locks, graph water, city, classic flat, 18-room graph dramatic, 8-room outdoor dungeon) x 4 drawn targets, through the edit route with one candidate. Refused: 9 of 36 before, 7 after; plus a 5-room outdoor dungeon (seed 1) at every room, 3 of 5 refused before and none after (room_0 by a Z ramping down 10). All 34 applied adds pass the gate, and none moves a room or hall that was there. P-6-1: no op answers "not yet supported" (`UNSUPPORTED` has been empty since step 85).

## Follow-ups

1. Seven of 36 adds are still refused: six graph-dungeon rooms hemmed in by rooms and halls on every wall (twice the gap, four widths of shift or half-size rooms place none of them either), and an outdoor dungeon's entrance room at the hill's edge, where a room off any other wall leaves the hill or meets the Tunnel or the Apron. Reaching them would need a hall that crosses another in plan (a bridge) or a room stacked over another, which the walk gate's in-plan reading of floors doesn't allow yet.
