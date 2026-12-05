# Archive — S-242 Ladder model

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Ladder model is step 242** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **One model per length and slab, named as stock's** (task 1): `obj_ladder_<race>_<length in tenths>[_bare].mod`,
   ZON name upper case (`OBJ_LADDER_HUMAN_0201.MOD`, as freeportsewers' `OBJ_LADDER_D.MOD`), instance `<stem><nn>`.
   A length is its own model, not a scale (scale would widen the rungs); the top stands 0.1 u over the upper floor.
3. **The lean is the ZON roll** (task 1): `ladder.lean_angles` tilts the top toward the model's back about its own X,
   as `analyzer.footprints._rotation` reads (yaw, pitch, roll); only one stock `.eqg` ladder has a binary-ZON tilt
   (a flip), so the client's axis is unconfirmed until the in-client look (242.4).
4. **The test zone is a standalone takeover** (task 1): `scripts/ladder_test_zone.py` writes `<short>.eqg` straight
   (room mesh by hand, no pipeline), through `check_eqg` with the short name, then `sqlexport.export_sql` for a
   gateless dungeon; only under `output/ladder_test/<short>/`.

## Follow-ups

- If the lean reads sideways in the client (242.4), swap the tilt field in `ladder.lean_angles` and re-check
  `analyzer.footprints._rotation` against stock tilts.
- The ladder's wood is the Site timber texture; a generated zone's ladder should take the zone's own wood or metal
  recipe when the layout places ladders ([P-2-100](../../OPEN.md#p-2-100)).
