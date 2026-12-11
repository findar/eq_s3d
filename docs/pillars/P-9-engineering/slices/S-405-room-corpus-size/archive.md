# Archive — S-405 Room corpus size

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Height grids written as steps in hundredths, a row a string (`VERSION` 2): the room corpus 4.99 to 2.80 MB, every grid read back the same | `84662b07`, `ab3f842f` |

## Decisions

1. **Room corpus size is step 405** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **Height grids are steps in hundredths** (task 1, `84662b07`): a row is one string, each cell its step from the cell above when that has floor, else from its left, else whole; `_` no floor, `v*n` a run. `VERSION` 2; `cuts/` and `odd/` rewritten from their v1 files, not re-recorded.

## Follow-ups

- [P-9-89](../../OPEN.md#p-9-89): The rest of the corpus is now most of it (2.08 MB): the walls (0.74 MB raw) and the Spine and reached masks (0.65 and 0.26 MB as `#`/`.` strings) would shrink the same way (run-length mask rows) if the budget tightens again.
