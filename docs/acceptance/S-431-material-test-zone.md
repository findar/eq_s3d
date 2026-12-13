# Step 431: Material test zone

[Step 431](../pillars/P-5-look-and-feel/slices/S-431-material-test-zone/tasks.md) is part of
[P-5, EverQuest look and feel](../pillars/P-5-look-and-feel/PLAN.md). It builds
[S-431-Req-1](../pillars/P-5-look-and-feel/slices/S-431-material-test-zone/requirements.md#s-431-req-1) and
[S-431-Req-2](../pillars/P-5-look-and-feel/slices/S-431-material-test-zone/requirements.md#s-431-req-2).
Waiting on your look ([task 3](../pillars/P-5-look-and-feel/slices/S-431-material-test-zone/cards/03-look.md)).

## What changed

Before, a wall, floor or ceiling texture only showed up when some seed and theme happened to use it, so judging a
new texture meant hunting for a build. Now one test zone shows them all: a room for every texture set the rules
hold, its faded "abandoned" and "ruined" versions, and a room for each doorway frame. Each room is named, and all
the rooms are joined in one walk. A texture added to the rules shows up in the zone by itself.

## How to test

The tests below use the web page ([How to run a test](README.md#how-to-run-a-test)) and, if you like, the RoF2
test client. The page does not build this zone: run the script first.

1. **Make the zone.** In the repo, run `python scripts/material_test_zone.py`. It takes under a minute and prints
   where it wrote the zone. `--theme temple` makes just one theme's rooms; `--material wall_rock` just the rooms
   that show one picture.
2. **On the page**, open the gallery link in each test. Each tile is one material, cut from the zone and shown
   face on, evenly lit, at its real size: a piece of wall two players tall, a square of floor or ceiling, or a
   doorway frame. The orange bar beside it is one player tall. Its label is the material's name, the picture it
   draws, and the room it is in.
3. **The whole zone** is the file `output\gallery\material_test\zone.glb` (click any tile's label to download it).
   Open it in any 3D viewer, such as Windows' 3D Viewer. Each room is named on the in-game map too.
4. **In the client** (optional): the files are in `output\material_test\material_test\v1\export\arena\`. Follow
   its `INSTALL.txt`, which ends with every room and the `#goto` that puts you in its middle. Work only in the test
   client, `F:\emu\rof2_client`, never in `F:\everquest_rof2`. Press **M** in game to see each room's name.

## 431.1 Every material is easy to judge

**What it's for:** you can look at each texture on its own, side by side with the others, and tell what it is
meant to be.

- [Link to test](http://localhost:5180/?gallery=material_test)

Checks:

- [ ] **[MUST]** Can you read each tile's name and tell which room is which?
- [ ] **[MUST]** Does each texture look like what its name says (dirt reads as dirt, brick as brick, ice as ice)?
- [ ] **[SHOULD]** Do the "abandoned" and "ruined" rooms look faded and worn next to the room they come from?
- [ ] **[SHOULD]** Do the three doorway rooms show a frame that stands out from the wall around it?

## 431.2 At a real scale

**What it's for:** each room is a normal human-sized room, so a brick or a floor tile should look as big as it
would in a real zone.

- [Link to test](http://localhost:5180/?gallery=material_test), then walk the rooms in the client or `zone.glb`

Checks:

- [ ] **[MUST]** Do the bricks, tiles and planks look the right size next to a player?
- [ ] **[SHOULD]** Does any texture repeat so much that you can see it tile across the wall or floor?

## 431.3 Nothing reads wrong

**What it's for:** a last look for anything odd: a texture too dark or too bright, stretched, blurry, or the
wrong colour for its theme.

- [Link to test](http://localhost:5180/?gallery=material_test)

Checks:

- [ ] **[MUST]** Is every texture free of stretching or blur?
- [ ] **[SHOULD]** Is each texture's colour right for its theme (an ice keep pale and cold, a lava forge dark and
      sooty)?
- [ ] **[SHOULD]** Tell the lead any room whose texture you would change, by its name.

## Known, not this step

- Wilderness ground (grass, dirt, mud and the rest on the open land) is not in this zone: it is drawn on hills, not
  in rooms. Step 424's liquids will join this zone later
  ([S-431-Req-3](../pillars/P-5-look-and-feel/slices/S-431-material-test-zone/requirements.md#s-431-req-3)).
- The city's ceiling is its open sky, so its room has a sky for a roof.

<details>
<summary>Reference</summary>

- Script: [`scripts/material_test_zone.py`](../../scripts/material_test_zone.py); plan:
  [`generators/material_zone.py`](../../generators/material_zone.py); tests:
  [`tests/test_material_test_zone.py`](../../tests/test_material_test_zone.py).
- 46 rooms, 93 materials: 19 texture sets, 24 District variants (12 Purposes, abandoned and ruined), 3 doorway
  frames. Rooms 80 x 80 u, ceiling 40 u, corridors 18 u wide and 24 u high, all floors at 0, in a snake of 7
  columns. Built at seed 431 with the default texture rules (no API key); `--textures procedural` draws every
  surface from its recipe painter instead.
- The gallery is written to `output/gallery/<name>/` in the checkout the script runs in; the page at
  `localhost:5180` reads the lead's checkout, so run the script there.

</details>
