# Archive — S-473 The brief gives each texture's structure

## What landed

## Decisions

- **Geometry only** (task 1): the file gives where the pieces are and nothing about how they are shaded. Height, bevels, proud or sunk stones, nails and a carving's shape are the art tool's; this project keeps no setting for them. A carved tile gets only `carved`, the area the carving takes.
- **The structure repeats the painter's own layout call** (task 1), with the recipe's numbers, in a module of its own; no painter is edited, so no build's bytes can move. A test holds the two together: the joints given are where the placeholder picture is darkest.
- **One `.npz` a material, written with fixed dates** (task 1), so `numpy.load` reads it and two runs give the same bytes. Arrays: `piece`, `dx`, `dy`, `piece_w`, `piece_h`, `edge`, `joint`, `carved`.
- **Which families** (task 1): dressed stone, brick (and a frame's strips), bonded paving, polished slabs in a bond, a deck. Over the 12 themes and no theme at 2 seeds: 42 slots have a structure (dressed stone 25, flagstone 7, polished 6, brick 4); 50 have none (cave rock 23, no recipe 17, vault 5, trim 2, bones 2, ice 1).

## Follow-ups

## Notes
