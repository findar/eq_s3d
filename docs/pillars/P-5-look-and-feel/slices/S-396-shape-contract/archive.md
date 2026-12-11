# Archive — S-396 Shape contract

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `outline_contract.check`: one contract for a room's Outline (gate, doors, lip, sliver, narrow, fill, and five slot rules) over the gate's and outline's own checks; a property test over today's five shapes in all three complexes, today's breaches pinned as strict xfails | `9c438fe0`, `a16a00c1` |

## Decisions

1. **Shape contract is step 396** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **The contract's numbers** (task 1): `narrow` and the slot clearances take the corridor's width (3 H) plus 1 H (`outline_contract.CLEAR_H`), so the rule scales with the race; `slot_ring` opens by a body (`LINK_MIN`, 4 u). Slots are drawn 1.5 to 4 H a side with the corridor's width plus 1 H of Box round them, so a breach is the shape's, not a placer's. A Bridge's ceiling slot runs wall to wall by design and is not a slot here.
3. **Slots joined the contract** (the lead, from the user, during task 1: "in some cases a connection might be directly above or below a shape... via a pit or well"): `slot_floor`, `slot_clear`, `slot_ring`, `slot_neck`, and `slot_pair` (`check_pair`) where a pair is built. No floor-and-ceiling slot pair is built today (pits, wells, shafts and ladders cut no Outline slot), so the test builds its own pair.
4. **The property test fails on a rule never seen failing and xfails on known ones** (`KNOWN`, by rule); each family seen (a rule in a complex) is a strict-xfail pin, so a fix turns its pin green.

## Follow-ups

1. **Lips beside doors remain** (`lip`, all three complexes: 16 of 2000 draws, runs 3.5 to 4.2 u in the 0.4-2.6 u band within 22 u of a door): `_door_steps` reads the wander's points only; a lip the Cells or the facet cut draw stays. Pins `lip-voronoi`, `lip-grid`, `lip-facet`.
2. **Floor narrower than the corridor plus 1 H at a door** (`narrow`, voronoi and grid: 7 of 2000 draws, a door near a corner or two doors close on one side): the collar (6 u) and Throat (3 H) meet the door, but the floor beside them stays under 4 H. Pins `narrow-voronoi`, `narrow-grid`.
3. **A rough room's wander takes its floor under `FILL_FLOOR`** (`fill`, voronoi: 2 of 2000, 0.631 and 0.640): `draw_outline` keeps the floor over the fill asked less `WANDER_TAKE` (0.12), not over 0.65. Pin `fill-voronoi`.
4. **A wall comes within 1 H of a slot** (`slot_clear`, all three complexes: 20 of 2000, 1.0 to 19.7 u off): growth takes a slot as a forced rect but keeps no clearance round it, and a corner cut or notch lands beside it. Pins `slot_clear-voronoi`, `slot_clear-grid`, `slot_clear-facet`.
5. **A slot in the room's neck splits its floor** (`slot_neck`, all three complexes: 12 of 2000; `slot_ring`, grid: 1 of 4000 grid draws, where even a body can't pass round it): the shape grows round the slot's Throat, not round the slot. Stage C's templates should place slots where the floor holds. Pins `slot_neck-voronoi`, `slot_neck-grid`, `slot_neck-facet`, `slot_ring-grid`.
6. **A dead-end finger of floor beside a door and a slot** (`sliver`, voronoi: found by the property test in the lead's run at the step 393 merge, 2026-12-10; a 21 u body's blob with doors N, S and W and a slot in a corner leaves a 4.8 u² finger no body fits, besides `narrow`, `slot_clear` and `slot_neck`); cause not yet traced. Pin `sliver-voronoi`.
