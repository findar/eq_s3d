# Archive — S-375 Map key

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Key clear and District names in it: The key covers nothing, and names the Districts | `ac2495b7` |
| 2 | Acceptance section: Acceptance section for the Map key | `13802b65` |
| 3 | The look: retired 2026-12-23: its tests prove it | — |

## Decisions

1. **Map key is step 375**. Opened from open items whose files no step in flight owns.
2. **The key is placed first, the labels after** (task 1): a clear corner, else a clear spot along an edge, else beside the zone with the map grown to the right (the frame, so the Sockets, unchanged). It keeps clear of rooms, corridors (route at full width), traced walls, ways in, Sites, gate and drop marks and every label; the labels placed after keep off it.
3. **District names live only in the key** (task 1): the District label search of steps 45, 48, 152, 303 and 309, and the depth numbers' yielding to it, are gone with their tests.
4. **The plain schematic keeps its fixed top-right key** (task 1): it is not the viewer's Map (only `scripts/quality_sweep.py` draws it) and is frozen in `tests/reference_mapview.py`.

## Follow-ups

1. On a busy map the key goes beside the zone and the map grows wider (18 of 44 measured maps, about 170 to 215 px). If the look finds that too wide, try clear spots inside the map away from the edges, or below the zone on a wide map.
