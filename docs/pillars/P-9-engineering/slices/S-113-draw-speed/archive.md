# Archive — S-113 Draw speed

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Footprint clips skip pairs provably apart, placement's draws and fast check cheaper, the GLB extra-mesh node unhashed; 41 cases identical; coverage 910 to 718 ms, placement 317 to 258 ms, GLB node 504 to 253 ms | `ea520ca8` |
| 2 | The rough room's coarse and fine floor samples 6.74 to 3.52 s over 1007 calls, identical over 744 outlines; a rough room 50.3 to 44.7 ms | `989d7101` |
| 1 | Trees: Footprint clips skip sure misses, cheaper darts, no GLB cache hashing, identical over 41 cases: coverage's added time 910 to 718 ms, placement 317 to 258 ms, tree GLB node 504 to 253 ms | `ea520ca8` |
| 2 | Finger-shave floor samples 6.74 to 3.52 s over 1007 calls, a rough room 50.3 to 44.7 ms, 744 of 744 outlines identical | `989d7101` |

## Decisions

1. **Draw speed is step 113** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The floor samples are the same floats, found with less work** (task 2): `_raster` builds every piece at once,
   finds each side's turn from where its line crosses the row (checked by the test itself on both sides; the few
   rounding misses still halve), and marks the floor from each row's merged runs; `_by_disc` grows each run a sample
   a side at a time from its neighbours' runs instead of a running total. Over step 88's set (seeds 1-20: dungeon 16,
   cave 16, outdoor dungeon 8 rooms, 744 draws, 580 rough): outlines, rasters (1007) and fingers (1007) identical,
   `_by_disc` identical on 10000 random padded masks.
3. **Trees: same outputs, three cuts** (task 1). The Footprint clip also skips a pair whose triangle's band strip
   (the plan where its plane lies in the band) is beyond the radius plus 1e-6 u, a miss the clip always finds (half
   the clips left at huge dense); placement draws `uniform(lo, hi)` as `lo + (hi - lo) * random()`, the same word
   and float (checked on 300000 draws), and tells a disc on wholly eligible quads by a summed count; `write_glb`'s
   extra meshes hold trimesh's caches from the start, so no array is hashed to check them. Old vs new over step 96's
   41 cases (70622 trees): EQG bytes, GLB bytes, placements, coverage, Footprint verdicts and bowl gates identical.
4. **Task 1 widened its Owns a little** (task 1): the summed-count disc test is placement but not a draw, and the
   GLB change covers every extra mesh (Sites' and decor's too), not only the tree node. Both are same-output
   changes. The draws alone were not the cost: every scalar draw together is about 75 ms of placement's ~0.3 s at
   huge dense, so "batching" them would save little; the Python per tree is the rest.

## Follow-ups

- What the dense trees still add at huge with Sites (task 1): about 1.5 s on a loaded machine. Coverage about
  0.7 s (pair building `_band_pairs` ~0.2 s, `_inside_solids` ~0.25 s, the clips left ~0.16 s), the GLB node
  (trimesh's buffer hashing in its glTF writer, outside our code), placement about 0.25 s of Python per tree.
