# Archive — S-415 Every hub hall a hub

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The hall's ways drawn first (`first = true`), the most-linked huge room drawn the biggest (`embed.crown_hall`, `HALL_LEAD` 0.64), a Box room's walls read as walls; goldens and room fixtures re-recorded | `eeeb03a6`, `c84e064c`, `35ac577c` |
| 2 | Acceptance file, tests 415.1 and 415.2 | `a4641a3b` |

## Decisions

1. **Every hub hall a hub is step 415** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The hall's ways are drawn first, and the most-linked huge room is drawn the biggest** (task 1, `eeeb03a6`). On master `a1de8594` (seeds 1-160, nine races, home theme, moderate, 12 rooms) 96 of 1440 halls had under three links or were not the biggest room: 43 a huge cave in line (two links) drawn bigger than the hub the rules grew, 23 a `deep_hub` that lost every weighted draw until its stage's budget ran out, 8 a non-huge room drawn bigger, about 24 a hall link dropped by the conflict pass. A rule may be written `first = true` (`ruleset.py`, `rewrite.grow`): each step draws among the stage's `first` rules not yet applied before the rest; both classic_eq `deep_hub` rules and warren's are. `embed.crown_hall` (called from `GraphEngine.generate` after the size draw, raced zones only) gives the huge room with the most links (deep end first) the biggest drawn footprint, swapped so the zone's sizes stay the drawn ones, and keeps every other room to `HALL_LEAD` 0.64 of its floor. `HALL_LEAD` from a sweep, the hub strictly the biggest room after tile rounding: 0.8 1259 of 1440, 0.8 with a side cap 1259, 0.7 with a side cap 1347, 0.64 1429. Unraced builds grow and draw the same.

   | race | 3+ links, master / after | biggest room | both | fidelity 1-160 |
   |---|---|---|---|---|
   | goblin | 150 / 157 | 160 / 160 | 150 / 157 | .9805 / .9815 |
   | gnoll | 147 / 153 | 158 / 160 | 145 / 153 | .9827 / .9859 |
   | kobold | 147 / 156 | 159 / 160 | 146 / 156 | .9825 / .9831 |
   | troll | 151 / 156 | 160 / 160 | 151 / 156 | .9820 / .9824 |
   | ogre | 151 / 156 | 160 / 160 | 151 / 156 | .9820 / .9819 |
   | froglok | 152 / 159 | 160 / 160 | 152 / 159 | .9743 / .9883 |
   | lizardman | 145 / 160 | 160 / 160 | 145 / 160 | .9900 / .9924 |
   | sarnak | 155 / 160 | 158 / 160 | 153 / 160 | .9783 / .9827 |
   | giant | 154 / 159 | 157 / 160 | 151 / 159 | .9816 / .9874 |

   Every hall now plans 3+ links (1440 of 1440, master 1375); the 24 still short lose one to `_resolve_conflicts` (follow-up 1). Ogre's fidelity change (-0.0001) is inside the noise band. Walk and quality 200/200 on seeds 1-20, walk 540/540 on 21-80 (master 540/540).
3. **Owns widened** (task 1): `docs/TOPOLOGY_RULES.md` (the `first` key and the worked example), `generators/topology/embed.py` and `generators/layout_engine.py` (the great hall's size draw), and `generators/room_layouts.py` with `tests/test_room_placement.py` for a walk fix (`c84e064c`): a room with no outline now reads its Box's walls as walls in `RoomGrid._by_wall`. Froglok seed 30's new graph put a pillar 3.9 u and a boulder 4.2 u off room_11's walls, closing a corner the placer's reading joined to the room and the gate found walled off (walk 539/540 before the fix). The same reading keeps a floor POI a body's radius off a Box's walls, which moved the unraced temple golden's two treasure POIs 2 u.
4. **Three scenario tests re-pinned, one kept with new rooms** (`35ac577c`; assertions unchanged, each old seed shown to have lost its case): `test_door_width_ceiling` ladder froglok 65 to 229 (no ladder up a ramp's leg from 65 to 228), `test_outdoor_dungeon_host` early-missed draws giant 20 to 41 (none rejected early from 20 to 40), `test_corridor_clearance` raced clash keeps seed 33 with its new pair room_1-room_4 and room_4-room_6 (with S-413's moves off, the pass drops room_1-room_4). Goldens: `test_topology_levels` ogre and temple; room fixtures: the nine raced recordings that grow the hub rules and outdoor_cave, corpus 2.91 MB.

## Follow-ups

1. The 24 halls still short of three links (seeds 1-160) each lose one to `_resolve_conflicts` (troll 22, 85, 87, 118, 119), with [P-5-325](../../OPEN.md#p-5-325) and step 414.
2. `test_edits_outdoor::test_a_digging_races_joined_stair_is_dug` fails and is not re-pinned: its case (goblin, outdoor dungeon, 6 rooms, dramatic: "more loops" fits no loop, so a hall is cut as a dug stair) is gone. With `deep_hub` drawn first every 6-room warren's den has a third way, and a looped replan always fits a loop: seeds 46 to 400 all plan the rooms again (master: 36, 43 and 46 cut such a stair). Waiting on a lead ruling (another plan for the test, such as another room count; 5 rooms found none from 46 to 297).
3. The size mix over seeds 1-160 (the biggest room over the median room, spec, median over seeds): troll 4.95 to 4.36 (`crown_hall`: a hub on a stair rounds its tiles to the nearest, so the biggest room's mean floor 35675 to 33756 u²) and lizardman 4.63 to 3.99 (`first`: the median room a tile bigger, 4738 to 5132 u²); the rest level. Stock's are 15.5 and 19.2, so both move away from it; with [P-5-300](../../OPEN.md#p-5-300). The built mesh's (seeds 1-20) moved more: froglok 3.70 to 2.60, lizardman 3.32 to 2.47, troll 2.82 to 2.58. The swap also moves the hall: its median distance from the zone's centre (over the zone's half-size) went from 0.20-0.22 to 0.27-0.28 for sarnak, giant and froglok.
4. In 11 of 1440 zones the hub is still not strictly the biggest room after tile rounding: six where warren's huge stair hub has four links and is rounded down on its stair (goblin, gnoll, kobold, troll and ogre seed 38, kobold 127), five where the deep end ties another room (goblin 96, gnoll 36 and 96, kobold 32 and 130).
