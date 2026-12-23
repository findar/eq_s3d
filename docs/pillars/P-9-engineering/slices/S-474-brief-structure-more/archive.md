# Archive — S-474 Structure for vaults, cobbles and irregular paving

## What landed

| Task | Commit | What |
|---|---|---|
| 1 | `b81f3ca5` | `generators/textures/structure.py` gives a structure for a barrel or corbelled vault, cobbles and setts, paving of irregular stones, and floor boards; the format document says how `dx` and `dy` read for a slanted or irregular piece |

One merge into master: `01d00e2a`. Batch over `d69a8b60`: gate 887 passed, 10 xfailed; full 8289 passed, 5 failed, 11 skipped, 18 xfailed; the 5 passed when rerun alone.

## Decisions

- **A slanted piece's offsets run along its own sides** (task 1): a herringbone brick's `dx` is along its length, `dy` across it, so a tool can carry a grain or a cut along the brick whatever way it lies.
- **An irregular stone is the placeholder's own** (task 1): its cells are drawn from the recipe's seed, first from a new generator, as the painter draws them. Its `dx` and `dy` run from the corner of the box round it, worked out across the tile's edge.
- **Floor boards joined the step** (task 1): the `planks` family lays pieces by a rule too. A board's edge is the middle of the seam the painter draws under its top line.
- **No pieces, no structure** (task 1): cave rock and ice are one surface, for an art tool to paint whole; a ribbed or coffered vault, trims and bones are mouldings and shapes.

## Follow-ups

## Notes

- Over the 12 dungeon themes and no theme (2 seeds), 45 of 92 slots have a structure, up from 42: only the three vaults are new there. Cobbles, irregular paving and floor boards are in no dungeon theme; a test covers each.
- The quick tier could not run beside another session's full run: it died at collection, out of memory. It ran once that run ended.
- `equiv.py check --fast` warned on speed (63% slower) with other sessions running; the cases were the same.
