# Step 90: Stair maps

[Step 90](../pillars/P-2-traversable/slices/S-90-stair-maps/tasks.md) is part of
[P-2, Traversable](../pillars/P-2-traversable/PLAN.md). It fixes
[P-2-24](../pillars/P-2-traversable/OPEN.md#p-2-24) and [P-2-25](../pillars/P-2-traversable/OPEN.md#p-2-25), for
[S-90-Req-1](../pillars/P-2-traversable/slices/S-90-stair-maps/requirements.md#s-90-req-1).
Waiting on the user's look ([task 3](../pillars/P-2-traversable/slices/S-90-stair-maps/cards/03-look.md)).

## What changed

Since [step 71](../pillars/P-2-traversable/slices/S-71-stair-records/archive.md) the page's map writes a small yellow
word on each stair that says what kind it is: "switchback", "spiral", "stair" or "water column". This step adds a row
for those words to the map's key, so you know what they are.

The map files the game reads (the map window in EverQuest) now name each stair too. Each stair gets a small blue-green
label: "Switchback", "Spiral_stair", "Stair" or "Water_column". Nothing else in those files changed.

## How to test

Test 90.1 is on the page: follow [How to run a test](README.md#how-to-run-a-test) and click **Map** once the zone has
loaded. Test 90.2 is in the game client: follow the steps in that test.

## 90.1 The key names the stairs

A human dungeon of 12 rooms with three climbs: two stair towers (room_5 down to room_6, and room_5 down to room_3)
and a water column (room_2 down to room_1). It is the same zone as
[38.1](S-38-vertical-travel.md#381-a-long-stair-rests-at-landings). (This test used to look for two switchback stairs.
Master now builds every climb this tall as a stair tower, so the stair words are "stair tower" now.)

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=12&seed=13&generate=1)

- [ ] **[MUST]** In the key at the top right of the map, is there a row with a yellow square that reads
      "stair (by its shape)"?
- [ ] **[MUST]** Are there three yellow stair words on the map: two "stair tower" and one "water column"?
- [ ] **[MUST]** Is each yellow word on its stair, between the two rooms it joins?
- [ ] **[SHOULD]** Turn the **Stairs** layer off in the map's layer list. Do the yellow words and the key's stair row
      go away together, and come back when you turn it on?
- [ ] **[SHOULD]** Pick the **EQ export view** in the map's layer list. Do you see three blue-green labels on the
      light sheet, "Stair_tower" twice and "Water_column" once, where the yellow words were?

## 90.2 The game's map window names the stairs

A human dungeon of 30 rooms with seven climbs: two spiral stairs (room_7 down to room_10, and room_3 down to room_6)
and five switchbacks. It is the same zone as [38.2](S-38-vertical-travel.md#382-a-spiral-stair).

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=30&seed=11&generate=1)

Then put it in the game, as in [step 84](S-84-zone-row-doors.md#how-to-test):

1. In the side panel's **Export** row, leave the target at **arena** and press **Export to arena**.
2. Follow its `INSTALL.txt` ([GUIDE step 4](../GUIDE.md#4-load-a-generated-zone)). It copies the map files
   (`maps\arena*.txt`) into the client's `maps` folder, after moving the stock ones aside.
3. Restart the server, or type `#reload zone arena` in game, then `#zone arena`.
4. Open the map window (the **EQ** button, then **Map**).

- [ ] **[MUST]** Do you see seven small blue-green stair labels: "Spiral_stair" twice and "Switchback" five times?
- [ ] **[MUST]** Walk to one of the spiral stairs. Is its "Spiral_stair" label on that stair in the map window?
- [ ] **[MUST]** Are the "Entrance" and "Boss" labels and the walls still there, as before?
- [ ] **[SHOULD]** Are the stair labels smaller than "Entrance" and "Boss", so they don't crowd the map?

## Known, not this step

- The yellow words on the page's map and the labels in the game's files are worked out by two copies of the same
  rule ([archive follow-up](../pillars/P-2-traversable/slices/S-90-stair-maps/archive.md#follow-ups)). They agree
  today.
- A stair that climbs from one map layer to another is labelled on the layer that holds its middle height, so it may
  show on the upper or the lower floor's layer, not both.

<details>
<summary>Reference</summary>

Code: the key row is `generators/mapview._layered_legend` (`has_stairs`, layer `stairs`, swatch `#ffe082`). The map
files: `generators/eqmap.stair_marks` (one `StairMark` per corridor `builder.stair_shape` names, at the stairwell's
centre for a Switchback, spiral or water column, else the carry leg's middle, at the stair's mid height) and
`build_map_file`, which writes each as a `P` label, colour `STAIR_COLOUR` (0, 110, 140), size `STAIR_LABEL_SIZE` 1,
text `STAIR_TEXT`, lifted `LABEL_LIFT` 2 u, in the band holding its mid height (else the Main_Band).

Builds (`python main.py generate`, validated in one attempt at the link's seed):

| Test | Build | Stairs (corridor, rooms, shape) | Labels written |
|---|---|---|---|
| 90.1 | dungeon, 12 rooms, seed 13 (re-read on master 2026-12-14) | corr_1 room_5→room_3 stair tower (8 flights); corr_6 room_2→room_1 water column; corr_9 room_5→room_6 stair tower (10 flights) | `s90a.txt` and `s90a_1.txt` each: Stair_tower twice, Water_column (one label per stair on every layer it crosses, since [step 102](S-102-stair-labels.md)) |
| 90.2 | dungeon, 30 rooms, seed 11 | corr_3 room_7→room_10 spiral; corr_27 room_3→room_6 spiral; corr_6, corr_7, corr_10, corr_11, corr_18 switchback | 7 stair labels over `s90b.txt`, `_1`, `_2` |

Tests: `tests/test_level_sidecar_maps.py::test_s90_stairs_legend_row_and_map_file_labels` (the key row, one label per
stair, every other record unchanged) and `::test_s90_each_stair_labelled_in_its_band_file` (the written files of two
stacked builds); `tests/test_eqmap.py::test_map_files_mirror_outline_builds` and `::test_map_records_on_floor`
(stair labels on box builds); `tests/test_mapview_layers.py::test_eq_view_is_what_the_map_file_carries`.

</details>
