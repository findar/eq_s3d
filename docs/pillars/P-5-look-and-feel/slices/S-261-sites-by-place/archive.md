# Archive — S-261 Sites by place

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Sites by place is step 261** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A Site's way in and arrangement draw from its point's own stream** (task 1): `seat_seed(seed, x, y)`, the Sites' stream salted with the point's place; the `SITES_SALT` stream draws only what no height decides (the target, each Site's Inhabitant, kind and Group). The World's points stay through an edit (`stages.apply_edits` moves heights only), so a height edit moves the Sites whose ground it changes, and later Sites only where they meet. The target still reads the reached area, which a local edit moves only across a rounding line.
3. **The kinds per zone are redrawn, not kept to one** (task 1): the card asked per-kind counts over seeds 1-20 within one of today's; every zone keeps its Site count (sparse, normal, dense: 19, 38, 79), sparse's kinds are identical, but normal and dense moved by up to 5 and 7 (farmstead 8 -> 13, 19 -> 26; ruin 1 -> 0, 3 -> 0). The weights are unchanged; the draws they meet moved, and no stream that takes the ground's draws out of the shared one can keep today's values. S-60's stock-share test (seeds 1-40) still passes.
4. **Owns widened** (task 1): the room recordings `tests/fixtures/rooms/` that hold Sites (7 re-recorded) and the golden files `tests/test_site_builds.py` (STEP10) and `tests/test_layout_engine.py` (wilderness, outdoor_dungeon): the .zon Site objects and site_ models alone.

## Follow-ups

1. The World's points (`generators/sites/points.py`) are still drawn zone-wide from the terrain: Sites stay local only while an edit keeps the World's points (as `stages.apply_edits` does); a path that re-derives the points from edited heights would move every Site.
2. The card's "per-kind counts within one of today's" is not met (decision 3): the lead or the user to accept the redrawn mix or name a bar.
3. Step 261's redrawn Sites are not looked at in 3D (wilderness seeds 224 and 185, outdoor_cave).
