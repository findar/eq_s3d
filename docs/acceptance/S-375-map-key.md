# Step 375: Map key

[Step 375](../pillars/P-4-true-layout/slices/S-375-map-key/tasks.md) is part of
[P-4, True layout](../pillars/P-4-true-layout/PLAN.md), for
[S-375-Req-1](../pillars/P-4-true-layout/slices/S-375-map-key/requirements.md#s-375-req-1),
[S-375-Req-2](../pillars/P-4-true-layout/slices/S-375-map-key/requirements.md#s-375-req-2),
[P-4-18](../pillars/P-4-true-layout/OPEN.md#p-4-18) and [P-4-19](../pillars/P-4-true-layout/OPEN.md#p-4-19).
Waiting on your look ([task 3](../pillars/P-4-true-layout/slices/S-375-map-key/cards/03-look.md)).

## What changed

At your look at [67.2](S-67-map-names.md#672-names-that-once-sat-on-each-other), the Map's key lay on top of some
rooms.

- **The key never covers anything now.** It sits in a corner with nothing under it. If every corner is busy, it
  slides along an edge to a clear spot. If there is none, it sits beside the zone, and the map gets a bit wider to
  hold it.
- **The District names are in the key.** Each District's name sits beside its colour in the key. The map no longer
  writes the names over the coloured areas, so there is less on top of the rooms.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Click **Map** once the zone has loaded.

## 375.1 The busy map from 67.2

Three Districts and 30 rooms: before this step the key, top right, covered five rooms and four halls.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=classic&room_count=30&verticality=moderate&districts=1&district_relationship=intrusion&district_plan=corrupted_sanctum,sunken_ruin,tomb&seed=2003&generate=1)

- [ ] **[MUST]** Is the key clear of every room, every hall and every word on the map?
- [ ] **[MUST]** Does the key list "District 1 — corrupted sanctum", "District 2 — sunken ruin" and
      "District 3 — tomb", each beside a box the same colour as its area on the map?
- [ ] **[MUST]** Are the District names gone from the map itself (only the coloured areas show)?
- [ ] **[SHOULD]** Turn the **Districts** layer off and on in the map's layer list. Do the coloured areas and the
      key's District rows go and come back together?
- [ ] **[SHOULD]** Is the whole map, key included, still easy to read at a glance?

## 375.2 A smaller map from 67.1

Three Districts close together in 16 rooms (67.1's zone).

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&room_count=16&verticality=moderate&districts=1&district_relationship=factional&district_plan=corrupted_sanctum,sunken_ruin&seed=1&generate=1)

- [ ] **[MUST]** Is the key clear of every room, hall and word?
- [ ] **[MUST]** Does the key name each District beside its colour, and no name sit on the map?

## Known, not this step

- The **EQ export view** (what the in-game map shows) has no key and is unchanged.
- A map whose key goes beside the zone is wider than before; the zone itself is drawn the same size.

<details>
<summary>Reference</summary>

The key is placed in `generators/mapview.py` (`_key_spot`, `_key_margin`, `_key_obstacles`): the first clear corner
(top right, top left, bottom right, bottom left), else a spot 8 px apart along the right, left, top and bottom
edges, kept 4 px clear of every room box, corridor (its built route at full width; without walls also the straight
line drawn), traced wall, way in, Site, gate and drop mark, and every label. Else it goes right of everything drawn
and the map grows. The labels placed after keep off it.

Measured on the failed-trace layered map (seeds 2003, 2000, 19, 1, and districted seeds 1-40): before, 69 rooms,
60 corridors and 10 labels lay under the key; after, none; 18 of 44 maps grow. Seed 2003's real build: before,
`room_6`, `room_9`, `room_11`, `room_14`, `room_22` and `corr_16`, `corr_19`, `corr_27`, `corr_28` under the key
(map 720 x 616); after, none, the key beside the zone (map 905 x 616). Tests:
`tests/test_mapview_layers.py::test_the_key_covers_no_room_corridor_or_label`,
`::test_sweep_the_key_covers_nothing_and_names_districts_as_the_page`,
`::test_the_key_names_each_district_beside_its_colour`.

</details>
