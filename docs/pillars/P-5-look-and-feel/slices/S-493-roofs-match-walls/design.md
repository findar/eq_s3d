# Design — S-493 Roofs and floors match their walls

Index entry: [`tasks.md`](tasks.md). Requirements: [`requirements.md`](requirements.md). Measured on master `901adad1`, 2026-12-24.

## What is wrong

Rooms and corridors with a natural wall, in the twelve random zones:

| Zone | Wall | Roof over it |
|---|---|---|
| ice_keep, 34 | ice | the plain dungeon's brown rock |
| cave, 36 | cave rock | the plain dungeon's brown rock |
| lava_forge, 33 | lava rock | the plain dungeon's brown rock |
| sunken_ruin, 34 | its own rock | a brick vault, over polished paving |
| tomb, 22 | its own rock | a brick vault, over polished paving |
| temple, 12 | its own rock | a brick vault, over polished paving |
| warren 34, mine_delve 33, corrupted_sanctum 25, war_city 6 | the plain rock | the plain dungeon's other rock |

## Why

[`generators/wall_styles.py`](../../../../../generators/wall_styles.py) `_apply_look` moves a surface to `<set>_rock_<surface>` where its style asks for rock and its texture's family is laid stone, by the list `MASONRY`. Two gaps:

1. The list has no `vault` (the roofs of water, temple, tomb, fortress and wizard_lair) and no `polished` (the floors of water, temple, tomb and wizard_lair). Both families came later.
2. A theme whose recipes name no roof of its own gets `dungeon_ceiling`, itself a cave rock, so nothing is moved, whatever the wall is.

## The rule

After `_apply_look`, for each room, corridor and transition whose **wall's** family is natural (`cave_rock`, `earth`, `ice`):

- **Roof:** the material `<the wall's set>_ceiling`, in the wall's colour and with its shader: `tomb_rock_wall` gives `tomb_rock_ceiling`, `ice_wall` gives `ice_ceiling`.
- **Floor:** where the style's look for floors is rock or dug and the floor is `polished`, `<the floor's set>_rock_floor`. A hewn room's look keeps its theme's floor, as now.

It goes by the wall because the wall says what the room is: an ossuary's bone wall stands in a hewn room and keeps its vault.

A material no surface uses any more leaves the spec, as `_apply_look` already does.

## The picture

Each way of drawing textures must find one:

| Way | A `<set>_ceiling` with nothing of its own | A `<set>_rock_floor` with nothing of its own |
|---|---|---|
| Recipes ([`generators/textures/recipes.py`](../../../../../generators/textures/recipes.py)) | today a brown cave rock for any set; **now its wall's recipe, when that is natural** | the cave rock floor, as today |
| The texture library ([`pack.toml`](../../../../../assets/textures/kenney-retro-fantasy/pack.toml) `[picks.themes]`) | today `wall_rock`; **ice and ice_keep now name their wall's picture** | as today |
| An art pack ([`generators/textures/packed.py`](../../../../../generators/textures/packed.py) `find`) | **its set's wall picture** | **its set's rock wall picture** |

The prototype is `F:\Dev Projects\eq_s3d-scratch\evaldraw\match.py`; `cmp.py` there draws a zone before and after from the same places, and `cmp_match_<theme>.png` are its six sheets.

## Laid stone lies flat

A hewn or rough room's floor rises and its ceiling falls, per corner (`Outline.lift` and `Outline.drop`, drawn by `outline.add_relief`). That is right for rock. In the same twelve zones 66 floors in a laid picture rise too, and 26 laid roofs fall, by as much as 69 degrees: flags roll like a blanket and a brick vault hangs like cloth.

`wall_styles._draw_rooms` draws every Outline first and settles every material after it, in `_apply_look`. Nothing has read `lift` or `drop` by then but the Outline itself; the features, the decor and the mesh come later. So the rule goes right after the roof rule above: **a room whose floor's recipe is not natural gives up its `lift`, and one whose roof's is not gives up its `drop`**, but for a race's own roof (`_race_roof`: a dome, a shaped or a varied fall), which is a built shape on purpose. Empty lists mean flat.

Go by the recipe's family, not by `textures.library.kind`: that helper answers for the library's pictures, and calls every `vault` natural.

## A laid roof is set out from its walls

Only floors are laid on their room's own grid (`covered.floor_grids`, `mesh/floors._lay_floor_grid`). A roof keeps the world's, so coffers are cut in half against walls that would take whole ones: 11 of the fortress's 15 built rooms, 7 of the temple's 10 and 5 of the tomb's 8 are a whole number of panels, and none of those 23 roofs starts on a wall.

A laid roof takes a grid centred on its room: whole panels start at the walls, and any left over is cut the same at both sides, as a mason sets out a ceiling. Natural roofs keep the world's grid. A roof's UVs are `(x * scale, y * scale)`, not a floor's `(x * scale, -y * scale)`.
