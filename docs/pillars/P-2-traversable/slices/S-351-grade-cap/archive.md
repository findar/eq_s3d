# Archive — S-351 Grade cap

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Grade cap is step 351** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The rise came from `semantics.sink_floods`, so task 1 widened its Owns to `generators/semantics.py`** (task 1). Elevation off, the layout left the sump at -9.6 u; the semantic pass's flood sink then graded each door on its whole leg (26.35 u) instead of `layout.slope_run` (22.35 u, wall plane to wall plane less `DOOR_INSET`), the one measure every grade cap takes since step 260, and sank it to -12.1 u. It now takes `slope_run`.

## Follow-ups
