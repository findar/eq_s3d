# Design — S-494 Stone that meets its edges

Index entry: [`tasks.md`](tasks.md). Requirements: [`requirements.md`](requirements.md). Causes read on master `f5fcc1f9`, 2026-12-25.

## 1. No frame on the plain dungeon brick

`semantics._apply_tag_materials` calls `materials.apply_door_surrounds` while the walls of a room with no picture set of its own are still named plain `wall`. That name has no recipe, so `door_frame` answers "". `LayoutGenerator` names it `dungeon_wall` afterwards (`_add_default_materials`), and nobody asks again. A trace of the war city's plan: the call runs twice and gives a frame to 0 of 16 rooms each time; by the time `wall_styles` starts, all 16 are `dungeon_wall`; 13 still are at the end, and should be framed.

So the frames are asked for again once the names are final, and before `wall_styles._apply_look` takes them off rock walls (`_unframe`): in `_draw_rooms`, right before `_apply_look`. The first call stays, because it settles the order the materials are added in. A city and a dungeon with the old `classic` layout never get there, and keep what they have.

## 2. A strip of wall across a doorway's floor

[Step 301](../S-301-door-sill/tasks.md) lays a sill, 8 u deep, where a passage's paving would jump at a door, in the room's wall picture (`geometry.sill_material`). Bricks on edge read as a wall that fell over; in the ice keep it is a cliff, and in the sunken ruin a brick no wall there wears. Its archive left the material to a look, and says that stock mostly lets the paving jump.

The rule: **a sill is the doorway frame's own stone, and a doorway with no frame has none.** The frame's picture has a head strip: large dressed stones side by side, a third of the picture tall, which is 8 u at the frame's size (4.8 u for the wizard's lair's brick). Laid flat with its length across the opening, that strip is a threshold. `_surround_doors` already leaves each frame's strips, and where its head's run starts, in `mb.ctx.reveals` for the passage to read.

## 3. The sides of a pit

`mesh/liquids._add_lava` cuts every pool, pit and sunken floor out of a room's floor and builds its sides. It gives them the floor's material, though its docstring says rock sides, and measures the picture's run from the start of each rim edge, so the picture starts again at every corner.

The rule: a side takes the room's wall (its `wall_base` where the wall is dressed over one: bones line no pit), and the run goes on round the rim from its sharpest corner, as a room's walls do (`mesh/rooms._loop_runs`). The height stays the world's, so its courses are level with the walls'. The bed keeps the floor's material. The vent's cone, an island and its footbridge stand in the pit and take the same stone on their sides.

## 4. A carving that loses its side

Two places say where a panel goes. The brief (`textures/brief.py`) works it out from the recipe's drawn wall and tells the painter. The build (`textures/factory.matched_layout`) works it out from the painted wall. They agree where both walls have the same joints. Read on 2026-12-25, left and right side as a share of the picture's width:

| Set | The brief | The build |
|---|---|---|
| fortress | 0.31 to 0.69 | 0.31 to 0.68 |
| temple | 0.35 to 0.75 | 0.35 to 0.75 |
| wizard_lair | 0.36 to 0.73 | 0.27 to 0.65 |
| tomb | 0.40 to 0.73 | 0.19 to 0.53 |

The rule: the painted wall says **how large** a panel is and **at which height** it sits, so that its top and foot lie on the wall's bed joints. The brief says **which part of the picture** is the carving, when a pack painted that picture. The piece's corners take that part's corners. A panel we carve ourselves from the wall's picture (`matched.carve`) uses the wall's own layout for both, as now. The same holds for a frieze's rows.

## 5. A joint that runs on past a panel

An upright joint that goes on straight up from a panel's side reads as a crack ([P-5-405](../../OPEN.md#p-5-405)). The place a panel has **along the wall** is `_set_walls`' own: it spaces the panels evenly in each stretch between doors. `matched.layout` moves the panel within the tile to break the joints, but the mesh then shifts the picture so that the panel's columns are always the same ones, whatever wall is behind it. So that move never reached a wall. In a built lair the panel's sides always show columns 92 and 188 of the panel's picture, while the wall's own picture is at 45 and 141 there, or 137 and 233, or 5 and 101.

The rule: the panel is set on the wall as a mason sets it. Its place along the wall is moved, by half a stone at most, to where neither side meets an upright joint of the course over it or under it.

## 6. Measuring

The scripts that counted these faults on 2026-12-25 are in `F:\Dev Projects\eq_s3d-scratch\evaldraw\kit\`, made to read a build of yours. In Git Bash, from your worktree:

```
export LOOK_REPO="<your worktree>" LOOK_OUT="<your scratch folder>" PYTHONDONTWRITEBYTECODE=1
export LOOK_ZONES="$LOOK_OUT/zones"
K="F:/Dev Projects/eq_s3d-scratch/evaldraw/kit"
python scripts/heavy.py run -- python "$K/make.py"      # the first look's twelve seeds, with your code; exit 1 if the walk gate refuses one
python "$K/sills2.py"                                   # or frames.py, lining.py, panelpic.py
```

`LOOK_ZONES="F:/Dev Projects/eq_s3d-scratch/evaldraw/base"` gives the counts before the change. Nothing under `evaldraw\` is ever written to. [Step 498's task 3](../S-498-blind-look/cards/03-counts.md) puts the same counts in the repository.
