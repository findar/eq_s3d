# Step 337: Floor seam

[Step 337](../pillars/P-5-look-and-feel/slices/S-337-floor-seam/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-337-Req-1](../pillars/P-5-look-and-feel/slices/S-337-floor-seam/requirements.md#s-337-req-1). It
comes from your two looks at [step 317](S-317-floor-variety.md#3171-the-abandoned-temple): "317: can
still spot the seam between room 5and2" and "317: repeat has same issue previously reported at
threshold in room 11". Waiting on your look ([task 3](../pillars/P-5-look-and-feel/slices/S-337-floor-seam/cards/03-look.md)).

## What changed

The hall from room 2 to room 5 runs on the mine's rock floor, then on the mine's dirt floor for its
last stretch, where its walls get their caps. Both floors use the same dirt picture in the same
colour. But each was mixed up its own way, so the pebbles jumped on a straight line where the two
met. Now a floor's picture is mixed up the same way whatever it is called, so the two floors are one
picture and the pebbles carry on across.

In room 11, the same few big dirt blots and a few grey-green tiles came back every 28 u, in neat
rows. You could see the texture repeat across the room. Now the dirt lies in many small drifts, the
stains are small, and no tile is a different colour from the rest. The repeat is much harder to see.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test has its own link. Use the Map to
find the rooms named in each test.

## 337.1 The hall from room 2 to room 5

The zone of [317.1](S-317-floor-variety.md#3171-the-abandoned-temple): a mine beside an abandoned
temple.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=sequential&district_plan=mine_delve,temple&seed=2031&generate=1)

- [ ] **[MUST]** Walk from room 2 into the hall to room 5. Where the hall's walls get their caps,
      look down. Is there no straight line across the floor, with the pebbles carrying on?
- [ ] **[MUST]** Where the hall meets room 5's tiles, does the dirt stop on a clean edge, as before?
- [ ] **[SHOULD]** Is the hall's dirt floor still free of a pattern you can spot?

## 337.2 The temple floor in room 11

The same zone. Room 11 is the temple's biggest room, its tiles with dirt crept over them.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=sequential&district_plan=mine_delve,temple&seed=2031&generate=1)

- [ ] **[MUST]** Stand at room 11's door and look across the floor. Is it hard to see the same
      patch of dirt, or the same tile, come back in rows?
- [ ] **[MUST]** Is the dirt still over the tiles, in small drifts?
- [ ] **[SHOULD]** Do the light and dark tiles still take turns, as a checkerboard, with no tile in
      an odd colour?
- [ ] **[SHOULD]** Walk to rooms 5, 7 and 9. Do their floors look the same way?

## Known, not this step

- The texture still repeats every 28 u, as stock floors do. Less stands out, but a longer repeat
  needs a bigger texture or a floor that changes from room to room
  ([step 317's follow-ups](../pillars/P-5-look-and-feel/slices/S-317-floor-variety/archive.md#follow-ups)).
- A hall that turns right at a door between two rooms of one floor has no room for a sill, so its
  tiles can still jump on the door line (one door in 11 builds;
  [step 337's follow-ups](../pillars/P-5-look-and-feel/slices/S-337-floor-seam/archive.md#follow-ups)).
- With Textures set to procedural, the mine's rock and dirt floors are two different pictures, and
  still meet on a line.

<details>
<summary>Reference</summary>

Code: `generators/textures/library.py` `floor_rgb` (seeded by the pack picture, not the name),
`COVER_PERIODS` (16, 48), was (4, 16); `generators/textures/variety.py` `PIECE_WARMTH` 0.01, was
0.025, `STAIN_PERIODS` (6, 16), was (3, 12), and `landmark_share`.

The seam: `corr_5` (room_2 to room_5) runs on `mine_delve_rock_floor`, then past its Seam at
y = 56.3 on `mine_delve_floor`. Both draw `floor_ground_dirt` in (82, 76, 70). Before, the two
textures differed (mean 9.6 a channel); now they are the same bytes.

Landmark share (`variety.landmark_share`: the share of the picture's light and dark in shapes a
third of the texture across or bigger):

| Floor | Landmark before | Landmark after | Repeat before | Repeat after |
|---|---|---|---|---|
| `temple_abandoned_floor` (room 11's tiles) | 0.031 | 0.039 | 0.319 | 0.331 |
| `temple_abandoned_floor_covered_dirt_whole` (room 11) | 0.363 | 0.117 | 0.149 | 0.120 |
| `temple_abandoned_floor_covered_dirt` (band, door row) | 0.491 | 0.121 | 0.175 | 0.075 |
| `temple_abandoned_floor_covered_dirt_thin` | 0.388 | 0.116 | 0.148 | 0.099 |
| `fortress_floor_covered_rubble` | 0.424 | 0.120 | 0.104 | 0.236 |
| 21 library room floors, median | 0.024 | 0.013 | 0.420 | 0.383 |

Repeat is `variety.repeat_score` (step 317's: how much the picture repeats inside itself; stock
median 0.10, laid floors to 0.74). Room 11's floor goes through the library path (`floor_rgb`,
`covered_rgb`), not the recipe painters.

</details>
