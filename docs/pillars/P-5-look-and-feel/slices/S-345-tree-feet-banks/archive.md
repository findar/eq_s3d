# Archive — S-345 Tree feet and banks

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Tree feet and banks: No lone square of ground at a tree's foot; river banks stand clear | `4c2acccd` |
| 2 | Acceptance section: Step 345 acceptance, the trees' feet and the river bank | `aeb9a8b7` |
| 3 | The look: dropped 2026-12-21: replaced by step 358 | — |

## Decisions

1. **Tree feet and banks is step 345**. Opened from open items whose files no step in flight owns.
2. **What laid the square** (task 1): not the tree. Trees mark nothing on the ground; they stand on flat quads, where a lone quad of a soft layer (dry grass or dirt, step 248's warp) or a pocket of grass in dry grass sat. Step 268's "highest wins" vertex rule showed such a quad at all four corners, a full square whose fade started on its straight edges. Squares (a quad showing one layer in full, no quad beside it along an edge doing so) at seeds 31337 / 224 river: small 2 / 4, default 16 / 13; trees on or beside one at default 5 / 1.
3. **A soft layer needs two quads at a vertex; a lone square loses a corner** (task 1, `CORNER_SHARE`, `_break_squares`, `settle_blend`): dirt, mud, dry grass and grass show at a vertex only where two of its four quads hold them (else the highest there); a path and rock keep step 268's rule (their extent is laid out). A square left over gives one corner (a moved corner never moves again) the layer a quad round it holds. A quad showing another layer at all four corners is laid as it, and a material only blend quads use gets no plain TER entry. Squares 0 in all four zones; hard soft-ground edges 408 to 399, 292 to 286, 806 to 803, 473 to 447. This is the whole blend, not only near trees: the cause is not a tree's.
4. **Banks stand 6 u and 8 u over the water** (task 1, `_shape_banks`, `BANK_RISE`, `BANK_FADE_CELLS`): the plains 1 and 2 fine cells from a `water` or `river` cell are raised to at least that, fading out over 4 cells behind; nothing is lowered. Shore over water, median, 224 small river 4.6 to 6.0 (lowest -16.8 to 6.0; 44 of 108 under the water's surface to 0); bank slope median 4.7 to 8.5 degrees; walk gate reaches the same faces. 10 u and 14 u rose past the dry-grass line (90 of 268 bank quads dry, against 47). Stock rivers not measured.
5. **Widened Owns** (task 1): the wild and outdoor dungeon goldens (`tests/test_layout_engine.py`, `tests/test_site_builds.py`, `tests/test_material_names.py`; the TER alone) and the river worlds in the World corpus (`scripts/record_worlds.py --only wilderness_river outdoor_river`), as step 334's decision 6.

## Follow-ups

- **A pocket three quads across keeps a square middle.** When every quad round a square's corners holds its layer (a 3 by 3 pocket of grass in dry grass), `_break_squares` has no ground to give a corner, so the middle quad stays a square. None in the four measured zones.
- **A south or west bank's drop lies inside the water square.** The water square takes its kind from its low corner, so on a south or west river the bank's 6 u rise sits under the water's edge and the land beside is the flat top (seed 7, south: the land's slope 2.8 to 2.9 degrees).
