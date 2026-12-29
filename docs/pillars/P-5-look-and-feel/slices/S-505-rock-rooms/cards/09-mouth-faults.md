# 9 — The new mouths hold in every dungeon

Index entry: [`tasks.md`](../tasks.md) task 9.

## Goal
[S-505-Req-2](../requirements.md#s-505-req-2). GitHub's whole run over [task 4](04-mouth.md) (`efbb94b2`, 2026-12-29) failed nine slow tests that all passed over `9688b873`. Some new mouths leave a room that can't be walked to, so the gate refuses the dungeon; some lay a wall's picture out of line or at another scale than its neighbour; and hewn rooms' ceilings vary less than the real ones do.

- Can't be walked to: `test_graph_layout_build.py::test_graph_builds_pass_the_gate_no_worse_than_classic[dungeon-classic_eq]` (53 of 54) and `::test_no_room_under_the_map_edge[1013818839]`, `test_outdoor_dungeon_controls.py::test_server_builds_it_and_the_sidecar_has_the_block`, `test_outdoor_levels.py::test_v8_outdoor_dungeon_goes_down[b-dramatic]`.
- Pictures: `test_wall_texel.py::test_wall_faces_keep_scale_and_line_up` [0] to [3].
- Ceilings: `test_walls_build.py::test_w11_built_zones_measure_like_their_stock_zones[hewn]` (0.19 for a band of 0.21 to 0.54).

## Done when
- [x] The commit names the cause of each of the nine, read off the built mesh.
- [x] Each is mended where it is caused. No test is loosened, no band moved, and no test built without mouths to pass. If one asks what the picked shape can't give, stop and report it with its numbers.
- [x] `tests/test_rock_mouths.py` holds the walk fault with the smallest build that shows it.
- [x] Eight of the nine pass (the ceilings went to [task 10](10-hewn-ceilings.md)), and so do the files they are in.
- [x] Refusals over the 280 builds of [P-5-426](../../../OPEN.md#p-5-426): no more than the five there were before the mouths.
- [x] In the three dungeons of task 4 still at least 80 of 107 mouths are new; if fewer, say how many and why.
- [x] The corpus, the room recordings and the pins, each case that moves explained; `python scripts/tier.py quick`.

## Result
e9be95b59 · eight of the nine mended · quick ✔ 7217 passed; gate and full: lead batch. Open: `test_w11` [hewn],
ceil_spread 0.191 for a least of 0.194 (0.206 with no mouths), which is the picked shape itself.
