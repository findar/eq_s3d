# Archive — S-462 Client proof

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Phase 2 is step 462,** opened beside phase 1 because the plan lets it run beside anything. Expected merges: 2.
2. **The three client builds, for [step 461 task 2](../S-461-safety-nets/tasks.md)'s full list,** all `--decor none`, 14 rooms, with no `EQ_PATH` (so the door is ours), other controls at the CLI's defaults and all three seeds equal:
   - `cp_dungeon`: dungeon, `mine_delve`, `--layout classic`, seed 467, exported as `arena`. One ladder, 23 water and 32 lava regions.
   - `cp_city`: city, seed 462, exported as `arena2`.
   - `cp_doors`: dungeon, `fortress`, graph layout, `--locks 2`, seed 462, exported as `brellsarena`. Two doors of our own model.
3. **The dungeon has a ladder on purpose.** It is the only object any of the three places through the ZON, and hidden objects are the fault the client once showed.

## Follow-ups

## Notes
