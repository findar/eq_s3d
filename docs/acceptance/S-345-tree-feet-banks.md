# Step 345: Tree feet and banks

[Step 345](../pillars/P-5-look-and-feel/slices/S-345-tree-feet-banks/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md). It answers your look at
[step 248](S-248-jittered-ground.md): "there's some issues where near trees the blend didn't work
out right . mud on riverbank also looks ok but we may want to make riverbanks slightly steeper",
for [S-345-Req-1](../pillars/P-5-look-and-feel/slices/S-345-tree-feet-banks/requirements.md#s-345-req-1)
and [S-345-Req-2](../pillars/P-5-look-and-feel/slices/S-345-tree-feet-banks/requirements.md#s-345-req-2).
Waiting on your look ([task 3](../pillars/P-5-look-and-feel/slices/S-345-tree-feet-banks/cards/03-look.md)).

## What changed

The square under the tree was not made by the tree. It was a single square of ground (dirt or dry
grass) on its own in the grass. Its four corners all showed it, so it showed as a full square, with
the fade starting on its four straight sides. Trees stand on flat ground, where these lone squares
sit, so you saw them at a tree's foot.

Now a lone square gives way to the grass round it, and where a small patch would still show as one
full square, one of its corners takes the grass, so the patch is a ragged blot, not a square. The
corners of bigger patches round off too.

A river's bank now stands up out of the water: the ground near the water is at least a little
higher than the water and drops to it over the last few steps, then slopes gently back behind.
Before, the ground often met the water flat, or even lay lower than the water's top. You can still
walk down to the water.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test has its own link.

## 345.1 Ground at the trees' feet

The zone from your step 248 look, at the small size.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=wilderness&size=small&seed=31337&generate=1)

- [ ] **[MUST]** Walk among the trees. Does the ground at each tree's foot fade like the ground
      round it, with no square patch?
- [ ] **[MUST]** Where a small patch of dirt or dry grass sits in the grass, is it a soft, ragged
      blot, not a square?
- [ ] **[SHOULD]** Do the big patches of dry grass still fade into the grass as before, with
      rounder corners?
- [ ] **[SHOULD]** Does anything look broken: black or white squares, or squares that flicker?

## 345.2 The river bank

The step 248 river zone, small, with a zone line to the north and a river along the east edge.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=wilderness&size=small&edges=N:zoneline,E:river&seed=224&generate=1)

- [ ] **[MUST]** Walk east to the river. Does the ground stand a little above the water and drop
      to it as a clear bank, a bit steeper than before?
- [ ] **[MUST]** Is the mud still on the bank, fading into the grass behind it?
- [ ] **[MUST]** Can you walk down the bank to the water's edge and back up?
- [ ] **[SHOULD]** Is there no place where the ground beside the river is lower than the water?
- [ ] **[SHOULD]** Does the ground behind the bank slope back down gently, with no wall or ditch?

## Known, not this step

- The river's water stops at a wall you can't pass; the bank is the only side you walk on.
- The game itself hasn't been checked ([P-5-99](../pillars/P-5-look-and-feel/OPEN.md#p-5-99)).

<details>
<summary>Reference</summary>

Build: `generators/wilderness/build.py` and `generators/wilderness/synth.py`.

Tree feet: in `ground_blend`, a grid vertex shows a soft ground layer (dirt, mud, dry grass, grass)
only where at least `CORNER_SHARE` (2) of the quads round it hold it; where no layer does, the
highest there (step 268's rule). A path and rock keep step 268's rule. `_break_squares` then finds
any quad showing one soft layer at all four corners while no quad beside it along an edge does, and
gives one of its corners the ground a quad round that corner holds. A quad that then shows another
layer at all four corners is laid as that layer (`settle_blend`), and a material only blend quads use
gets no plain entry.

A square is a quad that shows one layer in full while none of the four quads beside it does. Measured
on `plan_to_spec(ZonePlan(zone_type="wilderness", size=...), seed, edges)`, before and after:

| Zone | Squares | Trees on or next to a square | Hard edges between soft ground |
|---|---|---|---|
| 31337, small (345.1's link) | 2 to 0 | 0 to 0 | 408 to 399 |
| 224, small, zone line and river (345.2's link) | 4 to 0 | 0 to 0 | 292 to 286 |
| 31337, default size (your 248 look) | 16 to 0 | 5 to 0 | 806 to 803 |
| 224, default size, zone line and river (your 248 look) | 13 to 0 | 1 to 0 | 473 to 447 |

Banks: `_shape_banks` raises the plains 1 and 2 fine cells (40 u) from a `water` or `river` cell
to at least `BANK_RISE` (6 u, 8 u: about a player's height) above Water_Level, fading out over `BANK_FADE_CELLS` (4) cells
behind; it never lowers ground. Shore is the plains 1 cell from the water; bank slope is the quads
1 and 2 cells from it. On a south or west river the shore point sits at the far edge of the last water
square, so the bank's drop lies under the water's edge (the water square slopes from the bed up to
6 u) and the land squares measured are the flat top. Higher banks (10 u, 14 u) rose past the zone's
dry-grass line: 90 of 268 bank squares at 224 small turned dry, against 47 at 6 u and 8 u.

| Zone | Shore above water, median (lowest) | Shore points under the water | Bank slope median | Walk gate |
|---|---|---|---|---|
| 224, small, zone line and river | 4.6 (-16.8) to 6.0 (6.0) | 44 of 108 to 0 | 4.7 to 8.5 degrees | passes, same faces reached |
| 224, default, zone line and river | -7.1 (-27.8) to 6.0 (6.0) | 120 of 156 to 0 | 4.9 to 8.5 | passes, same |
| 31337, small, river east | 2.2 (-16.7) to 6.0 (6.0) | 41 of 112 to 0 | 4.0 to 8.5 | passes, same |
| 7, default, river south | 4.5 (-20.7) to 6.0 (6.0) | 41 of 108 to 0 | 2.8 to 2.9 | passes, same |

The steepest bank quad off a rim or cliff corner is 22.9 to 33.8 degrees, as before, under the walk
gate's 40.

</details>
