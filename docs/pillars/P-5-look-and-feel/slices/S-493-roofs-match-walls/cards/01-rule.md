# 1 — A natural wall brings its own roof

Index entry: [`tasks.md`](../tasks.md) task 1.

Record the corpus last. [Step 489](../../../../P-2-traversable/slices/S-489-closed-rooms/tasks.md)'s task 2 re-records it too: if that is on master when your code is done, merge master into your branch first, then record.

## Goal
[S-493-Req-1](../requirements.md#s-493-req-1) to [S-493-Req-3](../requirements.md#s-493-req-3), by the rule in [`design.md`](../design.md#the-rule).

## Done when
- [ ] The rule is one named function in [`generators/wall_styles.py`](../../../../../../generators/wall_styles.py), called right after `_apply_look`, over the same rooms, corridors and transitions. The natural families are one named tuple with a comment.
- [ ] All three ways of drawing find a picture, by the table in [`design.md`](../design.md#the-picture).
- [ ] `tests/test_wall_textures.py`: every theme and no theme, at seeds 1 to 5, planned but not built: each holder with a natural wall has the roof of its wall's set, and that roof's recipe has the wall's family; no `polished` floor where the style asks for rock; no holder with another wall changed; no material left that nothing uses. It fails on master, and the commit body says in how many of the plans.
- [ ] `tests/test_pack_textures.py`: a roof with no picture takes its wall's and one with its own keeps it; a rock floor the same. `tests/test_texture_recipes.py`: `ice_ceiling` is ice, and a set whose wall is laid stone resolves as before.
- [ ] `python -m pytest tests/test_texture_sheet.py -q -n 0` passes, and `python scripts/texture_brief.py --theme tomb` lists the new roof and floor. A slot is added to `styles/texture_sheet.json` only if that test asks for one; that file is then yours too.
- [ ] The six zones before and after: copies of `match.py` and `cmp.py` from `F:\Dev Projects\eq_s3d-scratch\evaldraw\`, pointed at your worktree and with the in-memory patch taken out, give sheets that match `cmp_match_<theme>.png` there. Look at every sheet, and say in the commit body what you saw, theme by theme.
- [ ] All twelve random zones pass the walk gate, with the same triangle count, zone by zone, as before, but where a laid floor became rock and lost its door sill (temple, 32 fewer).
- [ ] One `Behaviour:` commit with the corpus and pins re-recorded: only the cases `python scripts/equiv.py check` names. The body lists them, and says that their meshes moved in nothing but materials, but where a laid floor became rock and lost its floor grid cuts, sills and rubble cover (`dungeon_shaft`, `tint_water`). `python scripts/check_commits.py master..HEAD` is clean.
- [ ] Quick tier under the lock: `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`. Gate and full: lead batch.

## Pitfalls
- A texture blend joins two natural materials and cuts hard at laid stone ([`docs/LESSONS.md`](../../../../../LESSONS.md#design-calls-already-settled-dont-relitigate)): a floor that is now rock may blend where the paving cut. That is right; check that nothing else does.
- `matched.clear_stretch` and the band code read a room's materials after this: check an ossuary, whose roof must not change.
- `_dress_passages` runs before `_apply_look` and gives some passages a dressed wall: those keep their roof.
- Don't edit or delete anything in `evaldraw\`.

## Result

✔ acbedc15 (with master, a9eab77d) · quick ✔ 6282 passed; gate and full: lead batch
