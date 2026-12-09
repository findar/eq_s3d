# Archive — S-330 Gate residuals

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A lava pool keeps every Outline throat joined to its Core (mine_delve seed 30: first try 39/40 to 40/40); P-5-168 rechecked, already closed by step 311's lava corner fix | `6fd58f8b` |

## Decisions

1. **Gate residuals is step 330** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Every pool holds the Outline's throats** (task 1, `semantics.place_lava`): a lava pool or fissure now keeps each throat joined to its Core as a water pool has since step 318; an L's inner throat holds no door, so the doors' test alone let mine_delve 30's lava cover it. P-5-168 needed no change: closed by the lava corner fix `e7dfc906` (fails at `b818f5e5`, passes there and on master).

## Follow-ups
