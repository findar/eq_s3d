# Archive — S-258 Local redraw

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Ground and trees drawn by place: a soft quad shows the layer of a quad up to 1.5 quads off by noise seeded from the zone's seed and (i, j), the dry line read from a reference grid; trees drawn on ground no edit changes, then kept by their footprint's ground. Seed 224, a 60 u hill: nothing over 150 u away moves; tree density 1.00 of target; ground shares within 3 % | `885ca13c`, `5818ac78`, `14f5a8a0`, `ed26ae6c` |

## Decisions

1. **Local redraw is step 258** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Trees are drawn on height-free ground, then kept by their own disc** (task 1): every draw (groves, darts, Grove_Ratio feedback, Species mix) runs on `growing_quads` (plains corners, Rim seal, zoneline approach, shore, Spawn clearing: no height, no Kept_Clear), at the kit's density of it; a tree stays only if its grown disc lies on Eligible_Ground (flat, outside Kept_Clear). A draw by place alone (a Thomas process hashed per tile and quad) was tried first and could not hold the T3 bands at sparse (density 0.48-1.92 x, Species off by up to 49 points): about 4 groves cannot be balanced without counting the zone.
3. **The ground's wander is a warp seeded by place** (task 1): each soft quad shows the exact layer of a quad up to 1.5 quads off (two noise fields from the zone's seed and the quad's (i, j)); rock exact. Supersedes step 248 decision 2's kept count: the shares hold on average (seeds 1-20, 224, 31337, 2024: dirt +1.3 %, mud +2.9 %, dry +0.9 %), not to the quad per zone. The dry line is the quantile of a `reference` grid (the landscape as synthesized), so an edit moves ground through it.
4. **Owns widened** (task 1): `generators/wilderness/build.py`'s `_quad_materials` (passes the zone's seed) and the golden files `tests/test_layout_engine.py`, `tests/test_material_names.py`, `tests/test_site_builds.py`.

## Follow-ups

1. Sites still re-draw zone-wide on a height change: `generators/sites/placement.py` draws them in sequence from the World's points and reached ground (outside this step's Owns). Kept_Clear is now a filter on the trees, so a Site that moves re-draws only the trees on its old and new ground.
2. No edit path passes `ground_materials`' `reference` yet: the TER's ground comes from the synthesized heights (an outdoor dungeon's Apron edits the TER after); a user height edit must pass the pre-edit grid as the reference.
3. Step 258's warped ground lines and re-drawn trees are not looked at in 3D (wilderness seeds 224 and 31337).
