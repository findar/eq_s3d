# Archive — S-369 Entry turns

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The entryway is drawn as a Z, an L, straight, a U or winding, at stock's spread, with drawn legs; a corner under 85 degrees is cut across (`CorridorSpec.turns`, `routing.entryway_line`); as many builds get an entryway as before | `82d81f8f`, `25671c80`, `7db6b93d`, `6b18d754` |
| 2 | Acceptance: step 369's looks (the section left the look list on 2026-12-23) | `7253c4cc` |
| 3 | The looks: 369.2 and 369.3 passed 2026-12-17; 369.1's crooked L is [P-7-182](../../OPEN.md#p-7-182); 369.4 passed 2026-12-23 on the owner's word that the export works in the client; not walked check by check | — |

## Decisions

1. **Entry turns is step 369**. Opened from open items whose files no step in flight owns.
2. **The shapes and bends (task 1).** The entryway's shape is drawn at stock's 60-degree weights (Z 8, L 11, straight 9, U 1, winding 5), then every shape's plan from the same salted `:entry` rng: a straight one 9 to 33 H long, the rest 20 to 45 H; a Z's first stub 0.3 to 0.75 of the stubs; a U's leg across 0.1 to 0.25 of it (two widths and 1 u at least) and its leg out 0.35 to 0.65 of the rest; a winding one's four legs 0.15 to 0.35 each, its turns never all one way. Each corner draws a bend at stock's L and Z turns (p10/p50/p90 56/80/90 deg; one of a winding one's 45 to 60): under 85 deg the corner is cut across, turning by the angle at one end of the cut and the rest (under 45) at the other, the sharp end drawn. Fallbacks: the mirror, the slide, then the other shapes by weight, then shorter.
3. **Owns widened (task 1)** to `generators/zone_spec.py` for `CorridorSpec.turns`: each corner as an offset from the `from` point (so a resize moving the passage whole keeps it) plus its cut back and on. The routes stay square legs through the corners (`corridor_route`), so every reader of legs (the end wall, the zone line, the fit, a rough corridor's winding) is unchanged; a cut entryway is built along `routing.entryway_line` through `built_line` and `angled`. A rough (cave) entryway the walls wind keeps their line through its corners, so its bends are the tunnel's, not the drawn cut.
4. **No fewer entryways (task 1).** The fit's self-clearance skips two legs one leg apart that run the same way (a Z's stubs part at once), and after every drawn try it tries all again plain (a Z's stubs even, every bend square, as step 346 drew them): without that, plain built seed 326915759 (seed 29) had none. Over plain 1-40, raced 2001-2010 and cave 1-40 the entryways are 40, 10 and 34, as before.
5. **Tests touched beyond Owns (task 1):** the goldens the new entryways move (test_layout_engine, test_topology_levels, test_material_names, test_walls_mixed, test_decor_builds' TOMB; each spec differs from the base in `corridors/entry`, `safe_point` and `layout.entryway` alone), the room corpus's 13 dungeon recordings (the `entry` context alone), and test_winding_readers' map test, which now expects a cut entryway's line as the map draws it.

## Follow-ups

1. A rough (cave) entryway the walls wind keeps their wound line through its corners, so its bends are the tunnel's, not the drawn cut (decision 3). Wind the drawn line instead if caves' entryways read too alike ([P-7-165](../../OPEN.md#p-7-165)).
2. Stock's straight passages often kink gently (Befallen +34, Frozen Shadow -24, Txevu -34 deg); ours run dead straight. A kink would leave the dead end off the wall's axis, which the end wall and zone line assume ([P-7-166](../../OPEN.md#p-7-166)).
3. The edit tools' room footprints (`generators/edits.py`, the footprint list near `_median`) read a corridor's legs and `path`, not a cut entryway's line; and a resize slide that moves the entryway's far end on top of its whole move (`resize.py`, `far_off`) would leave its dead end off its last corner. Check both with cut entryways ([P-6-46](../../../P-6-iterative-feedback/OPEN.md#p-6-46)).
4. Stock passages sometimes climb, have a door, or are taller (step 346 follow-ups 3 to 5); unchanged here ([P-7-144](../../OPEN.md#p-7-144), [P-7-145](../../OPEN.md#p-7-145), [P-7-146](../../OPEN.md#p-7-146)).
