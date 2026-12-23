# 1 — Structure for vaults, cobbles and irregular paving

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-474-Req-1](../requirements.md#s-474-req-1) to [S-474-Req-4](../requirements.md#s-474-req-4): `generators/textures/structure.py` gives a structure for the `vault` family's barrel and corbel layouts, the `cobble` family, and `flagstone` laid `natural`, each by the layout call its painter makes with the same seed; the format document says how `dx` and `dy` read for a slanted or irregular piece.

## Done when
- [x] `python -m pytest tests/test_texture_structure.py -q` passes, with a vault in each barrel bond, a corbelled vault, cobbles and irregular paving among the cases whose joints are where the picture is darkest.
- [x] `python scripts/texture_brief.py --theme tomb --output <scratch>\a` twice: `structure/` the same bytes.
- [x] For each of the 12 themes and no theme, `--seeds 2`: exit 0; the commit body gives the count of slots with a structure, before and after.
- [x] `python -m pytest tests/test_theme_brief.py tests/test_texture_sheet.py -q` passes; the tomb fixture gains only new values of `structure_file`.
- [x] `python scripts/check_parts.py` and `python scripts/check_links.py` show nothing new.
- [x] `Move:` commits; `python scripts/equiv.py check --fast` passes before each, with no re-record; quick tier ✔; gate and full: batch `d69a8b60` ✔.

## Pitfalls
- **Don't edit a painter.** Call what it calls. Its private helpers may be imported, not changed.
- **The seed.** Irregular stones come from the recipe's seed (`seed_for` of the material's name), drawn first from a new generator, as the painter does.
- Geometry only; add, never change; commit message from a file in your worktree.

## Result ✔ b81f3ca5 · quick ✔ 5894 passed; gate and full: batch `d69a8b60` ✔
