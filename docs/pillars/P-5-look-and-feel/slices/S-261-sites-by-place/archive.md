# Archive — S-261 Sites by place

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Each Site's way in and arrangement draw from a stream keyed to its own point (`seat_seed`); the shared stream draws only what no height changes: a 60 u hill under any Site of seed 224 moves no Site 150 u away; per-zone Site totals unchanged, per-kind shares within 2 standard errors over seeds 1-400 | `7b82fe27`, `37dd29ee`, `022f0709`, `058acfd0`, `fb40ace2` |

## Decisions

1. **Sites by place is step 261** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A Site's way in and arrangement draw from its point's own stream** (task 1): `seat_seed(seed, x, y)`, the Sites' stream salted with the point's place; the `SITES_SALT` stream draws only what no height decides (the target, each Site's Inhabitant, kind and Group). The World's points stay through an edit (`stages.apply_edits` moves heights only), so a height edit moves the Sites whose ground it changes, and later Sites only where they meet. The target still reads the reached area, which a local edit moves only across a rounding line.
3. **The kind bar is shares within 2 standard errors over seeds 1-400, not counts within one over 1-20** (task 1, the lead): no stream that takes the ground's draws out of the shared one can keep today's per-kind counts. Two-proportion z against master f092b92c, sparse/normal/dense: seeds 1-200 every kind within 2 SE but dense watchtower (+2.14, 8 -> 19), ruin at the edge (normal -1.99, 15 -> 6); seeds 201-400 reverse them (ruin dense 1.4 % -> 2.5 %, watchtower dense -0.53); pooled 1-400 every kind within 2 SE (largest ruin normal -1.84). Every zone's Site count unchanged. The kind is still drawn by `rng.choices` on the shared stream with the same weights; only the draws it meets and earlier Sites' ways in moved.
4. **Owns widened** (task 1): the room recordings `tests/fixtures/rooms/` that hold Sites (7 re-recorded) and the golden files `tests/test_site_builds.py` (STEP10) and `tests/test_layout_engine.py` (wilderness, outdoor_dungeon): the .zon Site objects and site_ models alone.

## Follow-ups

1. The World's points (`generators/sites/points.py`) are still drawn zone-wide from the terrain: Sites stay local only while an edit keeps the World's points (as `stages.apply_edits` does); a path that re-derives the points from edited heights would move every Site.
2. Step 261's redrawn Sites are not looked at in 3D (wilderness seeds 224 and 185, outdoor_cave).
