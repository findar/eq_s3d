# Archive — S-489 Closed rooms

## What landed

## Decisions

1. Opening (2026-12-25): the check comes before the fixes, so the fixes are proved by it. It joins the gate last, and only after a sweep with no false alarm. Cities, wilderness and outdoor dungeons are not judged.
2. Task 1: `analyzer/closed.py` leaves out what is see-through, so on a real build a rail well's `rail_clear` panel hides nothing. An archive read back (`scene_of`) has no surfaces and keeps the panel, as the prototype did. Task 3 has one more post foot to close than design says in the wizard's lair (10) and two more in the tomb (3): the same fault on other storeys, seen through the panel.
3. Task 3's three causes were traced by the lead on 2026-12-25, each with its fix proven in memory; the pit's was not known when the step opened. The limit of 12 more triangles a stair is dropped: a post needs an underside, two triangles, and shorter ways leave the posts at a well's edge open.
4. Task 2: the wall over a low door has a face turned to the passage, which is no jamb. `rooms._hole_edges` counts only wall faces turned into the room, told the inward side by its caller.
5. Task 3: one gap is left open on purpose, the drop's ledge (a floor 2 u into the lower room with nothing under it). Cutting it at the wall contradicts `test_wind_route_mesh` (the ledge keeps its floor), an underside fails the walk gate. Task 4 refuses such a dungeon: 7 of the sweep's 199.
6. Task 4: the check looks round only from a place a player fits at (a post inside a dais reported a closed room open).

## Follow-ups

## Notes

- Hairline cracks don't count as gaps, and a dungeon has about eight (narrower than 0.3 u, seen from no more than a step away). One look in 160 can still slip through one: a goblin's tomb (seed 724) is refused for a slit of 0.06 u.
- To close the drop's ledge: end the floor at the lower room's wall and change what `test_path_strip_pieces_and_ends` holds of a drop. It was tried on 2026-12-25 and closes all seven; worth it only if refusals turn out to be a nuisance (7 of 199).
