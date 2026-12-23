# Archive — S-472 The brief's plain layout pictures and slot words

## What landed

`python scripts/texture_brief.py --theme <theme>` also writes `layouts/<material>.png`, each material's picture alone at the tile's size (the layout an art tool repaints), and each slot of `slots.json` names it (`layout_file`) and carries the build's words for the texture (`words`). `brief.json`'s `files` names the folder. The format stays 1; the tomb fixture gained only the new keys. No build changed.

| Task | What | Commits |
|---|---|---|
| 1 | layouts, `layout_file`, `words`, the format doc, the fixture | `90b7b45e`, `89334df3` |
| merge | the step, one merge | `57ea0e3f` |

Quick tier 5864 passed; the fast corpus 38 of 38 the same. Batch over `d69a8b60`: gate 887 passed, 10 xfailed; full 8289 passed, 5 failed, 11 skipped, 18 xfailed; the 5 passed when rerun alone.

## Decisions

- **Each slot carries its own words, in `slots.json`** (task 1), not a `slot_words` table in `brief.json` as the card first asked. Every material of a build already has words (`MaterialSpec.description`: the theme's for its floor and wall, "frieze carved in ..." for a matched tile, a liquid's, a trim's), so `slots[].words` copies them and the brief writes none of its own. A brief with no theme has words too.
- **`slots[].layout_file` is `null` exactly where the slot has no painted recipe** (task 1): the liquids today. The picture is `picture(e)` saved as 24-bit PNG at `tile_px`; a matched tile's is the carved one.
- **New keys go last** (task 1): `layout_file` then `words` end each slot, and `layouts` ends `brief.json`'s `files`. The format number stays 1.

## Follow-ups

## Notes

- Some words are only a material's name spelled out ("trim sill wall", "skull wall wall"). The format doc tells a tool to add its own; better words belong to the theme-file step.
- `scripts/lint.py` could not run on this machine (ruff and mypy not installed).
- The timber wall's layout has no boards drawn in it, so an image model has nothing to hold ([the research log](../../../../RESEARCH.md#painting-textures-with-an-image-model-steering-against-assembling-dec-2026)); content work on that recipe.
