# Step 102: Stair labels

[Step 102](../pillars/P-2-traversable/slices/S-102-stair-labels/tasks.md) is part of
[P-2, Traversable](../pillars/P-2-traversable/PLAN.md). It fixes
[P-2-29](../pillars/P-2-traversable/OPEN.md#p-2-29) and [P-2-30](../pillars/P-2-traversable/OPEN.md#p-2-30), for
[S-102-Req-1](../pillars/P-2-traversable/slices/S-102-stair-labels/requirements.md#s-102-req-1).
Waiting on the user's look ([task 3](../pillars/P-2-traversable/slices/S-102-stair-labels/cards/03-look.md)).

## What changed

Since [step 90](S-90-stair-maps.md) each stair has a name on two maps: a small yellow word on the page's map, and a
small blue-green label in the map files the game reads. Two copies of the same rule worked out where those go. Now
one rule does it for both, so the two maps always agree.

The game's map is split into layers, one for each floor height. A stair that climbs from one floor to another used to
get its label on one layer only. Now it gets a label on every layer it passes through, so you see it from the top
floor and from the bottom floor.

## How to test

Test 102.1 is on the page: follow [How to run a test](README.md#how-to-run-a-test) and click **Map** once the zone has
loaded. Test 102.2 is in the game client: follow the steps in that test.

## 102.1 The page's two maps agree

A human dungeon of 12 rooms with three climbs: two stair towers and a water column. It is the same zone as
[90.1](S-90-stair-maps.md#901-the-key-names-the-stairs). (This test used to look for two switchback stairs. Master now
builds every climb this tall as a stair tower, so the stair words are "stair tower" now.)

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=12&seed=13&generate=1)

- [ ] **[MUST]** Are there three yellow stair words on the map: two "stair tower" and one "water column"?
- [ ] **[MUST]** Pick the **EQ export view** in the map's layer list. Is there a blue-green label ("Stair_tower" twice,
      "Water_column" once) at each place a yellow word was, and nowhere else?
- [ ] **[SHOULD]** Does each blue-green label read cleanly, not smeared? (Each stair now has a label on both of this
      zone's layers, drawn at the same spot, so they should sit exactly on top of each other.)

## 102.2 A tall stair shows on every layer in the game

A human dungeon of 30 rooms with seven climbs: one spiral stair (room_8 down to room_5) and six stair towers, over
three map layers. Every one of those stairs climbs from one layer to the next. It is the same zone as
[90.2](S-90-stair-maps.md#902-the-games-map-window-names-the-stairs). (This test used to look for two spirals and five
switchbacks. Master now builds one spiral here, and every other climb this tall as a stair tower.)

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=30&seed=11&generate=1)

Then put it in the game, as in [step 84](S-84-zone-row-doors.md#how-to-test):

1. In the side panel's **Export** row, leave the target at **arena** and press **Export to arena**.
2. Follow its `INSTALL.txt` ([GUIDE step 4](../GUIDE.md#4-load-a-generated-zone)). It copies the map files
   (`maps\arena*.txt`) into the client's `maps` folder, after moving the stock ones aside.
3. Restart the server, or type `#reload zone arena` in game, then `#zone arena`.
4. Open the map window (the **EQ** button, then **Map**).

- [ ] **[MUST]** Show the middle floor's layer. Do you see all seven stair labels: "Spiral_stair" once and
      "Stair_tower" six times?
- [ ] **[MUST]** Show the lowest floor's layer. Do you see five "Stair_tower" labels?
- [ ] **[MUST]** Show the highest floor's layer. Do you see two stair labels: "Spiral_stair" and one "Stair_tower"?
- [ ] **[MUST]** Walk down the spiral stair. Is its "Spiral_stair" label on the stair in the map window both at the
      top and at the bottom?
- [ ] **[SHOULD]** Are the "Entrance" and "Boss" labels and the walls still there, as before?

## Known, not this step

- No zone in these tests has a stair that crosses three layers. The code labels one on all three (a test checks a
  made-up one), but you can't see it here.

<details>
<summary>Reference</summary>

Code: `generators/eqmap.stair_marks` is the one stair finder; each `StairMark` now carries the stair's foot and head
heights (`z_lo`, `z_hi`) and its flights and landings. `generators/mapview._stair_labels` draws the page's words from
it. `eqmap.stair_layers` lists every depth band holding some height in `[z_lo, z_hi]`, and `build_map_file` writes a
`P` label in each, 2 u (`LABEL_LIFT`) over the middle of the stair's part in that band (else one label at its mid
height in the Main_Band). A stair inside one band keeps its one label at its mid height, as in step 90.

Builds (`python main.py generate`, validated in one attempt at the link's seed), labels read back from the written map
files (world x, y, z):

| Test | Build | Bands (file: heights) | Stair labels written |
|---|---|---|---|
| 102.1 | dungeon, 12 rooms, seed 13 | `s102a.txt`: below 42.1; `_1`: 42.1 and up | 3 in each file: Stair_tower (corr_9, room_5 to room_6, 10 flights) at (-136.0, -91.9), z 16.3 and 67.8; Stair_tower (corr_1, room_5 to room_3, 8 flights) at (-121.1, -282.8), z 23.0 and 67.8; Water_column (corr_6, room_2 to room_1) at (22.8, -316.4), z 23.0 and 62.0 |
| 102.2 | dungeon, 30 rooms, seed 11 (re-read on master 2026-12-14) | main file: -32.2 to 43.6; `_1`: below -32.2; `_2`: 43.6 and up | main 7 (Spiral_stair, 6 Stair_tower); `_1` 5 Stair_tower (corr_3, corr_7, corr_10, corr_19, corr_28, each down to a floor at -68.1); `_2` 2: Spiral_stair (corr_6, room_8 at 87.9 to room_5 at 9.9) at (-29.6, 269.1), z 28.8 in the main file and 67.8 in `_2`, and Stair_tower (corr_11, room_11 at -1.3 to room_15 at 76.7) at (33.3, -274.5), z 23.2 and 62.2 |

Before this step the same builds wrote one label per stair: 3 and 7.

102.2 re-checked on master c26b8aec (2026-12-14), the build through the server (validated in one attempt): seed 11
now builds one spiral (the same as [38.2](S-38-vertical-travel.md#382-a-spiral-stair)'s) and six stair towers, and
master builds no switchbacks. The labels per layer read back from the written map files and the map's **EQ export
view** (its `data-eq-layer` 0, 1 and 2) agree.

Tests: `tests/test_level_sidecar_maps.py::test_s102_one_finder_serves_both_maps` (the page's stairs and the file's are
`stair_marks`, at its points; with it emptied neither map draws one),
`::test_s102_a_tall_stair_is_labelled_on_every_layer` (0 to 150 over bands split at 50 and 100: labels at 27, 77 and
127; walls and room labels unchanged) and `::test_s90_each_stair_labelled_in_its_band_file` (two stacked builds, a
label per crossed band); `tests/test_eqmap.py::test_map_files_mirror_outline` and `::test_map_records_on_floor`.

</details>
