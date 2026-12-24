# Archive — S-242 Ladder model

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A generated ladder model (`generators/ladder.py`: one model per length and slab, named as stock's, leaning by the ZON roll) and a standalone test zone of eleven ladders (`scripts/ladder_test_zone.py`) | `3835dd88` |
| 2 | Acceptance: step 242's looks (the section left the look list on 2026-12-23) | `3aeaaf9f` |
| 3 | The looks: 242.1 to 242.4 passed 2026-12-23 on the owner's word that the export works in the client; not walked check by check | — |

## Decisions

1. **Ladder model is step 242**. Opened from open items whose files no step in flight owns.

2. **One model per length and slab, named as stock's** (task 1): `obj_ladder_<race>_<length in tenths>[_bare].mod`,
   ZON name upper case (`OBJ_LADDER_HUMAN_0201.MOD`, as freeportsewers' `OBJ_LADDER_D.MOD`), instance `<stem><nn>`.
   A length is its own model, not a scale (scale would widen the rungs); the top stands 0.1 u over the upper floor.
3. **The lean is the ZON roll** (task 1): `ladder.lean_angles` tilts the top toward the model's back about its own X,
   as `analyzer.footprints._rotation` reads (yaw, pitch, roll); only one stock `.eqg` ladder has a binary-ZON tilt
   (a flip), so the client's axis is unconfirmed until the in-client look (242.4).
4. **The test zone is a standalone takeover** (task 1): `scripts/ladder_test_zone.py` writes `<short>.eqg` straight
   (room mesh by hand, no pipeline), through `check_eqg` with the short name, then `sqlexport.export_sql` for a
   gateless dungeon; only under `output/ladder_test/<short>/`.
5. **The model stays as built** (task 3, 2026-12-23). The ladders' look in the client passed on the owner's word that the export works in the client. The eleven ladders were not climbed one by one, so the look's questions (is the slab needed, how far over the ledge a climb ends, does the lean read the right way) have no recorded answer; nothing was reported wrong, so the slab, the 0.1 u top and the tilt field are unchanged.

## Follow-ups

- If the lean reads sideways in the client (242.4), swap the tilt field in `ladder.lean_angles` and re-check
  `analyzer.footprints._rotation` against stock tilts ([P-2-103](../../OPEN.md#p-2-103), closed: decision 5).
- The ladder's wood is the Site timber texture; a generated zone's ladder should take the zone's own wood or metal
  recipe when the layout places ladders ([P-2-100](../../OPEN.md#p-2-100)) ([P-2-104](../../OPEN.md#p-2-104), fixed by step 302).
