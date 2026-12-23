# Archive — S-407 Dais size

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Full-size daises against the room's wall: Lay a dais against the room's own wall, full size; Re-record goldens and room fixtures for full-size daises; A dais yields to a floor cut and a basin; Batch 5cfe2e0a gate and full green | `e3e42bfe`, `565f4863`, `e3a476df`, `3758e2c2` |
| 2 | Acceptance section: Step 407 dais size | `cfcd693b` |
| 3 | The look: retired 2026-12-23: its tests prove it | — |

## Decisions

1. **Dais size is step 407**. Opened from open items whose files no step in flight owns.
2. **A dais asks a quarter of the room's floor, not its Box, laid against the floor's own edge** (task 1, `e3e42bfe`): `_dais_spots` finds boxes for the dais and its steps on clear cells whose back edge meets the floor edge (`DAIS_BACKED` 0: a curved wall meets it at its corners), nearest the wall first; size comes before side (each scale tries every side, far from the doors first), so a dais may now take a nearer wall at full size rather than the farthest one shrunk. Runs of 0.6, 0.8 and 0.45 of the floor's extent and a square one, all spots together. Task 1's Owns widened to `tests/test_covered_floors.py` (`565f4863`): its closed-floor check counted a dais's top and treads as room floor.
3. **A dais yields to a floor cut and a basin** (the lead's ruling, 2026-12-10: "A cut or a basin is planned for the room's design; the dais is filler"): `place` carves the room's cuts before its first dais line, so the dais keeps off the cut's floor; a basin set square in a built room (`basin_axes`, from the pools `semantics.pool_outline` reads square) passes its middle to `_dais`, which keeps off the basin's axes or stands centred on the one running to its wall (`_on_axes`); the basin's own box was already taken (`lava_slots`). Every side is tried at full size first, then smaller, then none. Owns widened to `place`, `place_features` and the new `basin_axes` in `generators/room_layouts.py`. tomb seed 8 room_4: dais 0.07 of its box on the west wall, sunken floor 0.20; temple seed 7 room_4: dais on the south wall (0.08), lined up with the basin.
4. **The decorated outdoor dungeon re-pinned from seed 4 to 9** (the lead's ruling): seed 4's room_4 now stands a full-size dais (x -125 to -79, y 55 to 122, against the north floor edge at y 131) in front of the west wall where seed 4 hung its banner at (-131.7, 96.2), 6.6 u off the dais's west edge with the floor's edge at x -137; the build hangs none. Seeds 5, 7 and 8 hang none; seed 6 hangs one but sinks a hay prop (Follow-ups); seed 9 hangs two. The banner check is unchanged.

## Follow-ups

- [P-5-312](../../OPEN.md#p-5-312): **Rough daises stay small** (median 0.16 of the floor, 7 of 35 at 0.2 or more): a rough room's wandering walls hold no full-size box a wall's margin (1 H) in; a dais laid flush to its wall, or a footprint that follows the wall, would keep more.
- [P-5-313](../../OPEN.md#p-5-313): **Low rooms lose their dais against a wall**: `_local_drop` and `_local_lift` read 16 u round the box, so a dais by a wall reads the wall's own ceiling fall; in 15-18 u rooms most wall spots fail step 397's headroom.
- [P-5-314](../../OPEN.md#p-5-314): **The room survey reads less than a dais covers** (hewn: median 0.10 raised in dais rooms against a 0.19 footprint; a few daises read 0).
- [P-5-315](../../OPEN.md#p-5-315): **Built daises near stock's raised ceiling**: f9 plain built raised 0.13 -> 0.19, over the band's 0.17 top, inside its 0.06 tolerance (the lead, 2026-12-10: fine as is).
- [P-5-316](../../OPEN.md#p-5-316): **The outdoor dungeon at seed 6 sinks a hay prop** (`GKHAY402`): its bottom 0.012 u under the lowest ground under it, past `test_floor_props_stand_on_the_floor_under_them`'s 0.01 u; not a dais (the prop stands on outdoor ground, z -6.26), found while re-pinning.
