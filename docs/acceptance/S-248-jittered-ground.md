# Step 248: Jittered ground

[Step 248](../pillars/P-5-look-and-feel/slices/S-248-jittered-ground/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md). It is the cheap fallback that
[step 247's design](../pillars/P-5-look-and-feel/slices/S-247-texture-transitions/design.md) names, for
[S-248-Req-1](../pillars/P-5-look-and-feel/slices/S-248-jittered-ground/requirements.md#s-248-req-1)
(open item [P-5-100](../pillars/P-5-look-and-feel/OPEN.md#p-5-100)).
Waiting on your look ([task 3](../pillars/P-5-look-and-feel/slices/S-248-jittered-ground/cards/03-look.md)).

## What changed

Out in a wilderness, the ground is grass, dry grass, dirt, mud and rock. Before this step, where one
kind met another the line went in square steps along the ground's grid, like stairs drawn on graph
paper.

Now the line wanders. It moves in and out by a step or two as it goes, like paint brushed on by hand,
so a patch of dry grass or a strip of mud has a ragged, natural edge. There is about as much of each
kind of ground as before, and only the paint moved: the hills, trees and paths are the same. Rock on a
steep face stays exactly where the face is steep.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test has its own link.

## 248.1 Grass, dry grass and dirt

A wilderness ringed by mountains. It has wide patches of dry grass on the high ground and a strip of
dirt along the foot of a cliff.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=wilderness&seed=31337&generate=1)

- [ ] **[MUST]** Fly up and look down at a patch of dry grass. Does its edge wander in and out, not
      run in long straight steps along a grid?
- [ ] **[MUST]** Find the strip of dirt at the foot of a cliff or a rock slope. Does the line where the
      dirt meets the grass wander too?
- [ ] **[MUST]** Is rock still on the steep faces, and only there?
- [ ] **[SHOULD]** Does the ground look painted by hand? Are lone single squares of one kind dotted
      about in another rare (a few across the whole zone)?
- [ ] **[SHOULD]** Build it a second time with the same link. Is the ground the same as before?

## 248.2 Mud along a river

A wilderness with a zone line to the north and a river along the east edge. The river banks are mud.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=wilderness&edges=N:zoneline,E:river&seed=224&generate=1)

- [ ] **[MUST]** Walk along the river. Is there mud on its banks all the way along?
- [ ] **[MUST]** Does the line where the mud meets the grass wander, wider in some places and thinner in
      others, not a strip of even width with square steps?
- [ ] **[SHOULD]** Does the mud look like it belongs by the water?

## Known, not this step

- The ground still changes from one kind to the next in one step, with no fade between them. A real
  fade needs the blended ground material that
  [step 247's design](../pillars/P-5-look-and-feel/slices/S-247-texture-transitions/design.md) lays out.
- The edge of a cliff region, and the band of dirt beside it, still run straight, because the cliff
  region itself is a straight block
  ([step 248 archive](../pillars/P-5-look-and-feel/slices/S-248-jittered-ground/archive.md#follow-ups)).
- With library textures (the default), grass and dry grass use the same picture, so their line is
  hard to see. Build with **Textures** set to recipe
  ([link](http://localhost:5180/?mode=controls&zone_type=wilderness&textures=recipe&seed=31337&generate=1))
  to see it
  ([step 248 archive](../pillars/P-5-look-and-feel/slices/S-248-jittered-ground/archive.md#follow-ups)).

<details>
<summary>Reference</summary>

`generators/wilderness/biome.py` `ground_materials`: each soft rule (dry grass by height, dirt by
slope, mud by distance to water) thresholds its value plus smooth value noise (features 2.5 quads
across, gain 2, clipped to [-1, 1]) scaled to move the line up to 1.5 quads; the scale is the
field's steepest change within 2 quads, over the plains quads that are not rock. Dirt and mud keep
their exact share (the top quads by the jittered value); dry grass keeps its height quantile. Rock is
exact. The noise seed is a CRC of the heights, so the same seed gives the same ground.

Measured on `main.py generate --zone-type wilderness --seed <n>` (each zone's drawn size), before
and after; a boundary edge is in a straight run when 3 or more quad edges in a row along one grid
axis divide the same two materials.

| Seed | Quads | Dry grass | Dirt | Rock | Grass, dry, dirt, mud lines in straight 3+ runs | Line length (quad edges) |
|---|---|---|---|---|---|---|
| 224 | 247 x 163 | 17.25 % to 17.33 % | 0.27 % (same) | 0.98 % (same) | 40.7 % to 30.2 % | 2310 to 3402 |
| 31337 | 267 x 203 | 17.60 % to 17.65 % | 0.27 % (same) | 0.84 % (same) | 40.9 % to 29.1 % | 3132 to 4737 |

With the river (`wilderness_spec`, seed 224, `E: river`): mud 2.32 % to 2.39 %, the lines in straight
3+ runs 54.2 % to 26.8 %.

</details>
