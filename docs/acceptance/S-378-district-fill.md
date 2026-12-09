# Step 378: District fill

[Step 378](../pillars/P-4-true-layout/slices/S-378-district-fill/tasks.md) is part of
[P-4, True layout](../pillars/P-4-true-layout/PLAN.md), for
[S-378-Req-1](../pillars/P-4-true-layout/slices/S-378-district-fill/requirements.md#s-378-req-1),
[S-378-Req-2](../pillars/P-4-true-layout/slices/S-378-district-fill/requirements.md#s-378-req-2) and
[P-4-17](../pillars/P-4-true-layout/OPEN.md#p-4-17).
Waiting on your look ([task 3](../pillars/P-4-true-layout/slices/S-378-district-fill/cards/03-look.md)).

## What changed

At your look at [step 78](../pillars/P-4-true-layout/slices/S-78-district-map/archive.md), you asked for the rooms
to take their District's colour, since the words already say which room is a hub, a climax or a dead end.

- **Each room is filled with its District's colour.** The colour is the one beside the District's name in the key.
- **The role colours are gone on a map with Districts.** The words (hub, climax, dead end, entrance) still name
  them, and the key no longer lists the role colours.
- **Every word has a thin dark edge** on a map with Districts, so it reads on any colour.
- **A map with no Districts looks just as it did.**

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Click **Map** once the zone has loaded. The role words are
on the **Gates and pacing** layer, which starts off: turn it on in the map's layer list to see them.

## 378.1 The busy map from 375.1

Three Districts and 30 rooms ([375.1](S-375-map-key.md#3751-the-busy-map-from-672)).

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=classic&room_count=30&verticality=moderate&districts=1&district_relationship=intrusion&district_plan=corrupted_sanctum,sunken_ruin,tomb&seed=2003&generate=1)

- [ ] **[MUST]** Is every room filled with one District's colour, the same colour as the box beside that District's
      name in the key?
- [ ] **[MUST]** Can you read every word on every room (room ids, room types, depth numbers, race and mixed tags)?
- [ ] **[MUST]** Turn on **Gates and pacing**. Does each hub, climax, dead end and entrance still say so in words,
      in plain white, with no role colour on the room?
- [ ] **[MUST]** Is the key free of the old role rows (entrance, hub, climax, dead end)?
- [ ] **[SHOULD]** Turn the **Districts** layer off. Do the rooms go back to one plain grey, and the key's District
      rows go with them? Turn it on again: do the colours come back?
- [ ] **[SHOULD]** Can you tell the three Districts apart at a glance?

## 378.2 A smaller map from 375.2

Districts close together in 16 rooms ([375.2](S-375-map-key.md#3752-a-smaller-map-from-671)).

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&room_count=16&verticality=moderate&districts=1&district_relationship=factional&district_plan=corrupted_sanctum,sunken_ruin&seed=1&generate=1)

- [ ] **[MUST]** Is every room filled with its District's colour, matching the key?
- [ ] **[MUST]** Can you read every word on every room?

## 378.3 A zone with no Districts

The same 16 rooms with Districts off.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&room_count=16&verticality=moderate&seed=1&generate=1)

- [ ] **[MUST]** Are the rooms still coloured by role (green entrance, blue hubs, purple climax, brown dead ends),
      with those rows in the key, as before?

## Known, not this step

- The role words sit on the **Gates and pacing** layer, which starts off, so on a map with Districts the roles show
  only once that layer is on (a follow-up in the
  [step 378 archive](../pillars/P-4-true-layout/slices/S-378-district-fill/archive.md#follow-ups)).
- The **EQ export view** and the plain schematic the quality sweep draws are unchanged.
- A busy map's key still sits beside the zone ([P-4-20](../pillars/P-4-true-layout/OPEN.md#p-4-20)).

<details>
<summary>Reference</summary>

`generators/mapview.py`: on the layered map of a zone of two or more Districts, every room's base fill is the
plain (`standard`) one, and the Districts layer draws each room again (`district-room`, the lower rooms first) with
`fill` its District's key colour at `fill-opacity` 0.35 and a stroke in that colour. The key's District swatch is
drawn the same way (plain fill, the region's 0.12 tint, the room fill), so swatch and room composite to within
2 levels per channel (contrast 1.02:1). The role labels are `#e8eef2`; every `<text>` on the layers (not the EQ
export view) carries a halo, `paint-order="stroke" stroke="#0f0f16" stroke-width="3"`.

Measured on districted seeds 1-40 and seeds 2003 and 1 (traced and failed-trace maps, 84 maps): 1648 District
room fills, every one equal to its District's key colour; 5364 labels over a District room, every one in the halo;
worst label colour against the halo 5.53:1 (the giant race tag, `#7986cb`), room ids 8.7:1, depth numbers 16.3:1.
Without the halo the same labels would read at 1.02 to 3.05:1 at worst, so the halo is what keeps them readable.
No-District seeds 1-40 (graph and classic, traced, failed-trace and schematic, 240 maps): byte-identical. Tests:
`tests/test_mapview_layers.py::test_sweep_the_key_covers_nothing_and_names_districts_as_the_page`,
`::test_a_zone_without_districts_has_no_district_fill_or_halo`.

</details>
