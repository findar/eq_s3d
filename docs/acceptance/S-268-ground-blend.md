# Step 268: Ground blend

[Step 268](../pillars/P-5-look-and-feel/slices/S-268-ground-blend/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md). It builds the fade that
[step 247's design](../pillars/P-5-look-and-feel/slices/S-247-texture-transitions/design.md) chose for open
ground, for [S-268-Req-1](../pillars/P-5-look-and-feel/slices/S-268-ground-blend/requirements.md#s-268-req-1)
(open items [P-5-97](../pillars/P-5-look-and-feel/OPEN.md#p-5-97) and
[P-5-98](../pillars/P-5-look-and-feel/OPEN.md#p-5-98)).
Waiting on your look ([task 4](../pillars/P-5-look-and-feel/slices/S-268-ground-blend/cards/04-look.md)).

## What changed

Out in a wilderness, the ground is grass, dry grass, dirt, mud and rock. Before this step, where one
kind met another the picture changed all at once, at a hard line.

Now the ground fades. Across one square of ground at the line, one picture slowly turns into the
other, the way later EverQuest zones (Beast's Domain) blend their ground. The special ground (rock,
dirt, mud, dry grass) keeps its full size, and the fade happens on the grass side. Only the paint
moved: the hills, trees and paths are the same, and you walk the ground just as before.

This is the 3D preview. The same fade is written into the zone file for the game, but no one has
checked it in the game yet ([P-5-99](../pillars/P-5-look-and-feel/OPEN.md#p-5-99)).

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test has its own link. The links build
with **Textures** set to recipe: with library textures (the default) grass and dry grass use the same
picture, so the fade between them can't be seen.

## 268.1 Grass, dry grass and rock

A wilderness ringed by mountains. It has wide patches of dry grass on the high ground, rock on the
steep slopes, and a little dirt at the foot of a cliff.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=wilderness&textures=recipe&seed=31337&generate=1)

- [ ] **[MUST]** Fly up and look down at the edge of a patch of dry grass. Does the grass fade into
      the dry grass over a short way, with no hard line where they meet?
- [ ] **[MUST]** Find a rock slope. Does the grass at its foot fade into the rock, not stop at a sharp
      edge?
- [ ] **[MUST]** Away from any edge, does each kind of ground look as it did before (one clear
      picture, not a smear of two)?
- [ ] **[SHOULD]** Walk close along an edge. Does the fade look like worn ground, not like a blurry
      stripe?
- [ ] **[SHOULD]** Do you see any spots where the picture jumps at a line anyway (a small square with a
      hard corner)? A few, where three kinds of ground meet, are expected.

## 268.2 Mud along a river

A wilderness with a zone line to the north and a river along the east edge. The river banks are mud.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=wilderness&edges=N:zoneline,E:river&textures=recipe&seed=224&generate=1)

- [ ] **[MUST]** Walk along the river. Does the mud on its banks fade into the grass behind it?
- [ ] **[MUST]** Is the mud strip still there all the way along (the fade didn't wipe it out)?
- [ ] **[SHOULD]** Where the mud meets dry grass or dirt, does it fade too?

## 268.3 The default look

The same zone as 268.1, with the default (library) textures.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=wilderness&seed=31337&generate=1)

- [ ] **[MUST]** Where grass meets rock or dirt, does it fade? Do the pixels stay sharp up close, as
      the rest of the ground does?
- [ ] **[SHOULD]** Does anything look broken: black or white squares, a square with no picture, or
      squares that flicker?

## Known, not this step

- The game itself hasn't been checked: an exported zone should fade in the RoF2 client the same way
  ([P-5-99](../pillars/P-5-look-and-feel/OPEN.md#p-5-99)).
- A wilderness with a dungeon in it (an outdoor dungeon) keeps hard lines for now
  ([step 268 archive](../pillars/P-5-look-and-feel/slices/S-268-ground-blend/archive.md#follow-ups)).
- Cliffs, the mountain rim, river beds and lava keep a hard line with the ground beside them: only the
  five kinds of ground blend
  ([step 268 archive](../pillars/P-5-look-and-feel/slices/S-268-ground-blend/archive.md#decisions)).

<details>
<summary>Reference</summary>

Build: `generators/wilderness/build.py` `ground_blend`. Each grid vertex shows the highest of rock,
dirt, mud, dry grass, grass among the quads round it; a ground quad whose corners all show its own
kind stays plain, any other takes a `<low>2<high>` material on `Opaque_MPLBlendNoBump.fx`
(`e_TextureDiffuse0` its own texture, `e_TextureDiffuse1` the other, `e_TextureFallback0`,
`e_fShininess0` 12.0) with the weight 1 or 0 per corner in the TER's second UV, on its own copies of
its corners after the grid. The TER is version 3, every vertex `0xFF808080`. The GLB carries the
second texture as `extras.blend.texture` and the weight as the `_blend` attribute;
`web/src/scene.ts` `applyGroundBlend` mixes them.

Measured on `plan_to_spec(ZonePlan(zone_type="wilderness"), seed)` (the zone each link builds):

| Seed | Quads | Ground quads | Fading quads | Vertices (grid) | Blend materials (quads) |
|---|---|---|---|---|---|
| 31337 | 267 x 203 | 50688 | 4397 (8.7 %) | 63422 (54672) | plains2drygrass 3825, plains2rock 317, drygrass2rock 136, drygrass2dirt 73, plains2dirt 46 |
| 224, river | 247 x 163 | 37232 | 3293 (8.8 %) | 47838 (40672) | plains2drygrass 2919, plains2mud 218, plains2dirt 55, mud2dirt 37, drygrass2dirt 31, drygrass2mud 24, mud2rock 6, plains2rock 2, dirt2rock 1 |

(Material names shortened: each is `wild_<low>2wild_<high>`, grass being `wild_plains`.)

</details>
