# 2 — Shelves with one upright, and their structure

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-487-Req-4](../requirements.md#s-487-req-4): the shelved bone wall has three tiers, thin planks and one upright a tile, with bones and skulls laid between uprights. `generators/textures/structure.py` gives it a structure, its boards and upright `kind` 4 (wood), and [`docs/BRIEF_FORMAT.md`](../../../../../BRIEF_FORMAT.md) names that kind.

## Done when
- [ ] `python -m pytest tests/test_crafted_painters.py tests/test_texture_structure.py -q` passes: no bone or skull piece touches the upright's columns, and the shelves' file holds `kind` 4 only on boards and upright.
- [ ] No other family's structure file gains `kind` 4.
- [ ] Every slow test that pins a tomb build passes, run by name: `python scripts/heavy.py run -- python -m pytest tests/test_decor_builds.py tests/test_graph_drops.py tests/test_texture_gallery.py -q -n 0`, and any other `git grep -l tomb -- tests` finds with a pinned hash.
- [ ] `python scripts/texture_gallery.py` has regenerated the gallery, and `python scripts/material_snapshot.py --check` is clean after the re-record.
- [ ] A `Behaviour:` commit that re-records only what it moves and names those builds and why; quick tier ✔ (`python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`); gate and full: lead batch.

## Pitfalls
- **Record nothing before phase 4d step 8 has merged** (the lead says when); then merge master in and record once.
- A picture must tile: a shape that crosses an edge wraps. No cracked, broken or jawed skull: it shows as a pattern when the tile repeats.
- Layout numbers go in [`styles/texture_sheet.json`](../../../../../../styles/texture_sheet.json) or the recipe, not in code ([`AGENTS.md`](../../../../../../AGENTS.md), "Architecture conventions").
- A theme row or recipe change needs the gallery regenerated; its test is slow, so the quick tier does not catch it.

## Result
✔ cca70cb1 · 125 passed; quick ✔ 6127 passed (at 9b14e178); batch `b9accc1c`: gate 889 passed, full 8578 passed, 1 failed (a tree timing test, passes alone)
