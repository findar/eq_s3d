# Archive — S-415 Every hub hall a hub

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The hall's ways drawn first (`first = true`), the most-linked huge room drawn the biggest and squared (`embed.crown_hall`, `HALL_LEAD` 0.64), three placer readings brought to the gate's (a Box's walls, a dais walked over, a cut's way in); the dug-stair test re-planned; two latent walk-gate seams fixed (a POI on a shared floor edge, a throat a hair off a door's end); goldens and room fixtures re-recorded | `eeeb03a6`, `c84e064c`, `35ac577c`, `ba0488d3`, `10d269c0`, `16f5d3f0`, `e2288ddc`, `226e765c` |
| 2 | Acceptance file, tests 415.1 and 415.2 | `a4641a3b` |

## Decisions

1. **Every hub hall a hub is step 415** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The hall's ways are drawn first, and the most-linked huge room is drawn the biggest** (task 1, `eeeb03a6`, squared after the lead's ruling). On master `a1de8594` (seeds 1-160, nine races, home theme, moderate, 12 rooms) 96 of 1440 halls had under three links or were not the biggest room: 43 a huge cave in line (two links) drawn bigger than the hub the rules grew, 23 a `deep_hub` that lost every weighted draw until its stage's budget ran out, 8 a non-huge room drawn bigger, about 24 a hall link dropped by the conflict pass. A rule may be written `first = true` (`ruleset.py`, `rewrite.grow`): each step draws among the stage's `first` rules not yet applied before the rest; both classic_eq `deep_hub` rules and warren's are. `embed.crown_hall` (called from `GraphEngine.generate` after the size draw, raced zones only) gives the huge room with the most links (deep end first) the biggest drawn footprint, swapped so the zone's sizes stay the drawn ones, squares it to its longer side, and keeps every other room to `HALL_LEAD` 0.64 of its floor. Unraced builds grow and draw the same.

   | race | 3+ links, master / after | biggest room | both | fidelity 1-160 |
   |---|---|---|---|---|
   | goblin | 150 / 157 | 160 / 160 | 150 / 157 | .9805 / .9819 |
   | gnoll | 147 / 154 | 158 / 160 | 145 / 154 | .9827 / .9839 |
   | kobold | 147 / 156 | 159 / 160 | 146 / 156 | .9825 / .9840 |
   | troll | 151 / 156 | 160 / 160 | 151 / 156 | .9820 / .9810 |
   | ogre | 151 / 155 | 160 / 160 | 151 / 155 | .9820 / .9796 |
   | froglok | 152 / 159 | 160 / 160 | 152 / 159 | .9743 / .9883 |
   | lizardman | 145 / 160 | 160 / 160 | 145 / 160 | .9900 / .9924 |
   | sarnak | 155 / 160 | 158 / 160 | 153 / 160 | .9783 / .9837 |
   | giant | 154 / 158 | 157 / 160 | 151 / 158 | .9816 / .9866 |

   Both 1344 to 1415 of 1440; every hall plans 3+ links (1440, master 1375); the 25 still short lose one to `_resolve_conflicts` (follow-up 1). The hub (most planned links) is strictly the biggest room in 1435 of 1440. Troll's and ogre's fidelity (-0.0010, -0.0024) are inside the noise band.
3. **The hall can't grow past its race's band top, so it is squared and the others held** (the lead's ruling on the size mix, 2026-12-11: grow the hall rather than hold the others, keeping every race's built-mesh hall over median at or above master). The layout keeps a room to `room_bands(race)` top, where the size mix draws a huge room already: a hall grown past it came out smaller than the rooms it was to lead (troll seed 112: drawn 244 x 259, built 174 x 174), and the hub was strictly the biggest in 1236 of 1440 with every room uncapped. Swept on the built mesh (seeds 1-20, great hall over median room), master / `first` alone / capped 0.64 (`eeeb03a6`) / no cap / squared, cap 0.8 / squared, cap 0.64 (landed):

   | race | master | `first` | 0.64 | no cap | sq 0.8 | sq 0.64 |
   |---|---|---|---|---|---|---|
   | goblin | 4.01 | 4.01 | 3.95 | 4.17 | 3.96 | 3.87 |
   | gnoll | 3.36 | 3.24 | 3.23 | 3.53 | 3.87 | 3.52 |
   | kobold | 3.31 | 3.21 | 3.09 | 3.14 | 3.14 | 2.99 |
   | troll | 2.82 | 2.93 | 2.58 | 3.04 | 3.09 | 2.61 |
   | ogre | 3.98 | 3.88 | 3.59 | 3.78 | 3.93 | 3.91 |
   | froglok | 3.70 | 2.81 | 2.60 | 2.67 | 2.96 | 2.79 |
   | lizardman | 3.32 | 2.47 | 2.47 | 2.47 | 3.58 | 3.68 |
   | sarnak | 3.20 | 3.12 | 3.01 | 3.13 | 3.10 | 2.99 |
   | giant | 2.51 | 2.63 | 2.44 | 2.84 | 2.50 | 2.43 |

   No variant keeps every race at master (follow-up 2); froglok's fall is `first`'s (2.81 with no crown) and its pillared sanctum's. **The lead accepted the landed variant (squared, 0.64) on 2026-12-11**, with the races under master kept as follow-up 3. Squared at 0.64 lifts lizardman over step 412's 2.66 and keeps the hub the biggest (0.8: 1253 of 1440). Its median distance from the centre (over the half diagonal) moves master to after: froglok .21 to .24, lizardman .34 to .27, sarnak .20 to .29, giant .22 to .29, the warren races level (.29-.31).
4. **Owns widened** (task 1): `docs/TOPOLOGY_RULES.md` (the `first` key and the worked example), `generators/topology/embed.py` and `generators/layout_engine.py` (the great hall's size draw), and `generators/room_layouts.py` with `tests/test_room_placement.py` for three walk fixes the new layouts met: a room with no outline reads its Box's walls as walls in `RoomGrid._by_wall` (`c84e064c`, froglok seed 30's room_11: a pillar and a boulder closed a corner the gate found walled off); a dais is walked over only where its top stands half a unit over the outline's highest lift, as the gate reads raised floor (kobold seed 14's room_10: a 3.05 u dais in a room lifted 3.51 u closed a strip by the wall); a floor cut keeps a wall margin of floor at the foot of its steps or ramp clear of every Feature, before and after it (`RoomGrid.keep`; lizardman seed 68's room_8: the dais carved after a sunken floor stood across its steps). The Box reading keeps a floor POI a body's radius off a Box's walls (the unraced temple golden's two treasure POIs 2 u in).
5. **Scenario tests re-pinned and re-planned** (assertions unchanged, each old case shown gone): `test_door_width_ceiling` ladder froglok 65 to 229 (no ladder up a ramp's leg from 65 to 228), `test_outdoor_dungeon_host` early-missed draws giant 20 to 41 (none rejected early from 20 to 40), `test_corridor_clearance` raced clash keeps seed 33 with its new pair room_1-room_4 and room_4-room_6. `test_edits_outdoor::test_a_digging_races_joined_stair_is_dug` re-planned (the lead's ruling): goblin, dramatic, 8 rooms, seed 1 (six rooms, seeds 46-400, and five, 46-297, all plan the rooms again; goblin 4 and 7 rooms, kobold, gnoll, troll and ogre at 4 and 5, seeds 1-100, cut no such stair, a few a level hall). Goldens: `test_topology_levels` ogre (twice: the crown, then the square) and temple; room fixtures: the nine raced recordings and outdoor_cave, then for the square and the cut and dais fixes fortress_goblin_built, war_city_troll, warren_kobold_rough, temple_human_hewn (unraced: the fixes), wizard_lair_gnoll, corrupted_sanctum_sarnak, mine_delve_ogre_rough, sunken_ruin_lizardman, lava_forge_giant_built and outdoor_tomb_goblin; corpus 3.06 MB. The walk fixes (decision 6) moved war_city_troll once more.
6. **Two latent walk-gate seams fixed** (the lead's ruling: walk must hold 540/540; Owns widened to `analyzer/traverse.py` and `generators/outline.py`; `e2288ddc`, `226e765c`). Lizardman seed 67's room_10 put a treasure POI exactly on the shared diagonal of two floor triangles, and `_in_tri_xy_batch`'s fixed 1e-9 barycentric tolerance let both reject it: a floor lookup (`stands_at`, `_in_tri_xy_batch(..., f32=True)`) now takes a slack scaled to float32 vertex precision (`4 * eps32 * magnitude * perimeter / |det|`, never under 1e-9); the face-contact tests keep the fixed 1e-9, which their parity with the scalar `_tri_tri_xy_contact` and `tests/reference_traverse.py` depends on (`test_traverse_batch`). Gnoll seed 73's room_0 had a throat side 0.01-0.02 u off a door's end, past `_weld`'s SNAP, leaving an open seam: `outline._snap_to_doors` puts a throat side within `THROAT_SNAP` (2 SNAP) of a door's end on it. Both have regressions (`test_gate_features`, `test_outline`).

## Follow-ups

1. The 25 halls still short of three links (seeds 1-160) each lose one to `_resolve_conflicts` (troll 22, 85, 87, 118, 119), with [P-5-325](../../OPEN.md#p-5-325) and step 414 ([P-5-344](../../OPEN.md#p-5-344)).
2. The built mesh's great hall over median room falls under master for seven races (table in decision 3, kept as a follow-up by the lead's ruling; froglok 3.70 to 2.79, kobold 3.31 to 2.99, troll 2.82 to 2.61); stock's are 4.1-19.2. The hall can't grow past the race's band top, and a pillared deep end (froglok's inner sanctum) measures smaller on the mesh than the drawn cave it replaced; with [P-5-300](../../OPEN.md#p-5-300) ([P-5-345](../../OPEN.md#p-5-345)).
3. In 5 of 1440 zones the hub is still not strictly the biggest room after tile rounding ([P-5-346](../../OPEN.md#p-5-346)).
