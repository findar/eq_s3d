# Archive — S-457 Drops outside Districts

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Drops outside Districts is step 457**, opened for Priority 1 ([`GOALS.md`](../../../../../GOALS.md#priority-1)): [step 390](../S-390-layout-review/design.md#proposals-ranked)'s proposal 6, after step 456.
2. **A drop needs no way back; a climax must stay reachable from every room** ([step 390 decision 3](../S-390-layout-review/archive.md#decisions), its answer 5): the walk gate's strong-connectivity rule becomes "reached from the entrance, and a climax reachable from every room", one definition shared by the gate and the layout. A drop that keeps a way back is still preferred.
3. **The tag says "may drop"; the build picks the high end** ([design](design.md#the-drop-tag)): the rule graph has no floors, so the direction is settled where `_drop_fit` sees them.

4. **Each base set has its own `drop` chance** (task 1): the sets start from different graphs (fortress's six start links take none), so one chance would drop more of one set's links than another's; `test_theme_grammars` compares only the grammars' `swim` and `hidden` chances.

## Follow-ups

## Notes
