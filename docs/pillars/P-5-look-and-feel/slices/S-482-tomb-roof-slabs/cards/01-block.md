# 1 — A size for the vault's running bond

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-482-Req-1](../requirements.md#s-482-req-1) and [S-482-Req-2](../requirements.md#s-482-req-2): the `vault` family's running bond reads its brick's size from the recipe's `block` (default 64 by 32, in `styles/texture_recipes.json` and the painter's defaults), and `generators/textures/structure.py` gives the same pieces. No theme sets it yet, so no build changes.

## Done when
- [ ] `python -m pytest tests/test_texture_structure.py tests/test_crafted_painters.py -q` passes, with a vault of 256 by 128 slabs whose joints are where the picture is darkest.
- [ ] `python -m pytest tests/test_texture_sheet.py tests/test_theme_brief.py -q` passes with no fixture changed.
- [ ] One `Move:` commit; `python scripts/equiv.py check --fast` passes before it, with no re-record.

## Pitfalls
- A block's width must divide the tile's 256 pixels, as the painter's running bond counts whole bricks to a row.
- Commit message from a file in your worktree ([`docs/LESSONS.md`](../../../../../LESSONS.md), "Environment / tooling").

## Result

✔ `6703e946` · `equiv.py check --fast` 38 of 38 the same; quick ✔ with task 2; gate and full: lead batch
