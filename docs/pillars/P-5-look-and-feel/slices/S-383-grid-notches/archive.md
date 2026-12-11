# Archive — S-383 Grid notches

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A grid room's corner notch stops `FACET_CLEAR` short of a door's floor (`_corner_reach`): plain Boxes 32 to 2 (both voronoi), strips 0, lips by a door 188 on the same doors; six room recordings and goldens re-recorded | `fef6c4b5`, `0cbfef43`, `f2b4fd45` |
| 2 | Acceptance section | `da324ad5` |
| 3 | The user's look passed, 2026-12-09: "383: looks good" | — |

## Decisions

1. **Grid notches is step 383** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A grid room's corner notch stops short of a door's floor, as a facet corner does** (task 1): `_grid_cells` takes the Core, Throats and collars; a corner Cell's outer triangle that any of them reaches into has its slant moved toward the Box's corner until it stands `FACET_CLEAR` off them all (`_corner_reach`, shared with `_facet_cells`), the Cell whole where a leg falls under `LINK_MIN`. A triangle none of them reaches is drawn as before. Over step 355's sweep: plain Boxes 32 to 2 (both voronoi), strips 0, lips by a door 188 on the same doors. Growth can then take a farther whole triangle in place of the smaller cut ones (2009 moderate room_11: one big notch became three smaller), as the shape's score asks. Nothing in geometry.py changed.
3. **The room recordings re-recorded** (task 1): six of them (`tests/fixtures/rooms/`), whose grid rooms moved; with the step 6, walls_mixed built and tomb goldens.

## Follow-ups

- Two voronoi rooms in step 355's sweep still fill their Box (raced 2010 room_5, graph 39 room_2, both a blob with four doors).
- Not seen in 3D by the worker: 2009 dramatic room_1 and 2002 room_0 are measured only (fill, strips, lips).
