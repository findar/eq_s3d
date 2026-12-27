# 3 — A dark copy of a rock picture

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
The first half of [S-502-Req-2](../requirements.md#s-502-req-2): a build can draw a rock's own picture with less light, under a name of its own, `inside_<the rock's name>`. Nothing asks for one yet, so no build changes. Real dungeons of the time did the same: Najena, Soldunga, Charasis and Guk each use one painting at two lights.

## Done when
- [x] [`recipes.py`](../../../../../../generators/textures/recipes.py) has `INSIDE_PREFIX` and `plain_rock(name)`, which takes it off; `resolve` reads the plain name, and [`builder.hidden_base`](../../../../../../generators/builder.py) of a dark copy is its rock. Test: `test_an_inside_is_drawn_from_its_rock` in `tests/test_dark_insides.py` (new). [`factory.pack_source`](../../../../../../generators/textures/factory.py) takes a dark copy for its rock too: a hidden panel seen from inside is `hidden_inside_cave_wall`, whose base is `inside_cave_wall`, and without this the sidecar names no pack picture for it and `pack_baseline.drawn` calls it unpainted. The tried code has that fault.
- [x] `_draw_textures` draws a dark copy as its rock's picture times the sheet's share of light, rounded, at the same texel density and in the same mode. Test, every pixel, on a spec given such a material by hand: `test_an_insides_picture_is_its_rocks_at_the_sheets_shade`. It holds a race's rock too: after `assign_texel_densities`, `inside_giant_cave_wall` tiles as `giant_cave_wall` does. `surface_of` finds the rock through `hidden_base`; without that the race is read from the word `inside`.
- [x] [`styles/texture_sheet.json`](../../../../../../styles/texture_sheet.json) has a section `inside` with the share for each rock family: 0.65 for cave rock and earth, and 0.56, 0.65 and 0.76 of red, green and blue for ice. `sheet.inside_shade(family)` reads it, and `parse_sheet` refuses a missing section, a share of 0 or less, one over 1, and a list that isn't three long: `test_the_sheet_refuses_a_wrong_share`. It has a slot `inside`, before `surface`: match `^inside_.*_(wall|ceiling)$`, layout `none`, repeats `both`, families `cave_rock`, `earth` and `ice`. A panel's `hidden_inside_…` stays with `surface`, where every `hidden_…` is. `python -m pytest tests/test_texture_sheet.py tests/test_theme_brief.py -n 4 -q` under the lock passes.
- [x] No build changes: `python scripts/heavy.py run -- python scripts/equiv.py check --fast` is all the same and no fixture is touched.

## Pitfalls
- A prefix, not a suffix: `cave_deep_wall` would resolve to dressed stone and lay a door sill.
- Ice at an even 0.65 turns to grey concrete; less red and more blue reads as deeper ice.
- 0.65 is a choice by eye. The Hole's own inside is less than half as light; Charasis has 0.75, Najena 0.35.
- The rock must stand in `spec.materials` before its dark copy: `_draw_textures` takes them in order.
- `_draw_textures` packs a hidden wall as its base's finished picture, unchanged. Once `hidden_base` gives a dark copy its rock, that branch would pack the dark copy at full light: tell the dark copy apart before it. A panel's `hidden_inside_…` still takes the dark picture as it is.

## Result

✔ 3005d597, f0a7d2a4 · quick `6960 passed, 7 xfailed, 10 warnings in 876.50s (0:14:36)`, nothing mended after it; gate and full: lead batch. The sheet's `inside` section is one share, 0.65, for every rock and channel (archive decision 9), not a share per family.
