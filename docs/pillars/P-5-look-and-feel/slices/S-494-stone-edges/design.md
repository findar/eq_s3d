# Design — S-494 Stone that meets its edges

Index entry: [`tasks.md`](tasks.md). Requirements: [`requirements.md`](requirements.md). Causes read on master `f5fcc1f9`, 2026-12-25.

## 1. No frame on the plain dungeon brick

`semantics._apply_tag_materials` calls `materials.apply_door_surrounds` while the walls of a room with no picture set of its own are still named plain `wall`. That name has no recipe, so `door_frame` answers "". `LayoutGenerator` names it `dungeon_wall` afterwards (`_add_default_materials`), and nobody asks again. A trace of the war city's plan: the call runs twice and gives a frame to 0 of 16 rooms each time; by the time `wall_styles` starts, all 16 are `dungeon_wall`; 13 still are at the end, and should be framed.

So the frames are asked for once the names are final, and before `wall_styles._apply_look` takes them off rock walls (`_unframe`): `_draw_rooms`, right before `_apply_look`, is one such place. A plan that never reaches the wall styles still needs its own call.

## 2. A strip of wall across a doorway's floor

[Step 301](../S-301-door-sill/tasks.md) lays a sill, 8 u deep, where a passage's paving would jump at a door, in the room's wall picture (`geometry.sill_material`). Bricks on edge read as a wall that fell over; in the ice keep it is a cliff, and in the sunken ruin a brick no wall there wears. Its archive left the material to a look, and says that stock mostly lets the paving jump.

The rule: **a sill is the doorway frame's own stone, and a doorway with no frame has none.** The frame's picture has a head strip: large dressed stones side by side, a third of the picture tall, which is 8 u at the frame's size. Laid flat with its length across the opening, that strip is a threshold.

## 3. The sides of a pit

`mesh/liquids._add_lava` cuts every pool, pit and sunken floor out of a room's floor and builds its sides. It gives them the floor's material, though its docstring says rock sides, and measures the picture's run from the start of each rim edge, so the picture starts again at every corner.

The rule: a side takes the room's wall (its `wall_base` where the wall is dressed over one: bones line no pit), and the run goes on round the rim from its sharpest corner, as a room's walls do (`mesh/rooms._loop_runs`). The height stays the world's, so its courses are level with the walls'. The bed keeps the floor's material.

## 4. A carving that loses its side

Two places say where a panel goes. The brief (`textures/brief.py`) works it out from the recipe's drawn wall and tells the painter. The build (`textures/factory.matched_layout`) works it out from the painted wall. They agree where both walls have the same joints. Read on 2026-12-25, left and right side as a share of the picture's width:

| Set | The brief | The build |
|---|---|---|
| fortress | 0.31 to 0.69 | 0.31 to 0.68 |
| temple | 0.35 to 0.75 | 0.35 to 0.75 |
| wizard_lair | 0.36 to 0.73 | 0.27 to 0.65 |
| tomb | 0.40 to 0.73 | 0.19 to 0.53 |

The rule: the painted wall says **where on the wall** a panel sits, so that its sides break the joints. The brief says **which part of the picture** is the carving, when a pack painted that picture. So the piece's UVs are moved along by the difference. A panel we carve ourselves from the wall's picture (`matched.carve`) uses the wall's own layout for both, as now. The same holds for a frieze's rows.
