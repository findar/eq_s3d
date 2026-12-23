# Archive — S-411 Great hall as a hub

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A hub rule for the great hall: Grow a raced zone's great hall as a hub; A door end keeps its place in the weld; A Throat's corner keeps its place in the weld; a leg ladder's door stays plain; Pin the Throat-corner weld and the leg ladder's plain door; Re-record goldens and room fixtures for the hub hall; Re-pin three scenario tests whose old seed lost its case; A room's grid takes the doors its Features were placed round; Batch d8dbd0e6 gate and full green | `7bcd7c11`, `fe6a5633`, `e7c20163`, `aa0325a4`, `b4f29d6e`, `e01f7092`, `1023886a`, `43da547d` |
| 2 | Acceptance section: Acceptance draft for the hub hall (lizardman 6, ogre 8); Decisions, follow-ups and the re-picked acceptance seeds | `d14341c9`, `41cfbe14` |
| 3 | The look: dropped 2026-12-21: replaced by step 415 | — |

## Decisions

1. **Great hall as a hub is step 411**. Opened from open items whose files no step in flight owns.
2. **The great hall grows as a hub through raced rules only** (task 1, `7bcd7c11`). classic_eq: `deep_hub` and `deep_hub_large` give the deep end a side room (small lair or large chamber, weighted alike so the size mix holds) and an Area that later stages grow; `cave_hub` turns a huge in-line cave into a huge hub with an Area off it (the kind change stops it matching again); `great_hall` gains an Area off the hall. warren: `deep_hub` (`once = true`, one Area off the den) and `cave_hub`. Every one has `when = { race = [the nine races with a size mix] }`, filtered before any draw, so unraced builds grow the same graphs. Engine: a match node may name a `size`, and a rule may be `once` ([`docs/TOPOLOGY_RULES.md`](../../../../TOPOLOGY_RULES.md)). Halls with 3+ links, seeds 1-80, master to after: goblin 35 to 73, gnoll 35 to 70, kobold 38 to 71, troll 37 to 75, ogre 42 to 74, froglok 28 to 74, lizardman 8 to 71, sarnak 24 to 76, giant 25 to 76; the hall's median distance from the centre 0.40-0.57 to 0.24-0.35 of the half diagonal.
3. **Link fidelity is judged on seeds 1-160 pooled, at weights 30** (lead ruling; weight 20 not adopted). Master's 20-seed blocks swing about 0.01 per race, so about 0.0035 at 160 seeds; froglok's 1-80 fall (.965 to .955) reverses on 81-160 (.958 to .970). Master to after:

   | race | 1-80 | 81-160 | 1-160 |
   |---|---|---|---|
   | goblin | .941 / .941 | .941 / .936 | .9410 / .9385 |
   | gnoll | .945 / .952 | .955 / .952 | .9499 / .9520 |
   | kobold | .950 / .961 | .954 / .960 | .9517 / .9606 |
   | troll | .965 / .969 | .972 / .969 | .9685 / .9689 |
   | ogre | .966 / .973 | .967 / .971 | .9666 / .9721 |
   | froglok | .965 / .955 | .958 / .970 | .9617 / .9623 |
   | lizardman | .967 / .991 | .977 / .982 | .9719 / .9869 |
   | sarnak | .968 / .971 | .962 / .983 | .9650 / .9774 |
   | giant | .952 / .968 | .959 / .972 | .9557 / .9701 |

   Goblin's 1-160 change (.9410 to .9385) is inside that band; on 1-80 it is level in raw counts too (1000 of 1065 planned links kept on master, 1005 of 1070 after, 65 lost each). A weight sweep for classic_eq (`deep_hub` 12, 16, 20, 30: froglok .962, .964, .971, .955 on 1-80) is not monotonic, so no weight was picked from it.
4. **Owns widened for the walk fixes** (lead rulings 2 and 3): `generators/outline.py` and `tests/test_outline.py` for the weld (`fe6a5633`: a door's ends keep their place, warren seed 6's open seam; `e7c20163`: so do the Core's and Throats' corners, kobold seed 44's "wall across throat"), `generators/geometry.py` and `tests/test_door_width_ceiling.py` for `_plain_door` (`e7c20163`: a ladder up a ramp's leg keeps a plain passage's door, since the Outline is drawn round its flare before the ladders are chosen; froglok seed 65 and master's froglok 72). Walk and quality 200/200 on seeds 1-20; walk 540/540 on 21-80 (master 539/540).
5. **Dead ends and the size mix accepted** (lead ruling): warren's dead-end share 0.171 to 0.203 (5-30 rooms), classic_eq's held; the topology's mix within about 0.03; the built mesh's mix moves (follow-up 1).
6. **Three scenario tests re-pinned, the lead's allowed exception** (`e01f7092`): each old seed is shown to have lost its case and the new one is the first after it that builds it, assertions unchanged. `test_intrusion` breach across Levels 2023 to 2024, `test_edits_outdoor` dug joined stair goblin 36 to 43, `test_outdoor_dungeon_host` early-missed draws giant 2 to 20.
7. **Corpus and room contexts** (lead ruling, Owns widened to `scripts/record_rooms.py` and `generators/room_context.py`; `1023886a`): `wizard_lair_gnoll` records seed 107 and `sunken_ruin_lizardman` 110 (106 drew no laboratory and 109 no sump after the hub rules), corpus 2.93 MB. `contexts()` builds its room grid from `room_doors`, the doors the Features were placed round (a raced door cut its race's width), so its Spine is the layout's: from the mesh's narrower cuts, mine_delve_ogre_rough room_2's Spine ran 10 cells into a pit placed clear of it.

## Follow-ups

1. The built-mesh size mix moved away from stock for giant (2.44 to 2.07, stock 4.1) and froglok (2.98 to 2.39, stock 7.7), seeds 1-20; with [P-5-300](../../OPEN.md#p-5-300).
2. In about one zone in ten the great hall still has one or two links (the rule found no room to grow), or another huge room is drawn bigger than the hub ([P-5-324](../../OPEN.md#p-5-324)).
3. Corridors round a great hall in the middle conflict: the conflict pass (`_resolve_conflicts`) dropped 9 links on master and 23 after in froglok seeds 21-60, at one or two hops from the hall, none crossing a hall spoke. An embed item (`generators/topology/embed.py`, `generators/layout.py`) ([P-5-325](../../OPEN.md#p-5-325)).
