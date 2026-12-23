# Archive — S-457 Drops outside Districts

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A rule's edge may carry a `drop` tag, always or by chance, as `hidden` and `swim` are; each base set has its own chance | `39887896` |
| 2 | A graph dungeon builds its tagged drops as one-way falls, with or without Districts, by the fit and height draw an intrusion drop has; linear at 0.5, and the built-share band (unmet for five sets, an xfail) | `44f444df`, `99068835` |
| 3 | One way past a point: every room reached from the entrance and a climax reached from every room (`layout.one_way_reach`, shared by the walk gate and the layout); a room with no way on fails as "trapped"; the sidecar's `oneway` lists the drops with no way back | `d2150854`, `8402d77f` |
| 4 | An intruder is entered one way as a whole when every drop of its pair lands in it; a dropped `abandoned_vs_active` Threshold is never locked | `0b224d4b` |
| batch fixes | The cases the drops moved: the no-tag hashes, the outdoor tomb's room recording, the shafts' only-way sweep, the flush, outline and map properties, the falls test's seeds | `8da9ef38`, `14cde9ad`, `80c23599`, `e6b63415`, `b54e4c29` |
| 5 | The look (passed 2026-12-23): a drop reads as a fall with the way back a walk round, and a linear zone runs in order past three one-way drops | `8d0d00b9` |
| 7 | A drop parts its floors and never climbs to its lip: the drop is capped at the floors' difference, and where they stand closer the lower room sinks or the upper rises | `ce40bd12` |

Three merges into master: `90856c7e` (tasks 1 to 4), `7e57dead` (the batch's fixes), `a9b7ab09` (task 7). Batches: gate over `b079b678` and full over `7e57dead` for tasks 1 to 4; `4a7a88be` for task 7 (gate 933 passed; full only the known failures). The lead's batch over `d69a8b60` holds all of it: gate 887 passed; full 8289 passed, 5 failed, all 5 pass alone.

## Decisions

1. **Drops outside Districts is step 457**, opened for Priority 1 ([`GOALS.md`](../../../../../GOALS.md#priority-1)): [step 390](../S-390-layout-review/design.md#proposals-ranked)'s proposal 6, after step 456.
2. **A drop needs no way back; a climax must stay reachable from every room** ([step 390 decision 3](../S-390-layout-review/archive.md#decisions), its answer 5): the walk gate's strong-connectivity rule becomes "reached from the entrance, and a climax reachable from every room", one definition shared by the gate and the layout. A drop that keeps a way back is still preferred.
3. **The tag says "may drop"; the build picks the high end** ([design](design.md#the-drop-tag)): the rule graph has no floors, so the direction is settled where `_drop_fit` sees them.

4. **Each base set has its own `drop` chance** (task 1): the sets start from different graphs (fortress's six start links take none), so one chance would drop more of one set's links than another's; `test_theme_grammars` compares only the grammars' `swim` and `hidden` chances.
5. **Linear drops at 0.5; the other sets keep task 1's chances** (task 2): only linear reaches the 0.08 to 0.14 built share. The others stay under it even at 1 (2 to 8 %: the fit refuses low rooms, short runs and stairs; the reach rule refuses drops into dead ends), and 1 re-draws every graph zone of those sets. The band's floor is an xfail for them in `test_graph_drops`.
6. **One reach rule, `layout.one_way_reach`, for the gate and the layout** (task 3): every room reached from the entrance and a climax reached from each; with no climax, the way back. `walk_targets` says when a graph is one way at all, and every check (gating, hidden walls, `gate_bars`, the shafts' ways, the climax move) keeps its old rule on a strongly connected graph. `_keep_drop` is the choice point: each fit tried for strong connectivity first, then for the rule; the sidecar's `oneway` lists the drops with no way back.
7. **An intruder is entered one way as a whole only when every drop of its pair lands in it** (task 4); a pair whose drops would fall out keeps its link flush. An `abandoned_vs_active` Threshold drops only into the District it leads into, and a dropped one is never locked (`_apply_gating` adds it to `no_lock`).

8. **A drop parts its floors; it never climbs to its lip** (task 7): `_drop_fits` caps a drop at its floors' difference, and where the floors stand closer than the drop drawn, the lower room sinks, then the upper rises, each as far as its own corridors' grades, its Level's band and the drops already kept allow, no other room moving (`_floor_room`; not on an Envelope build, a stair or Bridge room, or the entrance). The higher room may sink under the other too. Capping alone cut linear's share to 0.027; parting the floors keeps it in band (0.112 / 0.097).

## Follow-ups

- **Drops under stock's share for five base sets** ([P-7-199](../../OPEN.md#p-7-199), `parked (low value)`): classic_eq, warren, tomb, delve and fortress build 1 to 2 % of links as drops against stock's 11 % (2 to 8 % with every candidate tagged). Raising their chances re-draws every graph zone of those sets (35 seed-pinned quick-tier tests) and, for fortress, puts its hidden walls out of band.

## Notes

- Built share of dropping links, seeds 0-39 (drops / links), task 3's rule, as shipped: classic_eq 0.021 / 0.012 (16 / 30 rooms), warren 0.007 / 0.008, linear 0.113 / 0.102 (at 0.5), tomb 0.012 / 0.011, delve 0.006 / 0.011, fortress 0.013 / 0.010. Every linear drop is one way (a chain); 0 to 44 % of the others' (classic_eq 36 / 44 %).
- Whole one-way intruders (task 4), seeds 0-39, intrusion: none at the shipped `DROP_SHARE` (0.1) before or after (returns: graph 3 / 2, classic 0 / 0, unchanged); at `DROP_SHARE` 1 the graph layout gets 6 (16 rooms) and 4 (30) of 79 and 78 pairs, the classic layout none (returns 15 / 10 before, 11 / 6 after on the graph layout).
- Built share of dropping links after task 7 (no drop climbs to its lip), seeds 0-39, 16 / 30 rooms, before -> after: classic_eq 0.021 / 0.012 -> 0.012 / 0.008, warren 0.010 / 0.009 -> 0.007 / 0.004, linear 0.113 / 0.102 -> 0.112 / 0.097, tomb 0.016 / 0.017 -> 0.011 / 0.006, delve 0.011 / 0.012 -> 0.006 / 0.007, fortress 0.013 / 0.019 -> 0.003 / 0.004. Before it, 59 of 68 and 103 of 118 linear drops climbed to their lips; after, none in any set.
