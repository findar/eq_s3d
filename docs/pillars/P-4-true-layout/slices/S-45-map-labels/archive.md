# Archive — S-45 Map labels and layers

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The map names a District in plain words; a District's shape is a region traced round its own rooms, exact to a cell (480 District builds scanned, none failing); a map whose outline trace failed keeps its layers and says the walls are missing | `6c88f33f`, `59e5c997`, `6cb9e88a`, `454f11cc` |
| 2, 3 | The acceptance section, and the look: retired on 2026-12-23, 45.1 to 45.3 being held by `test_mapview_layers` (`test_a_district_region_covers_only_its_own_rooms`, `test_a_failed_trace_keeps_the_layers_and_says_so`) | `435bf049`, `b16fac2e`, `9ddbcb89` |
| 4 | Trackers. [P-1-21](../../../P-1-web-app/OPEN.md#p-1-21), [P-4-2](../../OPEN.md#p-4-2) and [P-4-3](../../OPEN.md#p-4-3) were already under Fixed (steps 174 and 170 checked the last two) | this close |

Committed on master (2026-11-30). Its own run: full 4718 passed, 11 skipped, alone. The lead's batches since hold it; the two newest: batch 479 over `31277bf5` (gate 889 passed; full 8325 passed, 3 failed, all 3 pass alone) and the batch over `58846d34` (gate 889 passed, 10 xfailed; full 8397 passed, 1 failed, the known timing test, which passes alone).

## Decisions

1. **Map labels and layers is step 45**. Opened from open items whose files no step in flight owns.
2. **A District's map shape is a traced region, not a convex hull** (task 1): its rooms (every cell they touch) grown 4 u plus its own corridors, minus every cell another District's room touches, except where one stacks over its own; on a grid of about 400 cells across the zone (`mapgeom.district_regions`). Exact to one cell (1 to 2 px on the map).
3. **The plain-word rule lives on the page** (`web/src/api.ts` `plainWords`, step 41), not server-side as the card said; `mapview.plain_words` mirrors it (underscores to spaces).
4. **A failed trace is said by the pipeline** (`render_map_svg(..., outline_missing=outline is None)`; None there means only that the trace raised). Without the flag a map with no outline stays the frozen schematic (Property 14).

## Follow-ups

- Two District labels can sit on each other when their regions' tops line up; nothing keeps labels apart from each other. Filed as [P-4-6](../../OPEN.md#p-4-6), fixed by steps 48 and 152.
- The plain-word rule is written twice (`web/src/api.ts` `plainWords` and `generators/mapview.plain_words`); the page could take District names from the server instead. Filed as [P-1-23](../../../P-1-web-app/OPEN.md#p-1-23), fixed by step 48.
