# Step 317: Floor variety

[Step 317](../pillars/P-5-look-and-feel/slices/S-317-floor-variety/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-317-Req-1](../pillars/P-5-look-and-feel/slices/S-317-floor-variety/requirements.md#s-317-req-1). It
comes from your look at [281.3](S-281-covered-floors.md#2813-an-abandoned-temple): "patterns cna be
easy to spot". Waiting on your look ([task 3](../pillars/P-5-look-and-feel/slices/S-317-floor-variety/cards/03-look.md)).

## What changed

A tiled floor used to be one small picture of a few tiles, copied over and over. The same tile, with
the same smudge in the same spot, came back every few steps, so the pattern was easy to spot.

Now every tile in the floor is its own. Each one takes the face of another tile from the same picture,
turned or flipped, and gets its own shade, a little wear, and now and then a chipped corner. A few
soft stains run across the tiles. The lines between the tiles stay where they were. Dirt and rock
floors, and the dirt or rock lying on a covered floor, are a patchwork of their picture, so no pebble
sits in the same place twice.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test has its own link. Use the Map to
find the rooms named in each test.

## 317.1 The abandoned temple

The same zone as [281.3](S-281-covered-floors.md#2813-an-abandoned-temple): a mine beside an
abandoned temple, its tiles with some dirt crept over them.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=sequential&district_plan=mine_delve,temple&seed=2031&generate=1)

- [ ] **[MUST]** Stand in a big temple room and look across the floor. Is it hard to find the same
      tile, with the same marks, over and over?
- [ ] **[MUST]** Are the tiles still the same tiles as before: the same size, in the same straight
      rows, with the same lines between them?
- [ ] **[MUST]** Do the floor's edges meet cleanly: no line or step where one copy of the picture
      meets the next?
- [ ] **[SHOULD]** Do the light and dark tiles still take turns, as a checkerboard?
- [ ] **[SHOULD]** Is the dirt over the tiles patchy, with no pebble pattern you can spot?
- [ ] **[SHOULD]** Walk into the mine. Is its dirt floor free of a pattern you can spot?

## 317.2 A fortress floor

A fortress with a goblin warren dug into it, the zone of
[281.1](S-281-covered-floors.md#2811-goblins-dug-into-a-fortress). The fortress floors are small
stone blocks laid in a pattern.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2002&generate=1)

- [ ] **[MUST]** Look across a big fortress room's floor. Is it hard to find the same block, with
      the same marks, over and over?
- [ ] **[MUST]** Do the blocks still lie in the same pattern, with the same lines between them?
- [ ] **[SHOULD]** Do the stains and chipped corners look like wear, not like dirt spilt on purpose?
- [ ] **[SHOULD]** Do the dirty tiles at the goblin door still match the clean tiles next to them,
      tile for tile?

## Known, not this step

- The picture is still the same picture every 28 u (one texture), as in stock floors. A floor that
  changes from room to room, or a bigger texture, needs the build itself to change
  ([step 317's follow-ups](../pillars/P-5-look-and-feel/slices/S-317-floor-variety/archive.md#follow-ups)).
- Walls, ceilings and wilderness ground keep their plain picture.
- The brick size for giants is [step 315](../pillars/P-5-look-and-feel/slices/S-315-race-texture-scale/tasks.md).

<details>
<summary>Reference</summary>

Code: `generators/textures/variety.py` (`vary`, `repeat_score`), used by
`generators/textures/library.py` `floor_rgb` and `covered_rgb`; seeded by the floor material's
name, so a floor and its covered rows match tile for tile.

Repeat score (`variety.repeat_score`): the highest autocorrelation peak of the picture's detail
away from lag 0 over the wrapped texture, with the joints left out. 1.0 is an exact repeat inside
the texture. Stock classic floors (59 bitmaps from befallen, unrest, templeveeshan, soltemple,
kaesora, sebilis, qeynos and gukbottom): median 0.10, 75th percentile 0.23, laid floors up to 0.60
and 0.74.

| Floor | Pack picture | Before | After |
|---|---|---|---|
| `temple_floor` | `floor_tiles_tan_large` | 1.000 | 0.329 |
| `fortress_floor` | `floor_stone_pattern_small` | 1.000 | 0.452 |
| `dungeon_floor` | `floor_stone_pattern` | 1.000 | 0.291 |
| `mine_delve_floor` | `floor_ground_dirt` | 1.000 | 0.154 |
| `wizard_lair_floor` | `floor_tiles_blue_small` | 1.000 | 0.554 |
| `temple_floor_covered_dirt_whole` | tiles under dirt | 0.610 | 0.139 |

All 22 library room floors: 1.000 before, median 0.404 and at most 0.573 after. Recipe floors
(Textures: procedural) were already their own across the texture: 0.016 to 0.028.

</details>
