# Archive — S-462 Client proof

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The format gate fails a ZON or TER version, or a DDS pixel format, that no stock RoF2 file uses | c796fe46 |
| 2 | A mine, a city and a fortress with the generator's own doors, exported for the client at corpus seeds | 38963148 |
| 3 | Passed by the owner on the client testing done before this step | — |

## Decisions

1. **Phase 2 is step 462,** opened beside phase 1 because the plan lets it run beside anything. Expected merges: 2.
2. **The three client builds, for [step 461 task 2](../S-461-safety-nets/tasks.md)'s full list,** all `--decor none`, 14 rooms, with no `EQ_PATH` (so the door is ours), other controls at the CLI's defaults and all three seeds equal:
   - `cp_dungeon`: dungeon, `mine_delve`, `--layout classic`, seed 467, exported as `arena`. One ladder, 23 water and 32 lava regions.
   - `cp_city`: city, seed 462, exported as `arena2`.
   - `cp_doors`: dungeon, `fortress`, graph layout, `--locks 2`, seed 462, exported as `brellsarena`. Two doors of our own model.
3. **The dungeon has a ladder on purpose.** It is the only object any of the three places through the ZON, and hidden objects are the fault the client once showed.

## Follow-ups

## Notes

- **What the pass rests on.** The owner counted the client look as passed on the strength of the earlier loads in the RoF2 client (two outdoor dungeons, the ZON version 1 fix), not on loading these three exports. So a city has still not been seen in the client (the generator's own doors were, on 2026-12-12: [step 423's look](../../../P-3-rof2-eqemu/slices/S-423-own-door-model/cards/03-look.md)). The format gate (task 1) holds every export to versions and pixel formats stock uses; the exports stay under `output/client_proof/` for a later load.
