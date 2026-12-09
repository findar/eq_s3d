# Step 364: Zone-in marker

[Step 364](../pillars/P-7-engaging/slices/S-364-zone-in-marker/tasks.md) is part of
[P-7, Engaging](../pillars/P-7-engaging/PLAN.md), for
[S-364-Req-1](../pillars/P-7-engaging/slices/S-364-zone-in-marker/requirements.md#s-364-req-1) and
[P-7-149](../pillars/P-7-engaging/OPEN.md#p-7-149).
Waiting on your look ([task 3](../pillars/P-7-engaging/slices/S-364-zone-in-marker/cards/03-look.md)).

## What changed

[Step 346](S-346-entryways.md) put the place you zone in at the dead end of a passage, but neither map showed where
that was.

- **The Map marks it.** A small green ring with a dot sits where you land, and the words **zone in** sit next to it.
  The words never cover another label. If there is no room next to the ring, they sit a little way off with a thin
  line back to it.
- **The legend has a row for it**, on the **Way in** layer. Turn that layer off and the ring goes too.
- **The in-game map marks it too**, the way stock maps mark their zone lines: a black point named `Zone_in`.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each link builds a 12-room graph dungeon with moderate
height. Click **Map**. The entryway is the thin passage that leaves the green entrance room and ends nowhere; the
ring should be near its dead end.

## 364.1 The zone-in on a plain dungeon

Seed 1: a plain human-sized dungeon.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&seed=1&generate=1)

- [ ] **[MUST]** On the **Map**, is there a green ring with a dot inside the entryway, near its dead end?
- [ ] **[MUST]** Do the words **zone in** sit next to the ring, without covering any other words on the map?
- [ ] **[MUST]** Does the legend have a **zone in** row with the same ring?
- [ ] **[SHOULD]** Turn off the **Way in** layer. Do the ring, its words and its legend row all go away?
- [ ] **[SHOULD]** Choose the **EQ export view**. Is there a point named `Zone_in` at the same spot?

## 364.2 The zone-in on a giant's dungeon

Seed 2001 (raced, fortress:giant + warren:goblin): a wide, long entryway, and a busy map with District names.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2001&generate=1)

- [ ] **[MUST]** On the **Map**, is the green ring inside the long passage, near its dead end?
- [ ] **[MUST]** Do the words **zone in** stay clear of the District names, room names and every other label?
- [ ] **[SHOULD]** Is it easy to see where you will start, at a glance?

## 364.3 In the game

- The link: build the zone from the 364.1 link, export it, and open it on the local server with
  [the guide](../GUIDE.md#4-load-a-generated-zone). Open the in-game map.

- [ ] **[SHOULD]** Is there a `Zone_in` label at the spot where you zoned in?
- [ ] **[SHOULD]** Does it read like a stock zone-line label (black, the same size as `to_...` labels)?

## Known, not this step

- A dungeon's zone line itself (the box at the dead end) is not drawn on either map; only the place you land is.
- A city and an outdoor dungeon have no entryway, so they get no ring
  ([step 346 decision 6](../pillars/P-7-engaging/slices/S-346-entryways/archive.md#decisions)). An outdoor dungeon
  still has its green way-in arrow.

## Reference

<details>
<summary>How it works and what the tests check</summary>

- The point both maps mark: [`generators/eqmap.py`](../../generators/eqmap.py) `zone_in_mark`, the spec's safe point
  when it has an entryway (`layout.entryway_of`), with the entryway's floor 5 u under it.
- The Map: [`generators/mapview.py`](../../generators/mapview.py) `_zone_in_marks`, on the `entrance` (Way in)
  layer, placed after every other label. The label search is the room labels' `_grid_spot`
  ([step 353](../pillars/P-7-engaging/slices/S-353-label-speed/archive.md)): the clear spot nearest the ring within
  10 px, else 70 px (with a leader line), else anywhere on the map.
- The in-game map: `eqmap.build_map_file`, a `P` record `Zone_in`, colour 0, 0, 0, size 3, 2 u over the entryway's
  floor, in the depth band holding it. Stock's RoF2 maps mark 241 zone lines `to_<Zone>`; 230 are black and size 3.
- Test: [`tests/test_mapview_layers.py`](../../tests/test_mapview_layers.py)
  `test_the_zone_in_is_marked_on_both_maps`.

Measured on the 50 Map inputs captured in step 353 (graph moderate 12, plain seeds 1-40 and raced seeds
2001-2010):

| | Plain, seeds 1-40 | Raced, seeds 2001-2010 |
|---|---|---|
| Ring at the safe point, on the Map | 40 of 40 | 10 of 10 |
| Label covering another label or the legend | 0 | 0 |
| `Zone_in` point at the safe point, in-game map | 40 of 40 | 10 of 10 |
| Label set far, with a leader line | 2 (seeds 38, 39) | 1 (seed 2008) |
| Maps where another label moved (the legend's new row) | 8 | 7 |

</details>
