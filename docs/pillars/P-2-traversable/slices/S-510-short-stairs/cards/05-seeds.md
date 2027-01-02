# 5 — The tests whose seeds moved

Index entry: [`tasks.md`](../tasks.md) task 5.

## Goal
[S-510-Req-1](../requirements.md#s-510-req-1). Every test that lost its case to the new layouts has a real built case again, and asserts what it did before.

## Done when
- [ ] These files pass whole with `-m ""`: `test_shafts`, `test_ladders_build`, `test_intrusion`, `test_graph_drops`, `test_resize`, `test_rails`, `test_lava_set`, `test_bridges`, `test_pinned_seeds`, `test_pack_liquids`, `test_liquid_looks`, `test_level_sidecar_maps`, `test_dark_insides`, `test_step_fronts`, `test_room_context`, `test_pit_ramps`, `test_hall_length`, `test_graph_tags`, `test_file_light`, `test_eqmap`, `test_edits_rooms`, `test_door_width_ceiling`, `test_district_gate`, `test_topology_levels` (byte pins and recordings excepted: [task 6](06-record.md)).
- [ ] A moved seed is replaced by the next seed that builds the case (or more rooms, dramatic, another theme). No case dropped, no assertion weaker.
- [ ] Only the sweep's number of Bridges and the share of built drops are set anew, from a measured sweep, with the margin they had ([decision 5](../archive.md)).
- [ ] `test_placement_stacks_stair_pairs` counts pairs that can stand one over the other, and sees more than 20 of them.
- [ ] A failure no seed explains is handed to [task 4](04-faults.md), with its example.

## Pitfalls
- A build that is broken can look like a case that moved: see what the test sees before changing its seed.

## Result
Open.
