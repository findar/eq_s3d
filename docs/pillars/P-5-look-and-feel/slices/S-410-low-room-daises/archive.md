# Archive — S-410 Low room daises

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A dais reads its head room over itself and a player's reach, as the mesh draws it (`_over` in `room_layouts._dais`; `_local_drop` gone): low rooms keeping a dais, seeds 1-20, rough .35 to .65, hewn .77 to .88, built .92 | `440fd44b` |
| 2 | Acceptance (its look passed 2026-12-11; its comments filed as P-5-338 to P-5-340) | `2df7bcd5` |

## Decisions

1. **Low room daises is step 410**. Opened from open items whose files no step in flight owns.
2. **A dais reads its head room over itself and a player's reach, exactly as the mesh draws it** (task 1, `440fd44b`): `_over` clips each fan triangle of the Outline to the dais's box grown by `BODY_RADIUS` (2 u) and takes the most lift and the most drop there; `_dais` uses it, `_local_drop` is gone, `_local_lift` (16 u of vertices) still sets a solid's top. A tall room's dais top falls a little too (its lift read over the dais, not round it). Low rooms keeping a dais, seeds 1-20: rough 0.35 -> 0.65, hewn 0.77 -> 0.88, built 0.92 (taller 0.90-0.93); least head room over a dais 1.45 H -> 1.50 H.

## Follow-ups

- **Low rough rooms still lose a dais more often than tall ones** (seeds 1-20: 17/26 low against 26/29 taller): in 7 of the 9 still dropped, the floor's rise plus the ceiling's fall over every wall spot itself is more than 0.5 H (3 u, `DAIS_LOW_H`), so no spot keeps 1.5 H over even the lowest dais; in the other 2 no spot with head room also keeps the way through clear. Closing it means less relief where a low rough room's dais would stand (`outline.add_relief`), not a looser check ([P-5-317](../../OPEN.md#p-5-317)).
