# Step 358: Dry dirt edge

[Step 358](../pillars/P-5-look-and-feel/slices/S-358-dry-dirt-edge/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md). It answers your look at
[step 345](S-345-tree-feet-banks.md): "345.1: i don't see squares on a trees feet but i do notice
these when dirt touches dry ground", for
[S-358-Req-1](../pillars/P-5-look-and-feel/slices/S-358-dry-dirt-edge/requirements.md#s-358-req-1).
Waiting on your look ([task 3](../pillars/P-5-look-and-feel/slices/S-358-dry-dirt-edge/cards/03-look.md)).

## What changed

The hard squares were where three grounds met: the dirt at the mountain's foot, dry grass and
grass. Each square of ground can fade between two grounds only. Where a square touched all
three, it showed one of them as the wrong ground, and that cut hard against the square beside it.
A thin strip or blot of grass caught between the dirt and the dry grass did this on both sides.

Now the corners are moved first so fewer squares touch three grounds. Where three still meet (they
must, wherever the line between grass and dry grass runs into the dirt), the square shows the odd
one as its look-alike: grass for dry grass, or dry grass for grass. Dirt never cuts hard against
grass or dry grass now. A short seam between grass and dry grass is all that is left there.

The dirt band at the mountain's foot was one or two squares wide, with its edge running straight
along the grid. Its outer edge now wanders in and out, as the other grounds' edges do.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test has its own link.

## 358.1 Where the dirt meets the dry grass

The zone from your step 345 look, at the small size.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=wilderness&size=small&seed=31337&generate=1)

- [ ] **[MUST]** Walk to the mountain's foot where the dirt meets the dry grass. Does the dirt
      fade into the dry grass, with no hard square corners?
- [ ] **[MUST]** Where a blot of grass sits between the dirt and the dry grass, does the dirt
      fade into it softly?
- [ ] **[SHOULD]** Does the dirt band's outer edge wander, not run straight along the mountain?
- [ ] **[SHOULD]** Where grass, dry grass and dirt all meet, is the short seam between the grass
      and the dry grass hard to notice?
- [ ] **[SHOULD]** Does anything look broken: black or white squares, or squares that flicker?

## Known, not this step

- A short seam between grass and dry grass is left where they both meet the dirt: a fade between
  two grounds can't show a third there.
- The game itself hasn't been checked ([P-5-99](../pillars/P-5-look-and-feel/OPEN.md#p-5-99)).

<details>
<summary>Reference</summary>

Build: `generators/wilderness/build.py`.

Three grounds: in `ground_blend`, `_two_layers` moves one or two corners of a square that shows
three grounds to a ground a square round that corner holds, only when that lowers how many squares
show three. A square still showing three fades between the two that leave the third to one of its
own family (`_layer_families`: grass and dry grass; dirt, mud and the path; the rocks). A square
whose own ground shows at none of its corners is laid as the ground it fades from (`settle_blend`).

The band: `wall_foot` turns grass and dry grass to dirt within `FOOT_REACH` squares of a wall as
before, and a square past the first reads its distance from a square up to `EDGE_WANDER` (1.5)
squares away, by two noise fields (`FOOT_WARP_SALTS`).

Hard edges (two squares side by side that show different grounds at a corner they share), by pair,
measured on `plan_to_spec(ZonePlan(zone_type="wilderness", size=...), seed)`. "Before" is master
with [step 352](../pillars/P-9-engineering/slices/S-352-test-bars/tasks.md), which already took some
(a square that gave way to the ground round it now fades between its corners' two grounds):

| Zone | Before step 352 | Before (with 352) | After |
|---|---|---|---|
| 31337, small (358.1's link) | 65 | 51: dirt/grass 21, dirt/dry 18, cliff 8, dry/grass 4 | 36: dry/grass 36 |
| 31337, default size | 121 | 107: dirt/grass 51, dirt/dry 45, cliff 11 | 80: dry/grass 80 |
| 224, small | 60 | 40: dirt/dry 16, dirt/grass 10, cliff 12, dry/grass 2 | 20: dry/grass 20 |
| 224, default size | 106 | 87: dirt/dry 44, dirt/grass 29, cliff 12, dry/grass 2 | 60: dry/grass 60 |

Every edge left is grass against dry grass where both meet a third ground. With one fade per
triangle that can't reach zero: any triangle mesh whose edge runs through three grounds holds a
triangle with all three at its corners (Sperner's lemma).

</details>
