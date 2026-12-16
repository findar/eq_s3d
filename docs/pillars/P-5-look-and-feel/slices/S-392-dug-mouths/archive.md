# Archive — S-392 Dug mouths

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A plain rough passage's mouth dug out of its wall (splay, head and depth; the room's opening widened to match); a breach passage's ceiling ends at its rim, no gap | `411f3bdb`, `92b9bf05` |
| 2 | Acceptance: [step 392](../../../../acceptance/S-392-dug-mouths.md) | `0ae558c2` |

## Decisions

1. **Dug mouths is step 392** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The user's look was a pre-391 build, where room_11's link to room_10 was a breach (task 1).** The server's seed 2002 builds that day came from code before step 391's merge (`3ed9afc9`): room_11 stood at y 145 to 221 and its link to room_10 was corr_1, a breach. The "incursion" frame was the breach's slanted broken wall and rim band. On master the link is corr_2, a plain rough winding passage.
3. **The gap was the breach passage's ceiling running past the rim (task 1).** The rim rock stands `BREACH_SET_BACK` (0.1 u) behind the wall plane, but the passage's ceiling ran on to the plane, so a 0.1 u strip with an open front edge showed under the broken wall's head as a thin dark line. `_trim_breach_head` now cuts the passage's down-facing faces at the rim's face. Ceiling slivers on step 355's sweep: 38 of 38 breach rims before, 0 after.
4. **A rough passage's mouth splays out of its wall (task 1).** Each plain rough door end (`mouth_rough` > 0; no frame, breach, steps, bridge, shaft, pit, ladder, drop, hidden or entryway) draws per door `MOUTH_SPLAY` 2.5 to 4 u out along the wall each side, a head `MOUTH_HEAD` 1.5 to 3 u over the top, back to the passage's own section over `MOUTH_DEPTH` 2.5 to 4 u (`room_mouths`). The room's wall opening widens to match (`_wall_openings`, outline rooms split their floor, roof and wall edges at the splay ends). A side is held square where it would cross a neighbouring door, the wall's end or its `DOOR_COLLAR`, where relief lifts the floor beside the door, or where the room is too low for the head; a door with a transition within the splay's run, a raised floor or a shared opening keeps its square mouth.
5. **Owns widened to `analyzer/traverse.py` `check_outline` and `generators/transitions.py` `_doorways` (task 1).** The walk gate holds a splayed mouth's edges on the wall plane as a door's (`mouth_strips`), as it does `_door_strips`; `wall_seams` measures a seam from the splayed opening, where the passage's wall now meets the room's. Nothing else in either changed. The door-join tests (`test_floor_joins`) and the route strip test (`test_wind_route_mesh`) read a mouth's opening as its door the same way.
6. **A route line's strip that already ends on the wall plane splays its end section (task 1).** `_add_winding_leg` finds the door by the plane itself there (`door_at` wants an end inside the room), so cave and warren route passages dig out too.
7. **Owns widened to `generators/resize.py` `_affected` (task 1).** A mouth reads its room's walls (relief, roof, wall ends), so a resize that redraws a room can change a passage's mouth whose door stayed put (graph16 s2 corr_0, graph12 dramatic s7 corr_1 in `test_resize`). Such a passage joins the Affected_Set and is rebuilt with the room.

## Follow-ups

1. **Mouths beside relief and in low rooms stay square (task 1).** On step 355's sweep only 81 of 528 plain rough door ends lose every sharp turn. Of the 386 mouths drawn, 148 low and 167 high sides are held square, mostly where the room's relief lifts the floor beside the door, and 60 heads where the room is too low or its roof hangs; 115 more ends get none (a seam or frame in the splay's run, a shared opening). A splay whose floor follows the room's relief along the plane, and a head that follows a hanging roof, would dig those too.
2. **Not seen in the live 3D viewer (task 1).** Checked only with software renders of seed 2002 room_11's mouth and breach (in `F:\Dev Projects\eq_s3d-scratch\s392\`); test 392.1 and 392.2 wait on the user's look.
