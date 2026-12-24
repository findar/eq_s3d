# Archive — S-480 Structure for bone walls and two trims

## What landed

| Task | Commit | What |
|---|---|---|
| 1 | `67082f3d` | The bones and trim painters' shape code is in functions of its own (`bones_wall`, `knuckle_heads`, the `SILL` and `KNUCKLES` rows). A `Move:`: 564 pictures hash the same before and after |
| 2 | `5f839e63` | `generators/textures/structure.py` gives a structure for a wall of bones (stacked, set in mortar, a wall of skulls), a brick sill and a knuckle cornice, with `relief`, `kind` and `hole`; the format document names them. A `Move:`: no build changed |

## Decisions

- **Relief, for two families only** (task 2, the lead's ruling): this amends [step 479](../S-479-brief-structure-mouldings/archive.md)'s "where, not how high". A rib is a line with a width; a wall of bones and a trim are their shapes and no more, so their files give the placeholder's own height. It is a guide, not a demand: light, material and colour stay the art tool's. No other family gets relief without a new ruling.
- **`kind` and `hole` in a trim's file too** (task 2, the lead's ruling): a knuckle cornice is a stone lip over bone ends, and a tool must tell them apart. `kind` 3 is stone or brick; a trim's `hole` is all zero.
- **The painter is split, not copied** (task 1, the lead's ruling): the structure calls the painter's own shape functions with the painter's seed, so there is one random sequence, not two kept in step by hand. The proof is a hash of every bones and trim picture, before and after.
- **A sill has no height in its painter** (task 2): its relief is read from the bands the painter tones (the shelf's top sloping back to the wall, its face, its joints), with the same row constants.

## Follow-ups

## Notes

- Over the 12 dungeon themes and no theme (2 seeds), 51 of 93 slots have a structure, up from 47. The tomb's stacked bones come up at the default 8 seeds.
- `tests/fixtures/brief/tomb/slots.json` changed in five `structure_file` lines; nothing else under the fixture did.
- A charnel house's shelves and every other trim profile still have no structure. The shelves were not drawn in the tomb brief's 8 builds, so the brief did not list them.
- The art pipeline builds the five pictures from these files (its `shapes` step). The owner's first look found the bone walls' layouts too regular and the knuckle cornice dull; new layouts are being tried in the art tool first.
