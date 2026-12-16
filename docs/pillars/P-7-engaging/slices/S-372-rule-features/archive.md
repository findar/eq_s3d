# Archive — S-372 Rule features

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Rule features is step 372** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **Two layers, split by what a feature changes** (the lead's proposal, 2026-12-08; the user decides, [design](design.md) open question 1). Graph rules make node types and edge tags (crossing, swim, hidden, breach, way_in) and check solvability at rewrite; the recipe (`rules/rooms/features.toml`) dresses one room and keeps its way through clear; decor comes after both.
3. **Recipe moves keep every draw stream**, so migration steps 1 to 6 change no build (`record_rooms --check`); graph tags change draws and are held by a spread test per theme at the survey's rates.
4. **The user's answers to open questions 2 to 6** (2026-12-15). 2, open: "go as planned" (a room's short side 12 H and up). 3, the lava floor's edge: "lava up to the walls is fine. specifically if we undercut it so a player could swim in there it would also be fine". 4, a corridor Bridge over a forge: "make it a lava hall". 5, types in base sets: "theme file only". 6, first new content: "all 3 is fine" (rules A, B and C). Question 1 (the split): "this is vague, we need to clarify better what the ask is in simpler terms"; reworded for the user the same day, waiting on their answer.

## Follow-ups
