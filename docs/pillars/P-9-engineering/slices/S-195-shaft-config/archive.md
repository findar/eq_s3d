# Archive — S-195 Shaft config

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The shaft sweep's pieces are five seeds of a config (32 pieces for 8): the file alone with `-n auto` 101 to 60 s, the same assertions | `d2c07459` |

## Decisions

1. **Shaft config is step 195** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The shaft sweep's pieces are five seeds of a config, for every config** (task 1). No seed
   of `outdoor_dungeon-30-0` is an outlier (2.2-9.9 s, 86 s for its 20 seeds on one worker),
   and `outdoor_dungeon-30-2` takes the same (85 s), so splitting only the one config would
   have moved the floor to its twin: every config splits alike (8 pieces become 32), a
   widening of the card's "that config's builds only" inside the same file. Same keys, same
   assertions. File alone, `-n auto`, three runs: 101.1 / 102.3 / 100.5 s -> 58.6 / 60.6 /
   60.5 s; the floor is now the summary (51-53 s), reading the last seeds as pieces finish.

## Follow-ups
- **An outdoor dungeon of 30 rooms re-lays its dungeon several times per seed** (task 1,
  cause in `generators/`): `outdoor_dungeon.plan_dungeon` (`plan_at`, `toward`) ran
  `layout_in_envelope` 16 times for 3 seeds (29 `_generate_once`), and each lay-out spends
  most of its time in `layout._plan_shape` -> `geometry.stair_layout` / `_layout_spiral`
  (16 of 43 s) and `topology.embed.start_positions` (11 s). About 4.3 s a seed against a
  dungeon's 1.7 s. Not changed here.
