# Step 374: Natural mouth

[Step 374](../pillars/P-5-look-and-feel/slices/S-374-natural-mouth/tasks.md) is part of
[P-5, EverQuest look and feel](../pillars/P-5-look-and-feel/PLAN.md). It answers what you said on
[step 72](S-72-outdoor-sizes.md#721-a-12-room-and-a-30-room-dungeon-at-the-huge-size): "the cut in the cave works but
we should try and make it look more natural, this doesn't", for
[S-374-Req-1](../pillars/P-5-look-and-feel/slices/S-374-natural-mouth/requirements.md#s-374-req-1) and
[S-374-Req-2](../pillars/P-5-look-and-feel/slices/S-374-natural-mouth/requirements.md#s-374-req-2). It fixes
[P-5-235](../pillars/P-5-look-and-feel/OPEN.md#p-5-235).

## What changed

Before, the way into an outdoor dungeon was cut into the hill like a box: a flat wall of rock with a square hole in
it, flat walls on each side, and a tunnel with flat walls behind the hole.

Now the hole is a rough cave opening. Its sides lean in as they go up, its roof is uneven and sticks out over the
floor a little, like a brow of rock. The rock around the hole bulges out and is broken into a few faces, and the two
side walls of the cut fold in a little. The tunnel just inside starts square, where it leaves the dungeon, and grows
into the rough shape as it comes out to the opening.

The floor is the same floor as before. It is still low poly: a few dozen flat faces, not a smooth shape.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test has its own link.

The viewer does not mark the Spawn. Each test says where the way in is. Fly there first, then walk in.

## 374.1 The cave mouth in your step 72 picture

The human dungeon of 12 rooms at the **huge** Size, the build in your picture. The way in is a cave mouth in a cliff
on the **east** side of the hill.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&room_count=12&size=huge&seed=1&generate=1)

- [ ] **[MUST]** Stand in front of the mouth. Does it look like a natural cave opening, not a box cut into the hill?
- [ ] **[MUST]** Is the opening uneven: sides that lean in, and a roof that is not one straight line?
- [ ] **[SHOULD]** Does the roof stick out over the floor a little, like a brow of rock?
- [ ] **[SHOULD]** Is the rock around the opening broken into a few faces, not one flat wall?
- [ ] **[MUST]** Can you see no holes, gaps or see-through faces around the opening, from the front and from the sides?
- [ ] **[MUST]** Can you walk in from the outside, through the tunnel and into the first room, without jumping?
      Can you walk back out?
- [ ] **[SHOULD]** Does it still look like EverQuest: a few flat faces, not too smooth?

## 374.2 The same dungeon with 30 rooms

The same seed with 30 rooms, at the **huge** Size. Its way in is a lower cave mouth in a cliff on the **east** side.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&room_count=30&size=huge&seed=1&generate=1)

- [ ] **[MUST]** Does this mouth look natural too, and different from the one in 374.1?
- [ ] **[MUST]** Can you walk in and back out without jumping?

## 374.3 A small dungeon's cave mouth

The small human dungeon of 5 rooms from [72.2](S-72-outdoor-sizes.md#722-a-farm-beside-a-small-outdoor-dungeon). Its
way in is a cave mouth on the **west** side of the hill, dug into the slope.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&room_count=5&size=small&seed=29&generate=1)

- [ ] **[MUST]** Does this narrower, taller mouth look like a natural cave opening?
- [ ] **[MUST]** Can you walk in and back out without jumping?

## Known, not this step

- The cut is still one cell of the ground wide and deep: the slopes either side of it are the hill's own ground, as
  before, and the top edge of the rock face is the hill's edge.
- The dungeon's rooms and corridors are unchanged.

<details>
<summary>Reference</summary>

Code: `generators/outdoor_dungeon.py` (`_rim`, `_rim_row`, `_natural_pieces`, `_add_natural_flare`,
`_zip_unfolded`, the `RIM_*` constants). Before: the square cut (`_rim` returning None).

| Test | Build | Mouth |
|---|---|---|
| 374.1 | outdoor dungeon, 12 rooms, huge, seed 1 | cliff opening, east; 74 u wide, 86 u tall. Faces: the Mouth 16 -> 43, the flare 24 -> 49 |
| 374.2 | outdoor dungeon, 30 rooms, huge, seed 1 | cliff opening, east; 74 u wide, 61 u tall. The Mouth 16 -> 43 |
| 374.3 | outdoor dungeon, 5 rooms, small, seed 29 | mouth, west; 52 u wide, 83 u tall. The Mouth 16 -> 43 |

The shape: each side's low point (0.3-0.48 of the height up) leans in 0.03-0.09 of the width, its shoulder (0.68-0.86
up) 0.09-0.18; the roof's three points hang up to 0.18 of the height under it, one at it; the rim stands out past the
portal by up to 0.05 / 0.15 / 0.3 of a cell (low point, shoulder, roof). The rock face's ring bulges out 0.05-0.35 of a
cell; its corners and the jambs' folds come in up to a quarter of a cell. The floor and the walk surface's floor are
unchanged.

Tests: `tests/test_outdoor_dungeon_mouth.py` (`test_the_mouth_is_a_natural_arch`,
`test_the_mouth_is_stitched_and_covered`, `test_walkable_both_ways`), `tests/test_outdoor_dungeon_cliff.py`.

</details>
