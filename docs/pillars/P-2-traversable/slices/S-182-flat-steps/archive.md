# Archive — S-182 Flat steps

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `stair_survey.stairs` drops steps that don't rise and stops its chain walk on a cycle: thenest finishes (2 stairs), the other 47 zones unchanged | `700c606f` |

## Decisions

1. **Flat steps is step 182** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **`stair_survey.stairs` drops a step whose upper tread isn't above its lower one** (task 1), as `stair_well_survey.stair_chains` already did, and its chain walk stops on a tread already in the chain. thenest now finishes (2 stairs; master: MemoryError under a 3 GB cap); the 42 default and 5 `--eqg` default zones find the same stairs (rise, risers, shape) before and after.

## Follow-ups
