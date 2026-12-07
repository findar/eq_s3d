# Step 326: Zone walls build

[Step 326](../pillars/P-8-world/slices/S-326-zone-walls-build/tasks.md) is part of
[P-8, World](../pillars/P-8-world/PLAN.md). It builds what the
[step 324 design](../pillars/P-8-world/slices/S-324-zone-line-walls/design.md#what-a-build-must-learn) found, for
[S-326-Req-1](../pillars/P-8-world/slices/S-326-zone-walls-build/requirements.md#s-326-req-1) to
[S-326-Req-3](../pillars/P-8-world/slices/S-326-zone-walls-build/requirements.md#s-326-req-3).
Waiting on your look ([task 5](../pillars/P-8-world/slices/S-326-zone-walls-build/cards/05-look.md)).

## What changed

An outdoor zone can now end at an invisible wall, the way the Karanas do. The land goes on past the wall as
open scenery, so the zone looks bigger than the part you can walk.

There is a new kind of edge, **vista**: open plains past an invisible wall. A river edge is now sealed by a
real invisible wall at the water's edge, not just a marked box. A zone line gets a wall just past it, so the
road seems to keep going and you zone before you reach the wall. The zone also gets an invisible ceiling and
floor.

The maps stop at the walls, and each zone line is drawn on its wall.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Test 326.1 is in the game, on the local server; the
others are links.

## 326.1 Does the invisible wall work in the game?

This is the big one. The browser view flies, so it can't tell if a wall stops you. Only the game can. We
don't yet know which of two hidden looks the game treats as a solid, unseen wall, so this test tries both.

- The link: build the zone from the 326.2 link, export it, and walk it on the local server with
  [the guide](../GUIDE.md#4-load-a-generated-zone). Then ask the lead for the second build (the same zone with
  the wall's look switched to the other one) and walk that too.

- [ ] **[MUST]** Walk east across the plain to where the land keeps going. Does something you can't see stop you?
- [ ] **[MUST]** Is the wall truly invisible (no grey or black sheet, no shimmer) when you look at it and
      through it?
- [ ] **[MUST]** Walk north up to the zone line. Do you zone before anything stops you?
- [ ] **[MUST]** Run, jump and back into the wall from a few angles. Does it hold every time?
- [ ] **[SHOULD]** Jump as high as you can near the wall, or levitate. Does it still hold, up to the ceiling?
- [ ] **[SHOULD]** Say which of the two builds passed: the first (Boundary) or the second (Alpha), or both.

## 326.2 A plain that goes on past a wall

A wilderness zone with a zone line to the north and a vista to the east. The ground runs on east past the
wall as open plain.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=wilderness&edges=N:zoneline,E:vista&seed=31337&generate=1)

- [ ] **[MUST]** Fly east. Does the plain keep going past where you could walk, with no cliff or mountain to
      close it off?
- [ ] **[MUST]** Is there nothing to see where the wall stands (it is left out of the view)?
- [ ] **[MUST]** Click **Map**. Does the outline stop at a straight line on the east side, short of the
      land's end?
- [ ] **[MUST]** On the map, is the zone line drawn as a blue line across the north side, on the wall?
- [ ] **[SHOULD]** Does the land past the wall look like the land inside it (same grass, no seam at the wall)?

## 326.3 A river and a zone line

A small wilderness zone with a river to the east and a zone line to the north.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=wilderness&edges=E:river,N:zoneline&seed=7&generate=1)

- [ ] **[MUST]** Click **Map**. Does the outline stop at the river's edge on the east?
- [ ] **[MUST]** Fly north up the road. Does the yellow zone line box sit across the road a little before the
      land ends, with a short stretch of road past it?
- [ ] **[SHOULD]** Does the river still look the same as before this step?

## Known, not this step

- The 3D view can't show the hidden walls, ceiling and floor; a switch to show them is a follow-up in the
  slice's [archive](../pillars/P-8-world/slices/S-326-zone-walls-build/archive.md#follow-ups).
- The road past a zone line's wall is short (about 120 u, the design asks for 200 u or more); also a
  follow-up in the [archive](../pillars/P-8-world/slices/S-326-zone-walls-build/archive.md#follow-ups).
- The planner never picks a vista on its own yet; you choose it from the edge controls.

<details>
<summary>Reference</summary>

Code: `generators/wilderness/bowl.py` (`zone_walls`, `wall_lines`, `add_shell`, `_zoneline_gate`,
`check_bowl`), `generators/wilderness/matrix.py` (`vista`, `VISTA_CELLS`), `generators/wilderness/synth.py`
(`_past_walls_mask`), `generators/textures/library.py` (`HIDDEN_MATERIAL` = `zone_shell`, `HIDDEN_SHADER` =
`Boundary.fx`, `HIDDEN_TEXTURE`), `analyzer/traverse.py` (`_standing_walls`, `_welds_through_walls`),
`generators/eqmap.py` (`zoneline_marks`, `ZONELINE_COLOUR`), `generators/mapview.py` (the `zoneline` line).

The second build for 326.1: set `HIDDEN_SHADER` in `generators/textures/library.py` to `Alpha_MaxCB1.fx`
(`core.ter.SHADER_ALPHA`), the texture stays the clear 8 x 8 `zone_shell.dds`.

| Seed, edges | Terrain (u) | Lid / floor | Walls | Play area |
|---|---|---|---|---|
| 31337, N zoneline, E vista | 10720 x 8160 | 847.1 / -243.0 | N at y 4195 (10040 u), E at x 5035 (8000 u), 1090 u tall | 90.1% of the walkable ground |
| 224, S zoneline, W vista | 9920 x 6560 | 834.8 / -246.0 | S at y -2935 (9240 u), W at x -3990 (6400 u), 1081 u tall | 88.8% |
| 7, E river, N zoneline | 4640 x 4480 | 847.4 / -247.8 | N at y 2240 (4440 u), E at x 2285 (4320 u), 1095 u tall | 88.7% |

Stock's median play share is 76%. The zone line's `ATP` gate runs from 50 u in front of its wall to 80 u past
it, 300 u tall (seed 31337: y 4145 to 4275, z 0 to 300).

</details>
