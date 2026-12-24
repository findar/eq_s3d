# Design — S-488 Rough walls that lean in

Requirements: [`requirements.md`](requirements.md). Tasks: [`tasks.md`](tasks.md). Checked against `d5ec60dc` (2026-12-24, the commit that closed phase 4d in the handoff file).

The numbers below come from single builds and from a throwaway prototype of the pass described here. The prototype is not in the repo; it was written to find out what fails. Its polygon counts and gate results are measured. How the result **looks** was not checked by anyone.

## What is there today

- **A room's wall** is a loop of upright pieces between floor and ceiling (`add_outline_room` in [`generators/mesh/rooms.py`](../../../../../generators/mesh/rooms.py)). A tall wall is cut in rows about 14 u high (`WALL_ROW` in [`generators/shapes/tops.py`](../../../../../generators/shapes/tops.py)), so it already has points partway up that could move.
- **A corridor's wall** steps in at the foot: each section moves in by up to `corridor_break` of the width, about every 16 u (`ROUGH_SPACING`). Each piece stands upright. Floor and ceiling run full width behind it. This is what [step 459](../../../P-7-engaging/slices/S-459-hall-variety/archive.md#decisions) tuned for mines.
- **The style** is rule data: [`rules/walls/rough.toml`](../../../../../rules/walls/rough.toml), [`hewn.toml`](../../../../../rules/walls/hewn.toml) and [`built.toml`](../../../../../rules/walls/built.toml), read by [`generators/wall_styles.py`](../../../../../generators/wall_styles.py).

Baseline, 30 rooms, graph layout, moderate:

| Zone | Polygons | Wall faces | Of which natural wall | Upright share of wall area |
|---|---|---|---|---|
| mine delve, seed 4 | 26,056 | 9,754 | 6,591 cave rock | 0.980 |
| mine delve, seed 2, hewn | 22,784 | 9,806 | 6,172 cave rock, not counting the water rooms' rock | 0.979 |
| cave, seed 1 | 35,886 | 12,388 | 11,145 cave rock | 0.991 |
| warren, seed 3 | 34,521 | 13,416 | 12,893 cave rock | 0.991 |
| lava forge, seed 1 | 22,112 | 8,535 | 6,002 cave rock | 0.986 |
| ice keep, seed 1 | 20,165 | 7,234 | 6,905 ice | 0.993 |
| fortress, seed 1 | 22,010 | 11,125 | not itemised: 7,497 are dressed stone | 0.994 |

"Natural wall" here is by material alone. A face also needs a natural style (next section), so fewer faces than this lean.

## Which walls are natural

A wall face leans when both hold:

1. **Its style has a `[relief]` table.** `rough` and `hewn` get one; `built` does not. A corridor counts when either of its end rooms does. A theme whose rooms draw the `built` style keeps flat walls, even where they are rock.
2. **Its material's family is in that table's `materials`**: `cave_rock`, `earth` and `ice`, as [`styles/texture_recipes.json`](../../../../../styles/texture_recipes.json) names them. A hewn room in a fortress keeps its dressed stone, so it stays flat. This is the same split as "A texture blend respects what the two materials are" in [`docs/LESSONS.md`](../../../../LESSONS.md#design-calls-already-settled-dont-relitigate).

No spec field is added: the pass reads the styles the spec already records in `layout["rooms"]`.

Left upright: the shaft of a ladder link, the walls along a bridge, a hidden wall, an entryway's dead end and a breach's broken rim. The first two hold climbing and crossing space; the rest are added after the rooms and corridors, so no room or corridor owns them.

The table, with the values the prototype ran at a human's body height H of 6 u:

```toml
[relief]
materials = ["cave_rock", "earth", "ice"]
depth_h = [0.12, 0.5]     # how far a point comes in, in H: 0.75 to 3 u
knee = [0.4, 0.6]         # where up a wall it breaks, as a share of its height
knee_from_h = 1.5         # a piece shorter than this (9 u) gets no knee
max_lean = 11             # degrees off upright
foot_lean = 5.5           # degrees, for a facet that starts at the floor
```

## The pass

One pass over the finished mesh, at the end of `build_mesh`:

1. Take the natural wall faces. Weld their corners by position.
2. **Hold still** every corner that any other face uses, and every corner on an edge that does not have exactly two natural wall faces. That is the floor line, the ceiling line, every doorway and jamb, trims, water and lava edges, and every change of material. What is held cannot open, so the wall stays sealed by construction.
3. Give each tall upright edge a **knee**: one new point partway up, at a seeded height. Both faces at the edge are split there.
4. Move each free point **in**, along the mean of its faces' inward normals, by a seeded depth. A face starts upright and only its free points move in, so it leans in.
5. Limit each move by three rules: 2 H stay clear across from it; a strip 2 H deep inside every doorway and each Throat, and the wall behind a ladder's head or foot, stay as they are; and no facet passes its lean limit.

It is seeded from the zone's seed and the point's position, so the same inputs give the same bytes.

**Lean in only** then needs one check: a moved point is on the inner side of every plane it started on. At a corner that points into the room, the mean direction could cross one of the two planes, so the pass drops a move that does.

### What the prototype found

| Zone | Polygons before and after | Upright share after | Walk gate |
|---|---|---|---|
| mine delve, seed 4 | 27,022 to 31,486 (+16.5%) | 0.495 | passed |
| mine delve, seed 2, hewn | 23,608 to 28,152 (+19.2%) | 0.476 | passed |
| warren, seed 3 | 34,705 to 40,891 (+17.8%) | 0.454 | passed |
| cave, seed 1 | 36,946 to 43,920 (+18.9%) | 0.357 | **failed**: one climbing corridor |

"Before" here already has the 8 u corridor sections of task 4, which cost 0.5 to 3.7% on their own. Against today's baseline the whole step is +18 to 24%, inside [S-488-Req-8](requirements.md#s-488-req-8)'s 25% but not by much. Ice keep, seed 1, was run only with an earlier setting: +19.7%, passed.

The median move is about 0.85 u, one in ten passes 1.3 to 1.5 u, and the most is just under 3 u. **That is modest.** In a corridor the plan break has already spent most of the spare width: a human's corridor is 18 u wide and keeps 12, so 3 u a side is all there is, and a mine's break takes up to 2.7 of it. Whether it is enough is what the look is for.

What broke, and what it teaches:

- **A low facet that leans over the floor reads as a low ceiling.** The gate treats any solid face with a normal's Z under -0.1 (5.7 degrees), between 1 and 6 u up, as a ceiling, and cuts the floor below it. At 11 degrees everywhere, a climbing corridor failed in the cave and another in the warren, and the gate took two to five times as long. Hence `foot_lean`, which brings the gate to one to three times. With it, and on every facet of a climbing corridor, warren passes and the cave's first failure went. **One is left and not explained: `corr_33` of the cave at seed 1, 4.9 u of headroom at 468.6 u along.** With every climbing corridor left upright, no corridor failed.
- **Weld by distance, not by rounding.** Points at a half cent (-238.145) round one way in Python and the other in numpy. A held floor point moved, and the gate found an open seam in `room_17`. Rounding both the same way cured that room, but left four new one-sided edges in the warren, where points 0.01 u apart fell into different cells. Those are at places the gate allows, but [S-488-Req-3](requirements.md#s-488-req-3) does not.
- **Throats need the strip too**, or a wall leans across one.
- **It is slow as written**: 20 to 37 s a zone, in plain loops. It must be arrays with a grid lookup for the clearance ray ([`docs/LESSONS.md`](../../../../LESSONS.md#performance), "Performance"). The site runs the same code in the browser, more slowly.

## Galleries

Two changes in the held passage code answer what [P-7-202](../../../P-7-engaging/OPEN.md#p-7-202) lists and the pass cannot:

- **Shorter sections.** `ROUGH_SPACING` goes from 16 to 8 u. Only the rough and the winding leg read it.
- **A bend's corner.** The outer corner of a bend is one point where two long walls meet. It is replaced by two or three points on a line cut across it, inside the corner, so the wall turns in short pieces. The floor and ceiling run on behind, as they do behind every break. The inner corner cannot be cut without stepping out, so only its knee moves.

## What reads a wall

- **Decor's wall faces.** `_wall_faces` in [`generators/room_context.py`](../../../../../generators/room_context.py) skips any triangle that does not stand on exactly two plan points. A leaning triangle stands on three, so it would vanish and the wall would take no decor. It must read a leaned piece from its line at the foot.
- **Wall props.** `_on_wall` in [`generators/builder.py`](../../../../../generators/builder.py) settles a prop on the built wall at its own height and drops it when that moves it more than `WALL_MOVE` (1 u). A leaning wall can be 3 u in. The limit has to allow for the lean at that spot, and still drop a prop that overhangs a short piece.
- **Both skip a face past 11.5 degrees** (`WALL_NZ` 0.2). `max_lean` stays under that, so no reader has to change what it calls a wall.
- **Props that stand against a wall** keep clear of the foot line, which does not move. One taller than the knee can touch the wall. The readers' card measures it.
- **Door surrounds, sconces beside a door, matched wall tiles.** They sit at held edges or on built walls. Nothing changes.
- **Texture.** A facet keeps its material and its mapping: `u` along the wall, `v` up it, and a knee takes the value between its ends. At 11 degrees a facet is 1.9% longer than it is tall, inside the 5% [`tests/test_wall_texel.py`](../../../../../tests/test_wall_texel.py) allows; the sideways part of a move adds to that and the card measures it.
- **Collision** is per triangle from the same faces, so a player meets the wall that is drawn. This is not checked in the client.

## The stock measure

`tests/test_walls_build.py` holds rough and hewn walls to stock's upright share: 0.96 to 1 and 0.95 to 1, with a tolerance of 0.03. This step takes natural walls to roughly 0.36 to 0.50. Task 3 must not quietly widen the band. It replaces that one number for `rough` and `hewn` with a band of our own, commented as a departure settled by the owner, and leaves `built` and every other number as they are. The median wall edge falls from about 12 or 13 u to about 9, under rough's band of 10 to 14, so that one needs the same treatment.

## The seam and phase 5

The seam is one call at the end of `build_mesh`, after the last wall is added. The pass sees only finished points and polygons, with a note of which room or corridor made which. It names no feature kind, adds no method to the builder and no field to its context.

- Phase 5's steps 5 to 7 (feature kinds, a feature's form, `place`) work before the mesh is finished and never meet it.
- Its step 8 moves the builder's storage to the scene's types. The pass reads and writes points and polygons there like every other user, in one module.
- Notes taken in the loops stay true: later passes replace polygons in place or add at the end.

The other way was to lean each wall where it is built, in `mesh/rooms.py`, `mesh/passage/rough.py`, `winding.py` and the room shell. That is four held files, and each join between two builders would need its own care.

## Which pinned builds change

Tasks 3 and 4 are `Behaviour:` changes. Read from the materials each recorded case of the corpus names (47 cases), not from a build:

- **Expected to move (24):** `dungeon_rough`, `dungeon_levels`, `dungeon_hewn`, `dungeon_warren`, `dungeon_shaft`, `dungeon_winding`, `dungeon_junction`, `dungeon_large`, `dungeon_ogre`, `outdoor_dungeon_small`, `outdoor_dungeon_medium`, `outdoor_dungeon_decor`, `rebuild_decor`, `edit_replay`, `generate_outdoor`, `server_dungeon`, `tint_lava`, `tint_ice`, `tint_water`, `districts_factional`, `districts_abandoned`, `districts_intrusion`, `districts_breach`, `districts_switchback`. Each names a rock or ice wall, but it moves only if such a wall is in a `rough` or `hewn` room; that was not checked case by case, so a few may stay.
- **Expected the same (23):** every city and wilderness case, the classic-layout cases, and the dungeon cases that name no natural wall: `dungeon_graph`, `dungeon_plain`, `dungeon_ladder`, `dungeon_vaulted`, `dungeon_giant`, `dungeon_flat`, `dungeon_looped`, `dungeon_big`, `districts_sequential`, `generate_dungeon`, `cp_doors`.

A case on the second list that moves is a bug until explained.
