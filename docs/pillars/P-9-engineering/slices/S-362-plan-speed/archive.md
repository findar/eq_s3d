# Archive — S-362 Plan speed

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Plan speed is step 362** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Task 1 widened to the pit ramp's draw in `generators/geometry.py`** (`_wave`, `_PitDraw`, `_pit_sections`, `_pit_shape`, `_layout_pit`). The profile put the slow plans' time there, not in `ai/` or `layout.py`: a digging race's (the goblin warren's) every planned climb draws a pit, and the intruder seat re-plans the climbs at every seat it counts (distinct rooms each time, so a memo saves under 20 %). Agent-s355 edits `geometry.py` only near `MeshBuilder` (line ~3238), far from these lines.
3. **Same floats, not numpy.** The pit's draw drops its repeats (each wall radius, ledge, rate and walk line drawn once) with the same expressions in the same order, so every spec is byte-identical; numpy's `sin` is not promised to round as `math.sin` does.

## Follow-ups
