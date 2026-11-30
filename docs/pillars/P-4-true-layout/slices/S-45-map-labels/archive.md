# Archive — S-45 Map labels and layers

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Map labels and layers is step 45** (the user, 2026-11-30: "Continue working on open items, as parallel as possible"). Opened from open items whose files no step in flight owns.
2. **A District's map shape is a traced region, not a convex hull** (task 1): its rooms (every cell they touch) grown 4 u plus its own corridors, minus every cell another District's room touches, except where one stacks over its own; on a grid of about 400 cells across the zone (`mapgeom.district_regions`). Exact to one cell (1 to 2 px on the map).
3. **The plain-word rule lives on the page** (`web/src/api.ts` `plainWords`, step 41), not server-side as the card said; `mapview.plain_words` mirrors it (underscores to spaces).
4. **A failed trace is said by the pipeline** (`render_map_svg(..., outline_missing=outline is None)`; None there means only that the trace raised). Without the flag a map with no outline stays the frozen schematic (Property 14).

## Follow-ups

- Two District labels can sit on each other when their regions' tops line up; nothing keeps labels apart from each other.
- The plain-word rule is written twice (`web/src/api.ts` `plainWords` and `generators/mapview.plain_words`); the page could take District names from the server instead.
