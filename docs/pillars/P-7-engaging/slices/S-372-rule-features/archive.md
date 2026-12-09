# Archive — S-372 Rule features

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Rule features is step 372** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **Two layers, split by what a feature changes** (the lead's proposal, 2026-12-08; the user decides, [design](design.md) open question 1). Graph rules make node types and edge tags (crossing, swim, hidden, breach, way_in) and check solvability at rewrite; the recipe (`rules/rooms/features.toml`) dresses one room and keeps its way through clear; decor comes after both.
3. **Recipe moves keep every draw stream**, so migration steps 1 to 6 change no build (`record_rooms --check`); graph tags change draws and are held by a spread test per theme at the survey's rates.

## Follow-ups
