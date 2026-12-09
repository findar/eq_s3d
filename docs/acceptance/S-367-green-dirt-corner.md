# Step 367: Green dirt corner

[Step 367](../pillars/P-5-look-and-feel/slices/S-367-green-dirt-corner/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md). It answers your look at
[step 358](S-358-dry-dirt-edge.md): "358.1: looks good. did uncover one additional case where it
connects to green grass", and your looks at [step 268](S-268-ground-blend.md): "i see some texture
sharpness in these spots" (268.2, a river bank) and "most spots look fine, i see some issues in the
following places" (268.3, green grass in sharp squares), for
[S-367-Req-1](../pillars/P-5-look-and-feel/slices/S-367-green-dirt-corner/requirements.md#s-367-req-1).
Waiting on your look ([task 3](../pillars/P-5-look-and-feel/slices/S-367-green-dirt-corner/cards/03-look.md)).

## What changed

The hard corner was where grass, dry grass and dirt all met. Step 358 left a short seam between
the grass and the dry grass there, and called it the softest seam left. But the squares on both
sides of it faded into the dirt, so what you saw was dirt cut hard against green grass, with a
square corner.

Its test missed it because it named each seam by the two grounds at its corner (grass and dry
grass), not by everything the squares beside it show. Now it names a seam by every ground on both
squares, so that seam counts as dirt.

The river bank was the same thing the other way round: a strip of dirt and mud, side by side,
both touching the grass. Where the line between the dirt and the mud reached the grass, three
grounds met, and the grass cut hard against them in squares.

The fix: a patch of ground meets only one ground of a kind all round it.

- Where a patch of dirt touches both grass and dry grass, the edge all round it is dry grass. The
  dirt fades into dry grass, and the dry grass into the green grass beyond.
- Where the grass touches both dirt and mud (or dirt and the road), the grass next to the mud or
  the road turns to dirt. So on a river bank it goes water, mud, dirt, grass. The mud and the road
  keep their squares.

The lines between the grounds never meet, so no seam is left between grass and anything.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test has its own link.

## 367.1 Where the dirt meets the green grass

The zone from your step 358 look, at the small size.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=wilderness&size=small&seed=31337&generate=1)

- [ ] **[MUST]** Walk along the mountain's foot where the dirt band meets green grass and dry
      grass. Does the dirt fade into the grass everywhere, with no hard straight edge or square
      corner?
- [ ] **[MUST]** Where a patch of dry grass reaches the dirt, does the dirt still fade into it
      softly?
- [ ] **[SHOULD]** Between the dirt and the green grass, a thin hint of dry grass now sits in the
      fade. Does it look natural, not like a stripe?
- [ ] **[SHOULD]** Does anything look broken: black or white squares, or squares that flicker?

## 367.2 The river bank

The zone from your 268.2 look: a river on the east side, a zone line on the north, the recipe
textures.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=wilderness&size=small&edges=N:zoneline,E:river&textures=recipe&seed=224&generate=1)

- [ ] **[MUST]** Walk along the river bank. Where the mud and the dirt meet the green grass or the
      dry grass, does the ground fade, with no hard square steps?
- [ ] **[SHOULD]** Going from the water up the bank, do you see mud, then dirt, then grass, each
      fading into the next?
- [ ] **[SHOULD]** Where the road on the north side meets the river bank, is the meeting of the
      road, the dirt and the mud hard to notice? (One short seam is left there; see below.)

## 367.3 Green grass squares

The zone from your 268.3 look, with the default textures.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=wilderness&size=small&seed=31337&generate=1)

- [ ] **[MUST]** Look over the green grass where it meets the dry grass and the dirt. Is there no
      green patch that reads as a sharp square block, with straight cuts or square corners?

## Known, not this step

- Where the road, the dirt and the mud all meet (at the river's mouth under the zone line), one
  short seam is left: three browns, and a fade between two grounds can't show a third.
- The water's edge is a hard line, on purpose: water never fades into the ground.
- The line between ground and rock at a steep wall still cuts hard, on purpose
  ([step 272](../pillars/P-5-look-and-feel/slices/S-272-blend-edges/tasks.md)).
- The game itself hasn't been checked ([P-5-99](../pillars/P-5-look-and-feel/OPEN.md#p-5-99)).

<details>
<summary>Reference</summary>

Build: `generators/wilderness/build.py`. `ground_fringe` (in `_quad_materials`), per family in
`FRINGES`: the squares of the grounds not of that family, joined corner to corner, make a patch,
and the family's squares touching it are its border. The earths: if the border holds dirt and mud
or the road, the patch's grass squares touching the mud or the road are laid as dirt. The grasses:
if it holds grass and dry grass, the grass ones are laid as dry grass. `_ground_fringe` (in
`_vertex_layers`, before and after `_two_layers`) does the same for the corners: mud corners take
dirt, grass corners take dry grass, where a patch's border shows both. Both repeat until no border
is mixed.

Why the seam had to go this way: with one two-texture fade per triangle, wherever three grounds
meet at a point some triangle has all three at its corners (Sperner's lemma, step 358). So the
fix keeps the three from meeting, not the fade from failing.

Measure: hard edges (two squares side by side that show different grounds at a corner they share),
on `synthesize_landscape` as `test_dirt_fades_into_dry_grass` builds it, keyed by every ground the
two squares show, and the green grass squares on them. Before is master `2a245823`:

| Zone | Before | After |
|---|---|---|
| 31337, small (367.1 and 367.3's link) | 36: dirt/dry/grass 36; 36 green squares | 0 |
| 31337, default size | 20: dirt/dry/grass 20; 20 green | 0 |
| 224, small | 20: dirt/dry/grass 20; 19 green | 0 |
| 224, default size | 16: dirt/dry/grass 16; 16 green | 0 |
| 224, small, river (367.2's link) | 45: dirt/dry/grass 15, dirt/dry/mud 14, dry/grass/mud 8, dirt/grass/mud 2, dirt/grass/path 2, dirt/mud/rock 2, grass/mud/path 1, dirt/dry/grass/mud 1; 30 green | 2: dirt/mud/path 2; 0 green |
| 224, default size, river | 21; 18 green | 2: dirt/mud/path 2; 0 green |
| 1 to 20, small | 16 to 52 each, all dirt/dry/grass | 0 each |

On the built TER (`plan_to_spec`, each grid corner the gentle squares round it show different
grounds at): 31337 small 18 corners (dry/grass) to 0; 224 small with the river 24 (dry/grass 12,
dirt/mud 10, dirt/road 1, mud/road 1) to 1 (dirt/road).

Keyed by the corner alone, as step 358's test did, the "before" seams all read dry/grass, which
the test allowed.

</details>
