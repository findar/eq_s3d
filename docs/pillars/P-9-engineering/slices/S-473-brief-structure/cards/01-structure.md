# 1 — The brief writes `structure/` and `structure_file`

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-473-Req-1](../requirements.md#s-473-req-1) to [S-473-Req-5](../requirements.md#s-473-req-5):

1. A new module `generators/textures/structure.py` gives a material's structure from its recipe's numbers, by the same layout calls its painter makes (`bond_layout` for stone, brick and bonded paving; the frame's strips; the deck's rows), or `None`.
2. The brief folder gains `structure/<material>.npz` for each slot that has one, written so two runs give the same bytes; each slot of `slots.json` gains `structure_file` (last key).
3. `brief.json`'s `files` gains `"structure": "structure/"`.
4. [`docs/BRIEF_FORMAT.md`](../../../../../BRIEF_FORMAT.md) describes the file, each array and which kinds of texture have one.

## Done when
- [x] `python -m pytest tests/test_texture_structure.py -q` passes: for a stone wall, a brick or second stone bond, a doorway frame, a carved band, bonded paving and a deck, the structure's joints are where the layout picture is darkest, pieces wrap across the tile's edges, and the file holds no array but the documented ones.
- [x] `python scripts/texture_brief.py --theme tomb --output <scratch>\a` twice: `structure/` the same bytes in both; every `structure_file` names a file that is there.
- [x] For each of the 12 themes and no theme, `--seeds 2`: exit 0; the commit body lists which families got a structure and which did not.
- [x] `python -m pytest tests/test_theme_brief.py tests/test_texture_sheet.py -q` passes; the tomb fixture's `brief.json` and `slots.json` gain only the new keys.
- [x] `python scripts/check_parts.py` and `python scripts/check_links.py` are clean.
- [x] `Move:` commits; `python scripts/equiv.py check --fast` passes before each, with no re-record; quick tier ✔; gate and full: batch `d69a8b60` ✔.

## Pitfalls
- **Geometry only.** No height, bevel, lit edge or nail goes in the file: the art tool decides those.
- **Don't edit a painter.** Call the layout functions the painters call; a painter's bytes are every build's bytes.
- **Add, never change:** new keys last, as in step 472.
- **Same bytes:** NumPy's own `savez` stamps the time into the archive; write the archive with fixed dates.
- The fixture test is `slow`; put the fast checks in the new test file, on entries built by hand, with no plan drawn.
- Commit message from a file in your worktree.

## Result ✔ 937c06ce · quick ✔ 5884 passed; gate and full: batch `d69a8b60` ✔
