# Step 334: Rock edge fade

[Step 334](../pillars/P-5-look-and-feel/slices/S-334-rock-edge-fade/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md). It answers your look at
[step 321](S-321-mountain-blend.md): "321: still see a clear delineation", for
[S-334-Req-1](../pillars/P-5-look-and-feel/slices/S-334-rock-edge-fade/requirements.md#s-334-req-1).
Waiting on your look ([task 3](../pillars/P-5-look-and-feel/slices/S-334-rock-edge-fade/cards/03-look.md)).

## What changed

The hard line in your picture was not the mountain wall. It was a rocky hill (a "cliff" patch) that
sits against the mountain, on a slope of only 20 to 30 degrees. Its rock was painted square by
square and never faded, so the dirt met it on a line that stepped along the squares.

Now the ground fades into that rock, the same way grass fades into dirt. The edge of the rock also
wanders a little, so it no longer runs along the squares. A strip of dirt sits round the rock, as
it does at a wall's foot, so the grass fades into dirt and the dirt into rock. The same goes for the
flat top of the mountain where it meets the ground, and any rock on a slope under a wall.

Only a true wall (steeper than 75 degrees) still has a hard line, at the bottom of the wall, where
the ground turns up. Only the paint moved: the ground's shape is the same.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test has its own link. The links build
with **Textures** set to recipe, as [step 321's](S-321-mountain-blend.md) do, so each kind of ground
has its own picture.

## 334.1 Dirt meeting the rock

The seed from your step 321 picture, built at the small size so it is quick to walk round.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=wilderness&size=small&textures=recipe&seed=31337&generate=1)

- [ ] **[MUST]** Find the rocky hill against the mountain at the zone's edge (like the one in your
      step 321 picture), where the dirt meets the rock. Does the dirt fade into the rock over a
      short way, with no hard line?
- [ ] **[MUST]** Does the edge of the rock wander, not step along the squares of the ground?
- [ ] **[MUST]** Does the grass fade into dirt before the rock, not run straight into the rock?
- [ ] **[SHOULD]** Walk to a mountain wall. Is the only hard line at the bottom of the wall, where
      the ground turns up?
- [ ] **[SHOULD]** Does anything look broken: black or white squares, or squares that flicker?

## 334.2 A river and a zone line

The second zone from step 321, small, with a zone line to the north and a river along the east
edge.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=wilderness&size=small&edges=N:zoneline,E:river&textures=recipe&seed=224&generate=1)

- [ ] **[MUST]** Does the ground fade into the rocky hills here too, as in 334.1?
- [ ] **[SHOULD]** Does the road at the zone line still look as before, its edges fading into the
      ground?

## Known, not this step

- The mountain is still one sheer wall from the flat ground to its top in a single square
  ([step 321 archive](../pillars/P-5-look-and-feel/slices/S-321-mountain-blend/archive.md#follow-ups)).
- Where a wall turns a corner, its hard line turns the corner too: the wall itself is square there.
- The game itself hasn't been checked ([P-5-99](../pillars/P-5-look-and-feel/OPEN.md#p-5-99)).

<details>
<summary>Reference</summary>

Build: `generators/wilderness/build.py`. The cliff and mountain rim regions (`ROCK_REGIONS`) join
the blend (`blend_order`: the path, then those, then `BLEND_ORDER`), so ground beside them fades into
their rock unless one of the two quads is a wall (over 75 degrees, `wall_quads`). `rock_edge` wanders
the line where soft ground meets rock (the rock regions and the ground's rock) up to `EDGE_WANDER`
quads, by `_edge_noise` (salts 10 and 11), never across a wall. `wall_foot` then puts the grass and
dry grass within 1 to 2 quads of a wall or of rock on dirt.

Measured on `plan_to_spec(ZonePlan(zone_type="wilderness", size=...), seed, edges)`, before and
after: the default size as the user's step 321 look built it, and the small size the links build. A meeting is a grid edge between soft ground and rock; it is hard when the two sides
show different pictures at its ends; it steps when it meets another hard meeting at a corner.

| Seed | Meetings | Hard | Hard ones that step | Hard on a slope of 75 degrees or less |
|---|---|---|---|---|
| 31337 | 938 to 972 | 938 to 840 | 77 to 8 | 98 (20 to 30 degree cliff) to 0 |
| 224 | 814 to 830 | 814 to 736 | 63 to 8 | 80 to 0 |
| 224, zone line and river | 429 to 451 | 422 to 344 | 57 to 2 | 80 to 0 |
| 31337, small (334.1's link) | 474 to 502 | 474 to 405 | 61 to 8 | 68 to 0 |
| 224, small, zone line and river (334.2's link) | 194 to 210 | 186 to 145 | 35 to 2 | 40 to 0 |

Every hard meeting left is at a wall of 82 degrees or more, on the wall's bottom edge; the 8 that
step are the rim's corners.

</details>
