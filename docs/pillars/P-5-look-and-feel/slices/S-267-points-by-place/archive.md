# Archive — S-267 Points by place

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The World's points drawn by place: each quad's priority and spot hashed from the seed and (i, j), a Group's size and further points from its start (`group_seed`), an optional `reference` of the heights as made re-seats each point on edited ground; a hill under any of seed 224's points moves no far point; counts and spread within 2 standard errors over seeds 1-200 | `869e368b`, `4d05e171`, `ffe29645`, `79767607` |

## Decisions

1. **Points by place is step 267** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Points are drawn by place, and seated on an edit from the reference** (task 1): each quad's priority and spot are hashed from the points' stream and its (i, j); a Group's start is the open quad of least priority (still uniform), its size and further points draw from `group_seed(seed, x, y)`. With 600 u Group spacing no draw can keep a point the edit unseats from re-placing its Group within the spacing, so `site_points(..., reference=)` (the World's heights as made, as step 258's dry line) draws on the reference and seats each point on the edit (`_reseat`: stays, else the nearest fitting spot within `RESEAT_REACH` 300 u, else goes); the height rank is the reference's quantile. Without a reference, an edit that unseats no point moves nothing more than a cell away.
3. **A need's start tries 4 spots a quad (`NEED_SPOTS`); step 72's follow-up keeps a fallback** (task 1): fixed spots gave a marginal quad one chance where the zone-wide passes gave several, and outdoor dungeon seed 10's first farmstead start took, by its spacing, the only farmstead ground off the approach; the first now stands off the approach when its follow-up would find none. Holds S-60's "every seed 1-39 keeps a usable farmstead point" (0 of 200 seeds miss, as master).
4. **The bar held: counts and spread within 2 SE of master 13af1688 over seeds 1-200** (task 1): counts equal on 399 of 400 zones (outdoor dungeon 72: 5 -> 6); largest |z| 1.20 (wilderness NN < 300 u share 0.488 -> 0.507); usable farmstead points after attach 2.06 -> 2.01.
5. **Owns widened** (task 1): the World and room recordings (`tests/fixtures/worlds/`, 7 of `tests/fixtures/rooms/`), the goldens in `tests/test_site_builds.py` (STEP10) and `tests/test_layout_engine.py` (wilderness, outdoor_dungeon), `tests/test_site_placement.py` (step 261's hill test lets the hill's Site keep a Group-mate within a cell; a stale comment) and a stale comment in `scripts/record_worlds.py`.

## Follow-ups

1. No edit path passes `site_points`' `reference` yet (`stages.apply_edits` keeps the points); one that re-derives the points from edited heights must pass the heights as made, or a hill that unseats a point re-places its Group within the Group spacing (600 u) and the height ranks shift.
2. Step 267's redrawn points and Sites are not looked at in 3D (wilderness seed 224, outdoor dungeon seed 10, the re-recorded room corpus).
