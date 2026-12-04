# Archive — S-170 Failed trace

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Stale: step 45 already draws every layer but `eq` and an "Outline missing" note on a failed trace (`6c88f33f`, `59e5c997`), pinned by two tests | `d46b70cf` |

## Decisions

1. **Failed trace is step 170** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **P-4-3 was already fixed by step 45** (`6c88f33f` renderer, `59e5c997` pipeline): a failed trace draws every layer but `eq` (districts, gates, ids, links, mixed, props, races, stairs, types) with an "Outline missing" note; before, none. Pinned by `test_mapview_layers.py::test_a_failed_trace_keeps_the_layers_and_says_so` and `test_pipeline.py::...::test_extractor_raises_falls_back_to_schematic`; no new test.

## Follow-ups
