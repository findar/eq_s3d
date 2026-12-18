# Archive — S-456 Districts that keep their loops

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Districts that keep their loops is step 456**, opened for Priority 1 ([`GOALS.md`](../../../../../GOALS.md#priority-1)): [step 390](../S-390-layout-review/design.md#proposals-ranked)'s proposal 4, after step 455's grammars. The owner chose that the relationship shapes the graph ([step 390 decision 3](../S-390-layout-review/archive.md#decisions)).
2. **The cut keeps loops before it balances sizes** ([design](design.md#the-cut-that-keeps-loops)): a cut is scored by the links it drops first, so a cut at a bridge wins. The size floor stays.
3. **The drop into an abandoned District is left to proposal 6** (drops): the Threshold is a District's only way in, so a one-way drop there would strand the player unless a way back is laid, which is that step's work.

4. **The cut is optimal over whole cuts, and the 0.85 share is held against what a cut can keep** (task 1, `a13574fe`): each candidate is scored by the fewest links any whole cut through it drops, so a three-way cut keeps the most loops any cut meeting the floor can. At 16 rooms the floor itself drops most loops (any connected three-way partition keeps 11 of 40 tomb-16 loops), so the share is measured against the loops a cut can keep.

## Follow-ups

## Notes
