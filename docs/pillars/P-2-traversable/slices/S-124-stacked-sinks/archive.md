# Archive — S-124 Stacked sinks

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Stacked floors fold back off the Level band's edge and stair rooms keep their sink (graph builds 92 to 181 of 280 kept; classic unchanged); 8 room recordings recaptured | `e3e1898a`, `a352690a` |
| 2 | P-2-4's three gate residuals pass on master, each pinned by a test | `981f9568` |

## Decisions

1. **Stacked sinks is step 124** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **Stacked floors fold, stair rooms take their bias** (task 1). `_assign_stacked_elevation`'s unbiased walk folds back into the Level band at its edges instead of clamping onto them (a 20-80 u rise overshoots the 28 u band), and a room reached up or down a stair takes its sink/raise, unless a relation inside its own Level ties its floor. The rng draws are unchanged; classic builds don't move. Measure (step 116's, 14 rooms): graph moderate 64/144 to 91/144, graph dramatic 28/136 to 90/136, classic 93/143 and 68/143 unchanged.
3. **The outdoor stairwell pin for seed 481985981 stays at 4 layouts** (task 1): this branch alone laid it out in 6 (master's median at moderate 19 rooms over seeds 1-20 was 5, 284 layouts on master and 285 after); step 118's `align_to_grid` fix lays it out in 2 on the merged batch, so the lead kept the limit at 4 (`9ebd3f30`).
4. **P-2-4's residuals were fixed by later work** (task 2): all three pass the gate and format check on master `390275f7` at Decor normal; no code change, a slow regression test per seed (`tests/test_gate_residuals.py`).

## Follow-ups

- A stacked room tied by an in-Level relation and reached over a stair still drops its sink (task 1 keeps its floor as built); 'level' partners could take the bias together.
