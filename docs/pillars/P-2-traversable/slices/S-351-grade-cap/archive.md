# Archive — S-351 Grade cap

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A flooded room's sink grades its doors on `layout.slope_run` (the case's rise 12.1 to 9.6 u, cap 11.18 u); the property judges a dug ramp as a ramp | `cbdf5318`, `a0c38612` |

## Decisions

1. **Grade cap is step 351** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The rise came from `semantics.sink_floods`, so task 1 widened its Owns to `generators/semantics.py`** (task 1). Elevation off, the layout left the sump at -9.6 u; the semantic pass's flood sink then graded each door on its whole leg (26.35 u) instead of `layout.slope_run` (22.35 u, wall plane to wall plane less `DOOR_INSET`), the one measure every grade cap takes since step 260, and sank it to -12.1 u. It now takes `slope_run`.
3. **The property judges a dug ramp as a ramp** (task 1). Its full run drew a second failure that master shows too: seed 29, dungeon, 29 rooms, dramatic, temple, troll. A troll's climb across Levels is a step 304 dug ramp, whose plan holds ramp sections (120.9 u in 49 of 2.47 u over 440.8 u), not risers, so the `RISER_CAP` check never fit it. It now keeps the ramp grade cap on its span, with sections under `MAX_SEG_RISE`; pinned as an `@example`.

## Follow-ups
