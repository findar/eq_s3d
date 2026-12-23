# 6 — The ladder's wood is read from the theme files

Index entry: [`tasks.md`](../tasks.md) task 6.

## Goal
[S-478-Req-3](../requirements.md#s-478-req-3) and [S-478-Req-5](../requirements.md#s-478-req-5): in [`generators/ladder.py`](../../../../../../generators/ladder.py) the 12 rows of `LADDER_WOOD` (line 94) go; the name stays, built from each theme file's `[wood]` ([`design.md`](../design.md#what-reads-the-files)). On the step branch, after task 5. One `Move:` commit.

## Done when
- [ ] The values are the same. `tables.py` (task 2's) is run after the edit: `LADDER_WOOD`'s sorted items equal `before.txt`'s with `==` (each colour a tuple of three whole numbers, or `None`), and `wood_texture` gives the same name over the 12 themes and no theme. The commit body says so and says where the order differs.
- [ ] The commit body lists every reader (`git grep -n "LADDER_WOOD" -- "*.py"`) with what it does with the order ([`design.md`](../design.md#key-order-readers)).
- [ ] The pictures are the same: a line in the scratch script hashes `ladder.wood_rgb(theme, 7).tobytes()` for the 12 themes and no theme, before and after; the 13 hashes are equal. The commit body says so.
- [ ] `git grep -nE "\"(fortress|war_city|warren|temple|tomb|wizard_lair|corrupted_sanctum|mine_delve|sunken_ruin|lava_forge|ice_keep|cave)\"" generators/ladder.py` finds nothing.
- [ ] Import order: `python -c "import generators.ladder"`, `python -c "import generators.layout"`, `python -c "import generators.builder"`, `python -c "import server.app"` and `python -c "import main"` each exit 0.
- [ ] `python -m pytest tests/test_ladder_model.py -q -n 0` passes with no test edited.
- [ ] `python scripts/material_snapshot.py --check` finds no difference.
- [ ] `python scripts/check_parts.py` passes with no new violation.
- [ ] `git diff --stat` for the commit names only `generators/ladder.py` and this card's Result.
- [ ] `Move:` commit; `python scripts/heavy.py run -- python scripts/equiv.py check --fast` passes before it, with no re-record; `python scripts/check_commits.py master..HEAD` finds no bad commit.
- [ ] Quick tier: `python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`. Gate and full: lead batch.

## Pitfalls
- Keep the shape readers index: `{theme: (painter, colour)}`, the colour a tuple of three whole numbers or `None`. TOML gives a list; a list is not equal to a tuple, and the colour reaches the painter and the picture.
- A theme whose file has no `[wood]` is not in the table and takes the Site timber, as no theme does today. All 12 shipped files have one: [`tests/test_ladder_model.py`](../../../../../../tests/test_ladder_model.py) (line 132) holds the table's themes to `ARCHETYPES`.
- `PLANKS` and the Site painters' names stay in code: they are painters, not themes.
- [`scripts/texture_gallery.py`](../../../../../../scripts/texture_gallery.py) (lines 291 and 292) reads the table and sorts it. Don't edit the script.
- The texture sheet rule is not triggered: no new kind of texture part. Don't edit [`styles/texture_sheet.json`](../../../../../../styles/texture_sheet.json).
- If the corpus or the snapshot differs and the cause is not a slip in the move, stop and report: no re-record, no `Behaviour:` commit.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): commit message from a file in your worktree; absolute worktree paths for every edit.

## Result
✔ 1a64a6e7 · quick 6048 passed; gate and full: lead batch
