# Step 67: Map names

[Step 67](../pillars/P-4-true-layout/slices/S-67-map-names/tasks.md) is part of [P-4, True layout](../pillars/P-4-true-layout/PLAN.md).
Waiting on the user's look ([task 4](../pillars/P-4-true-layout/slices/S-67-map-names/cards/04-look.md)).

## What changed

Each District's coloured area on the map now stops where its neighbour's starts. Before, two areas could lie over
each other: in the gap between two rooms, along a hall, or where rooms of two Districts sit one above the other
([P-4-2](../pillars/P-4-true-layout/OPEN.md#p-4-2)). Where two areas meet, each side takes its half.

The rest was already in place from [step 45](S-45-map-labels.md) and [step 48](S-48-names.md), and this step only
checked it over 40 new seeds: District names never sit on each other or on the key
([P-4-6](../pillars/P-4-true-layout/OPEN.md#p-4-6)), the map and the page name each District the same way, from one
rule ([P-1-21](../pillars/P-1-web-app/OPEN.md#p-1-21), [P-1-23](../pillars/P-1-web-app/OPEN.md#p-1-23)), and a map
whose walls could not be traced still has its layers ([P-4-3](../pillars/P-4-true-layout/OPEN.md#p-4-3)).

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Both tests are on the map: click **Map** once the zone has
loaded.

## 67.1 A crowded District map

Three Districts close together (a third joins the two asked for), with long names. One of District 3's rooms sits
under District 1's rooms, on a lower Level. Before this step the coloured areas lay over each other there and along
the halls, so some spots were tinted by two.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&room_count=16&verticality=moderate&districts=1&district_relationship=factional&district_plan=corrupted_sanctum,sunken_ruin&seed=1&generate=1)

- [ ] **[MUST]** Is every spot on the map tinted by one District's colour at most, never two mixed together?
- [ ] **[MUST]** Does each District's area still cover its own rooms, except where two Districts' rooms are
      stacked (that spot shows District 1)?
- [ ] **[MUST]** Where two areas meet, do their dashed edges meet, not cross?
- [ ] **[MUST]** Do the names read "District 1 — corrupted sanctum", "District 2 — sunken ruin" and "District 3 — wizard
      lair", the same as the Plan panel?
- [ ] **[SHOULD]** Does each name sit near its own District's area, clear of the key in the top right corner?

## 67.2 Names that once sat on each other

Three Districts whose tops line up. Before [step 48](S-48-names.md) two of the names were drawn on top of each
other here ([48.2](S-48-names.md#482-district-names-stay-apart-on-the-map) is the same zone).

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=classic&room_count=30&verticality=moderate&districts=1&district_relationship=intrusion&district_plan=corrupted_sanctum,sunken_ruin,tomb&seed=2003&generate=1)

- [ ] **[MUST]** Can you read every District name, with none on top of another?
- [ ] **[MUST]** Is every name clear of the key?
- [ ] **[MUST]** Are the three coloured areas apart, none lying over another?
- [ ] **[SHOULD]** Turn the Districts layer off and on in the map's layer list: do the areas and the names go and
      come back together?

## Known, not this step

- Rooms of two Districts stacked one above the other on different Levels share one spot on a top-down map; that
  spot now goes to one District (the lower number), so the other's area has a gap there.
- The 3D view is unchanged: the map only draws.

<details>
<summary>Reference</summary>

The split is `generators/mapgeom._split_shared`, called by `district_regions`: a cell two Districts' shapes claim
goes to the District whose own room is there, else to whichever reaches it first growing a cell at a time from
the cells it holds alone, a tie to the lower id.

Sweep (layout only), seeds 1-40, each with a layout, room count, relationship and plan drawn from its seed:
`tests/test_mapview_layers.py::test_sweep_labels_keep_apart_and_name_districts_as_the_page` (labels apart, off the
key, on the map, named as `/api/controls` words them; traced map and failed trace) and
`::test_sweep_district_regions_never_overlap`. Before the split, a scan of graph and classic, 12/16/24/30 rooms,
four relationships and four plans, seeds 1-2: 14 of 38 builds had two regions sharing cells (67.1 had 2,978 of
53,219); after, 0. A forced trace failure keeps the layers:
`tests/test_pipeline.py::TestMapPostPass::test_extractor_raises_falls_back_to_schematic`.

Map time, six District maps rendered alternately with and without the split, 20 rounds: 99.6 ms and 100.5 ms a map
at best.

</details>
