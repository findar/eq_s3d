# Step 321: Mountain blend

[Step 321](../pillars/P-5-look-and-feel/slices/S-321-mountain-blend/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md). It answers your look at
[step 268](S-268-ground-blend.md) (268.1): "grass and dirt blend looks good, dirt and grass to mountain
looks bad", for [S-321-Req-1](../pillars/P-5-look-and-feel/slices/S-321-mountain-blend/requirements.md#s-321-req-1).
Waiting on your look ([task 3](../pillars/P-5-look-and-feel/slices/S-321-mountain-blend/cards/03-look.md)).

## What changed

The mountains round a wilderness rise as tall, steep rock walls. Two things looked wrong where the
ground met them. The rock picture was laid on the wall from straight above, so on a wall it was pulled
into long smeared streaks, about ten times too tall. And green grass ran flat right up to the rock.

Now the rock picture is laid on the face of the wall, so the stone keeps its shape and size, as the
cliffs in the old zones do. And a strip of bare dirt now runs along the foot of every wall, one or two
squares wide, its edge wandering. The grass fades into that dirt, and the dirt meets the rock at the
bottom of the wall, where the slope turns. That is how South Karana puts its rock walls on the ground.
Only the paint moved: the hills and walls are the same shape, and you walk the ground as before.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test has its own link. The links build
with **Textures** set to recipe, as [step 268's](S-268-ground-blend.md) do, so each kind of ground has
its own picture.

## 321.1 Grass and dirt meeting the mountain rock

A wilderness ringed by mountains: the same zone you looked at for step 268.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=wilderness&textures=recipe&seed=31337&generate=1)

- [ ] **[MUST]** Walk to a mountain wall and look up at it. Does the rock look like rock, the same size
      as on the ground, with no long smeared streaks running up the wall?
- [ ] **[MUST]** Look at the foot of the wall. Is there a strip of dirt between the grass and the rock,
      all along the wall?
- [ ] **[MUST]** Does the grass fade into that dirt over a short way, with no hard line?
- [ ] **[MUST]** Does the dirt stop at the bottom of the wall, right where the ground turns up?
- [ ] **[SHOULD]** Walk along the wall. Does the dirt strip's edge wander a little, not run as one even
      stripe?
- [ ] **[SHOULD]** Do you see any spots on a wall where the rock picture jumps or breaks at a line
      (a seam where two squares of the wall meet)? A few, where the wall turns a corner, are expected.

## 321.2 A river and a zone line

A wilderness with a zone line to the north and a river along the east edge, so the mountains meet
mud, water and the road too.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=wilderness&edges=N:zoneline,E:river&textures=recipe&seed=224&generate=1)

- [ ] **[MUST]** Do the mountain walls here look like 321.1: rock with no streaks, and dirt at their
      foot?
- [ ] **[SHOULD]** Is the mud along the river still mud right up to a wall, not turned to dirt?
- [ ] **[SHOULD]** Does anything look broken: black or white squares, a wall with no picture, or
      squares that flicker?

## Known, not this step

- The mountain is still one sheer wall from the flat ground to its top in a single square, where stock
  mountains climb as steep slopes: that is the rim's shape, not its paint
  ([step 321 archive](../pillars/P-5-look-and-feel/slices/S-321-mountain-blend/archive.md#follow-ups)).
- The game itself hasn't been checked ([P-5-99](../pillars/P-5-look-and-feel/OPEN.md#p-5-99)).
- In a wilderness with a dungeon in it, the rock on a wall that the way in digs through may sit a
  little off ([step 321 archive](../pillars/P-5-look-and-feel/slices/S-321-mountain-blend/archive.md#follow-ups)).

<details>
<summary>Reference</summary>

Build: `generators/wilderness/build.py`. `wall_foot` puts each grass or dry grass quad within 1 to 2
quads (chessboard) of a wall quad (`wall_quads`, steeper than 75 degrees) on the kit's dirt, the reach
wandering by `_edge_noise` (salt 9); step 268's blend then fades the grass into it, and step 272 keeps
the dirt's line at the wall hard. `wall_axes` lays each wall quad's triangle in the plane its normal
faces most (x: u from y; y: u from x; v = -z / 128), on its own corner copies after the grid; a
triangle facing up keeps the grid's planar UV. `_grid_ids` knows a wall copy by its grid point, its
grid vertex's normal and `v == -z / 128`.

Measured on `plan_to_spec(ZonePlan(zone_type="wilderness"), seed, edges)` (the zones the links build),
before and after:

| Seed | Wall quads | Wall texture stretch, median (max) | Grass at a wall's foot (share of the foot's length) | Dirt triangles | Vertices |
|---|---|---|---|---|---|
| 31337 | 912 | 10.01 (14.63) to 1.01 (1.42) | 0.46 to 0 (dirt 0 to 0.46) | 288 to 2758 | 62379 to 65885 |
| 224, river | 403 | 10.06 (10.68) to 1.00 (1.01) | 0.41 to 0 (dirt 0 to 0.42) | 200 to 1234 | 48169 to 49684 |

The rest of each wall's foot is the rim's own flat top (0.50) and cliff (0.04 to 0.07).

Stock, read with the same measure (texture stretch on faces steeper than 75 degrees, median): South
Karana 1.72 (`grydirt2`, laid on its walls at a 20 to 40 unit repeat), North Karana 2.27, East
Commonlands 2.54 (planar like ours, on low walls), Lavastorm (`.ter`, planar) 2.07 on its few walls,
its mountains being 60 to 75 degree slopes (2.35). South Karana's grass meets its walls through dirt:
`drymud1` (slope 2 degrees) against `grydirt2` (36 degrees), the line on the crease.

</details>
