# Archive — S-321 Mountain blend

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A mountain rim's rock laid in the plane each triangle faces (UV stretch 10.0 to 1.01), a dirt strip where grass met the wall's foot | `a8bc688f` |
| 2 | Acceptance: [step 321](../../../../acceptance/S-321-mountain-blend.md) | `02de7ad0` |

## Decisions

1. **Mountain blend is step 321** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **What read badly** (task 1, seed 31337 as the server builds it): the rim is a 400 u wall over one 40 u quad (84 degrees), and its rock was laid planar in x, y, so up the wall the texture stretched 10 times (median, max 14.6); and grass and dry grass ran flat into the wall's foot (0.46 of the foot's length), a hard line from green to stretched grey. The grass to dirt blend itself was fine.
3. **A wall's texture is laid in the plane each triangle faces most** (task 1, `wall_axes`): stock's walls are laid on their faces (South Karana's `grydirt2`, stretch 1.72; planar zones such as East Commonlands only reach 2.5 on low walls). Per triangle, not per quad: a quad's other triangle can face up (the rim's top) or rise along the other axis, and would collapse. On its own corner copies after the grid; a triangle facing up keeps the grid's vertices.
4. **`_grid_ids` knows a wall copy without a second UV** (task 1): exactly on its grid point, the grid vertex's own normal, and `v == -z / 128`. Marking it by weight (su = 1) would put a second UV on a plain material, which stock never does (`test_weights_are_binary_and_only_on_blend_quads`); a run of on-grid vertices after the grid would swallow a shore's water vertex or a Mouth's corner. A Mouth's jamb is laid the same way but its normal is level.
5. **Dirt at a wall's foot** (task 1, `wall_foot`): grass and dry grass within 1 to 2 quads of a wall (chessboard, the reach wandering by step 248's edge noise, salt 9) take the kit's dirt in `_quad_materials`, so the spec's materials and the TER agree; mud and rock keep theirs. Stock: South Karana's walls stand on `drymud1`, the line on the crease. Step 268's blend fades the grass into it; step 272 keeps the dirt's line at the wall hard.
6. **Widened Owns** (task 1): the wild and outdoor dungeon goldens in `tests/test_site_builds.py`, `tests/test_layout_engine.py` and `tests/test_material_names.py` (the TER alone moved; with `wall_foot` and `wall_axes` switched off every build is the old bytes), as step 268's decision 6.

## Follow-ups

- **The rim is one sheer wall.** A mountain edge rises 400 u over a single quad (84 degrees), where stock mountains climb as steep slopes (Lavastorm's are 60 to 75 degrees, 22 % of its ground) and South Karana's walls are a few faces tall. That is the rim's shape (`generators/wilderness/bowl.py`), not its paint.
- **An outdoor dungeon's Apron leaves a wall copy's UV.** `outdoor_dungeon.build_outdoor_ter` moves a wall's corner copies with the Apron, but keeps their `v` (laid from the old height), so a wall the Apron digs is laid a little off, and the merged TER's `_grid_ids` no longer knows those copies (walls are never floors, so the gate is unchanged).
