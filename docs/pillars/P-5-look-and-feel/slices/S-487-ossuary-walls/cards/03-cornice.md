# 3 — A stone cornice of rope and carved skulls

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
[S-487-Req-5](../requirements.md#s-487-req-5) and [S-487-Req-6](../requirements.md#s-487-req-6): a new trim profile, a thin twisted rope over a row of identical carved skulls with clean teeth, all stone. The ossuary looks in `rules/materials/materials.toml` take it as their cap. Its slot is in the texture sheet. The knuckle cornice's profile, recipe and slot go if no theme draws it; if one does, the commit says which. The look's section goes into [`docs/acceptance/LOOKS.md`](../../../../../acceptance/LOOKS.md).

## Done when
- [ ] `python -m pytest tests/test_texture_sheet.py tests/test_crafted_painters.py tests/test_texture_structure.py -q` passes: the cornice tiles left to right, every carved skull is the same pixels, and its structure is all stone.
- [ ] `git grep -n knuckles -- rules styles generators` shows no dead entry.
- [ ] The look's section names a seed for each of the four walls, checked on the current build.
- [ ] Every slow test that pins a tomb build passes, run by name: `python scripts/heavy.py run -- python -m pytest tests/test_decor_builds.py tests/test_graph_drops.py tests/test_texture_gallery.py -q -n 0`, and any other `git grep -l tomb -- tests` finds with a pinned hash.
- [ ] `python scripts/texture_gallery.py` has regenerated the gallery, and `python scripts/material_snapshot.py --check` is clean after the re-record.
- [ ] A `Behaviour:` commit that re-records only what it moves and names those builds and why; quick tier ✔ (`python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`); gate and full: lead batch.

## Pitfalls
- **Record nothing before phase 4d step 8 has merged** (the lead says when); then merge master in and record once.
- A picture must tile: a shape that crosses an edge wraps. No cracked, broken or jawed skull: it shows as a pattern when the tile repeats.
- Layout numbers go in [`styles/texture_sheet.json`](../../../../../../styles/texture_sheet.json) or the recipe, not in code ([`AGENTS.md`](../../../../../../AGENTS.md), "Architecture conventions").
- A theme row or recipe change needs the gallery regenerated; its test is slow, so the quick tier does not catch it.

## Result
✔ 9b14e178 · 568 passed (the tomb tests by name); quick ✔ 6127 passed; batch `b9accc1c`: gate 889 passed, full 8578 passed, 1 failed (a tree timing test, passes alone)
