# Archive — S-113 Draw speed

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Draw speed is step 113** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The floor samples are the same floats, found with less work** (task 2): `_raster` builds every piece at once,
   finds each side's turn from where its line crosses the row (checked by the test itself on both sides; the few
   rounding misses still halve), and marks the floor from each row's merged runs; `_by_disc` grows each run a sample
   a side at a time from its neighbours' runs instead of a running total. Over step 88's set (seeds 1-20: dungeon 16,
   cave 16, outdoor dungeon 8 rooms, 744 draws, 580 rough): outlines, rasters (1007) and fingers (1007) identical,
   `_by_disc` identical on 10000 random padded masks.

## Follow-ups
