# 1 — The Prop art style as data

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-469-Req-3](../requirements.md#s-469-req-3): `styles/art_style.json`, every number and rule of [`docs/PROP_STYLE.md`](../../../../../PROP_STYLE.md) and the by-kind table of [`docs/PROP_BUDGETS.md`](../../../../../PROP_BUDGETS.md), in the fields [`design.md`](../design.md#stylesart_stylejson) lists. `PROP_STYLE.md` opens by naming it as the data form the brief reads: a change goes in the JSON first, then the guide. Runs on the step branch `agent/s469`, which the lead makes from master.

## Done when
- [x] `python -c "import json; json.load(open('styles/art_style.json', encoding='utf-8'))"` succeeds, and the file has each top-level field of the design's table, `format` 1.
- [x] A short script in `F:\Dev Projects\eq_s3d-scratch\s469-1\` reads PROP_STYLE's size table and PROP_BUDGETS' "By kind" table from the Markdown and compares every row with `kinds`: the same kinds (every kind with at least five placed models), and every number, mount and solid the same. It and the same check of the class, texture and scale numbers print no difference; the commit body says how many rows and numbers it compared.
- [x] `python scripts/check_links.py` is clean.
- [x] `python -m pytest tests/test_texture_sheet.py -q` passes (the texture sheet is untouched).
- [x] `Move:` commits; `python scripts/equiv.py check --fast` passes before each, with no re-record; quick tier ✔; gate and full: lead batch.

## Pitfalls
- Copy, don't round or re-measure: a dash in PROP_BUDGETS is `null`, not 0; PROP_STYLE's `solid` column has three values (`solid`, `partial`, `passable`).
- Units in the field names (`height_m`, `longest_u`, `size_px`), as the design writes them. A unit is a foot; a player is 6 u, 1.83 m.
- It is a Prop guide, not a texture slot: add nothing to [`styles/texture_sheet.json`](../../../../../../styles/texture_sheet.json) ([`AGENTS.md`](../../../../../../AGENTS.md), "Architecture conventions").
- `styles/` is a data root the server fingerprints and the Pages build copies; a new JSON there changes no build, but no code may glob `styles/*.json` as profiles. Check with `grep -rn "styles" generators analyzer server --include=*.py` that none does.
- Leave PROP_STYLE's prose, tables and prompt block as they are; only its opening lines change. [`docs/STYLE.md`](../../../../../STYLE.md) for the wording.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): commit message from a file in your worktree.

## Result
✔ 0fe0bb30 · quick ✔ 5846 passed; gate and full: lead batch
