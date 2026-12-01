# Step 78: District map

[Step 78](../pillars/P-4-true-layout/slices/S-78-district-map/tasks.md) is part of [P-4, True layout](../pillars/P-4-true-layout/PLAN.md).
Waiting on the user's look ([task 4](../pillars/P-4-true-layout/slices/S-78-district-map/cards/04-look.md)).

## What changed

Where a room of one District sits right above a room of another, on a different floor, the map now colours that
spot for the room on top, the one you see looking down. Before, the spot went to whichever District had the lower
number, so the upper District's area had a hole over its own room
([P-4-7](../pillars/P-4-true-layout/OPEN.md#p-4-7)).

The other two map items were checked again: District areas never lie over each other, and no District name sits
under the key ([P-4-2](../pillars/P-4-true-layout/OPEN.md#p-4-2), done in [step 67](S-67-map-names.md)).

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Both tests are on the map: click **Map** once the zone has
loaded.

## 78.1 A District on top of another

Two Districts. Two of District 2's rooms (room_2 and room_5) sit right above two of District 1's rooms (room_9 and
room_11), one floor down. Before this step the map coloured those spots for District 1, so District 2's area had
holes where its own rooms are.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&room_count=12&verticality=moderate&districts=1&district_relationship=factional&seed=19&generate=1)

- [ ] **[MUST]** Are room_2 and room_5 inside District 2's coloured area, with no hole over them?
- [ ] **[MUST]** Is every spot on the map tinted by one District's colour at most, never two mixed together?
- [ ] **[MUST]** Does District 1's area still cover the parts of room_9 and room_11 that stick out from under the
      rooms above?
- [ ] **[SHOULD]** Walk down to room_9 or room_11 in the 3D view: is it really one floor below room_2 or room_5?

## 78.2 A District that wraps round another

Two Districts, one curling round the other. Before [step 45](S-45-map-labels.md) its area covered the other
District's rooms; this checks it still doesn't, and that the names keep off the key.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=classic&room_count=24&verticality=moderate&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2000&generate=1)

- [ ] **[MUST]** Does each District's area cover its own rooms and none of the other District's rooms?
- [ ] **[MUST]** Where the two areas meet, do their dashed edges meet, not cross?
- [ ] **[MUST]** Is each District name clear of the key in the top right corner?
- [ ] **[SHOULD]** Does each name sit near its own District's area?

## Known, not this step

- Two District names can still sit near each other when their areas' tops line up; they never overlap
  ([P-4-6](../pillars/P-4-true-layout/OPEN.md#p-4-6)).
- The 3D view is unchanged: the map only draws.

<details>
<summary>Reference</summary>

The split is `generators/mapgeom._split_shared`, called by `district_regions`. `DistrictPiece.floors` carries each
room's floor height (`generators/mapview.district_pieces` fills it from `RoomSpec.floor_z`); a cell two Districts'
own rooms both cover goes to the one whose room there is higher, a tie (same height) to the lower id.

Seeds 1-40 of the step 67 sweep (`tests/test_mapview_layers.py::_sweep_spec`): 3 builds change (seeds 19, 21 and
33; 78.1 is seed 19), 0 regions overlap and 0 labels meet the key on any
(`::test_sweep_district_regions_never_overlap`, `::test_sweep_labels_keep_apart_and_name_districts_as_the_page`).
Stacked pair: `::test_a_stacked_spot_goes_to_the_upper_district`. 78.2 is the first wrapping case of
`::test_a_district_region_covers_only_its_own_rooms`.

</details>
