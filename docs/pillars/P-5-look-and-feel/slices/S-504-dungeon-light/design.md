# Design — S-504 The light of a dungeon

Requirements: [`requirements.md`](requirements.md).

## How the client lights a zone

Read on 2026-12-25 from the client's own drawing program and its compiled shaders for zone geometry (`RenderEffects/SPL/RegionCB1.fxo`; ours are `Opaque_MaxCB1.fx` and its kin), and held against the files of 197 stock zones. Our light has not been seen in the client yet.

**At each corner of each triangle:**

```
light = the corner's stored light
      + the zone's ambient light and the sun, times the stored light's alpha
      + for each of at most three live lamps:
            max(0, normal . way to the lamp) x the lamp's colour x (1 - (distance / reach)^2)
```

The sum stops at 1, is carried across the triangle, and is multiplied by the picture. Every number is used as it is stored: nothing is turned into linear light and back, as the page and every newer engine do.

**Where the stored light is.** A `.lit` file in the archive: `EQGP`, a count, then blue, green, red and alpha for each vertex.

- The terrain's is named as its `.ter`: `ter_<zone>.lit`. The terrain need not be a placed object for it.
- A placed object's is named as the object, and holds one colour for each vertex of its model.
- A count that isn't the mesh's vertex count, and the client ignores the file.
- A terrain with none gets (31, 31, 31) and alpha 0 in every corner: an eighth of full light, and no sun or ambient.

Of the 34 stock zones with a version 1 `.zon`, 31 have one that fits their terrain, and 22,761 of their 22,790 objects have one. A version 2 `.zon` keeps the same colours in its object records instead. A version 3 terrain has a second colour in each vertex, which is a tint and no light: the shader doubles it, so 128 changes nothing, and an older terrain is given 128.

**Two kinds of lamp.** The client looks at the third letter of a lamp's name.

- `B`, as in `LIB_torch`: a live lamp. It lights the walls while the game runs.
- Anything else, as in `LIT_torch`: it lights only what moves, such as players and creatures. Its light on the walls has to be in the stored light. In stock zones it is, and that of the `LIB_` lamps isn't.

**A lamp's place is a quarter turn from the walls.** The client puts a lamp stored at (a, b) at (b, -a) of the terrain's own vertices. In 100 of the 102 stock zones with twelve lamps or more, that turn is also the one that brings the lamps nearest to the terrain or to its objects. Objects and regions need no turn.

**What this makes of our files so far.** A dungeon of ours has no `.lit`, and its lamps are called `light_3_shrine`. So in the client every wall has the same dark grey light and no lamp reaches one: a quarter as bright as the page, over the seven views below.

## What we write

For a dungeon, all of its light is stored:

- **The terrain's `.lit`.** At each vertex, the page's own sum in linear light: the indoor sky by the way the normal points, every lamp of the scene, and the glow of every lava pool. It is coded as a picture is (sRGB) and stops at 255. Alpha is 0, since no sky reaches indoors. A corner of a material that glows is 255: the page shows lava at its full strength.
- **A `.lit` for each placed object,** by the same sum where the object stands.
- **Its lamps,** named `LIT_<name>`, for what moves.

For every kind of zone a lamp at (x, y, z) is written at (-y, x, z), and its colour, which the scene holds as linear light, is coded to sRGB. Outside a dungeon the name is `LIB_<name>`, so that the lamp lights the ground.

## How near it comes to the page

Seven views, one a dungeon, drawn by the page's formula and by the client's. Mean difference in levels of 255:

| Lamps | The page's own level | The file so far | The light stored |
|---|---|---|---|
| today's | 44 | 33 | 4.1 |
| a white lamp with a torch, as bright as today | 46 | 35 | 4.1 |
| the same, half again as bright | 52 | 41 | 5.3 |
| the same, twice as bright | 57 | 46 | 6.6 |

What is left is mostly the big flat faces, which take light only at their corners. In the wizard's lair and the tomb the client comes out 5 to 10 levels darker than the page.

[Step 499](../../../P-9-engineering/slices/S-499-opens-in-both/tasks.md)'s look asks whether the client shows it so.

## The colour of a room's lamp

Picked on 2026-12-26: each lamp keeps its hue and loses half its colour, at the brightness it had ([card 3](cards/03-rooms.md)). Measured in seven dungeons, from two corners of every room, with brightness taken out:

| Lamps | The stone is off its own colour by (Lab) | Stone that turns from warm to cold or back | Two rooms differ by (Lab) |
|---|---|---|---|
| before | 12.2 | 34% | 13.9 |
| as picked | 5.6 | 9% | 6.1 |
| nearly white everywhere | 3.4 | 1% | 2.6 |

So a bone room still looks colder than a barracks, by less than half of what it did.

## How bright

As bright as today. Measured on 2026-12-26: twenty of the client's newer dungeons, and one of ours in each theme (16 rooms, today's lamps, all light stored). Each was drawn from five places a player can stand in, by the client's own sum. The mean level of the picture, of 255:

| | One zone in ten is under | The middle half | The middle zone | One zone in ten is over |
|---|---|---|---|---|
| The client's own | 2 | 13 to 26 | 18 | 38 |
| Ours | 29 | 30 to 38 | 34 | 65 |

Each of ours is brighter than at least 15 of the 20, so nothing speaks for brighter lamps, and a player still sees the way. Placed objects and flames are left out of both, and a person's own gamma setting would lift both alike.
