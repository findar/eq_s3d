# 1 — Measure the stock textures' colours and detail size, and carry them in the brief

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-475-Req-1](../requirements.md#s-475-req-1) to [S-475-Req-4](../requirements.md#s-475-req-4):

1. `analyzer/style_builder.py` gains the two measures of one picture and their profile over a list of zones, beside `look_stats` and `texture_profile`.
2. `python scripts/measure_fidelity.py` measures each profile's own zones and writes `textures.fidelity` into its file, touching nothing else.
3. The brief's `slots.json` gains `fidelity_bands` (last key); the format document describes it.

## Done when
- [x] `python -m pytest tests/test_texture_profile.py -q` passes, with: a picture of 16 colours counts 16; waves 64, 32 and 16 pixels long measure 32, 64 and 128; fine noise measures the tile's own size; every profile that has a look has a fidelity.
- [x] `python scripts/measure_fidelity.py` run twice writes the same bytes; `git diff styles/` shows only added lines.
- [x] `python -m pytest tests/test_theme_brief.py tests/test_texture_sheet.py -q` passes; the tomb fixture's `slots.json` gains only `fidelity_bands`.
- [x] `python scripts/check_parts.py` and `python scripts/check_links.py` show nothing new.
- [x] `Move:` commits; `python scripts/equiv.py check --fast` passes before each, with no re-record; quick tier ✔; gate and full: batch `d69a8b60` ✔.

## Pitfalls
- **Add, never change.** Write the profile files the way `update_textures` does, so the old numbers keep their bytes.
- **The same pictures.** Measure what the look was measured on: `_zone_images` of the profile's `textures.zones`.
- A compressed stock picture (DXT) shows more colours once decoded than its artist chose; say so where the number is described.
- Commit message from a file in your worktree.

## Result ✔ 3d42a0da · quick ✔ 5899 passed; gate and full: batch `d69a8b60` ✔
