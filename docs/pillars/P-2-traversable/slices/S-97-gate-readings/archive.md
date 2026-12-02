# Archive — S-97 Gate readings

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Gate readings is step 97** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A diagonal neck joins through the corner between its cells** (task 1): two diagonal neighbours of
   `check_features`' free-cell grid join when the corner they share passes the same clear test as a cell (a body's
   radius from every wall, inside the outline, outside every solid); the dais and were-the-solids-gone readings join
   the same way. A neck under a body's width has no clear point and stays shut. Step 91's s313486578 room_10 (6.1 u
   neck) is a fixture (`tests/fixtures/walled_off_neck.json`). Step 91's four settings, seeds 1-40: 160/160 before
   and after, every verdict the same.

## Follow-ups
