# Design — S-504 The light of a dungeon

Requirements: [`requirements.md`](requirements.md).

## How the client lights a wall

Read on 2026-12-25 from the client's own compiled shaders for zone geometry (`RenderEffects/SPL/RegionC1.fxo` and `RegionCB1.fxo`; ours is `Opaque_MaxCB1.fx`). At each corner of each triangle:

```
light = the corner's own colour
      + the zone's ambient light, times the corner's alpha
      + for each of at most three lamps:
            max(0, normal . way to the lamp) x the lamp's colour x (1 - (distance / reach)^2)
      + the sun, times the corner's alpha
```

The sum stops at 1, is carried across the triangle, and is multiplied by the picture. Every number is used as it is stored: nothing is turned into linear light and back, as the page and every newer engine do. The shader for the older `.s3d` zones is the same sum. Not known: which three lamps the client takes for a piece of wall, and what it uses for a corner that has no colour.

## What the client's own files hold

Read from every `.eqg` of a RoF2 install with a binary `.zon`, 197 zones.

**A lamp stands a quarter turn from the walls.** A `.zon` lamp at (a, b) belongs at (b, -a) of the terrain's own vertices. Each zone's lamps were tried in all eight turns and mirrors against the nearest vertex of the terrain, and again against the nearest placed object. This turn is the nearest by one of the two in 100 of the 102 zones with twelve lamps or more, and by both in 82. The two left are a hall that is the same from both sides and a zone whose terrain is several files. The objects and the regions of the same files need no turn.

**Every wall has light of its own.** 163 zones have a version 3 terrain, which carries it in its vertices. The other 34 have an older one with no room for it, and each has a `ter_<name>.lit` beside it, four bytes a vertex.

- In the version 3 dungeons it is mostly one neutral grey (128 of 255) and the lamps add colour near what casts it.
- Nine version 2 dungeons (three catacombs, three sewers, three caves) store black, so their lamps alone light them. In built stone 62 to 79 lamps in a hundred are pure white and the rest an orange torch.

Ours was version 2 with no `.lit`. No zone in the client is like that.

## What we write

- **Place.** A lamp at (x, y, z) is written at (-y, x, z). For every kind of zone.
- **Colour.** The scene's colour is linear light, as the page and glTF read it. The file gets it coded as a picture is (sRGB), times 0.7.
- **The corners.** A dungeon's terrain is version 3. Each corner's colour is what the page's indoor sky gives a surface that faces the way its normal does, coded the same way: about 95 of 255 on a floor, 50 to 99 on a wall by the way it faces, 50 under a roof. Its alpha is 0, so neither the sun nor the zone's ambient light reaches indoors.

The two numbers (1 for the corners, 0.7 for the lamps) come from a fit. Seven views, one a dungeon, were drawn by the page's formula and by the client's, and the numbers were moved to bring the two pictures together. Mean difference in levels of 255:

| Lamps | The page's own level | As we stored it, had the lamps stood right | As we store it now |
|---|---|---|---|
| today's | 44 | 30 | 5.5 |
| a white lamp with a torch, as bright as today | 46 | 29 | 6.3 |
| the same, half again as bright | 52 | 29 | 6.3 |
| the same, twice as bright | 57 | 28 | 7.0 |

What is left is mostly the big flat faces, which take light only at their corners. In the wizard's lair and the tomb the client comes out about 10 levels darker than the page.

None of this has been seen in the client. [Step 499](../../../P-9-engineering/slices/S-499-opens-in-both/tasks.md)'s look asks for it.
