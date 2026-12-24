# 1 — A real skull and tight bone ends on the three bone walls

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-487-Req-1](../requirements.md#s-487-req-1) to [S-487-Req-3](../requirements.md#s-487-req-3): the `bones` painter draws the new skull, packs bone ends tight, and lays the wall of skulls, the stacked wall and the wall set in mortar as chosen.

## Done when
- [ ] `python -m pytest tests/test_crafted_painters.py tests/test_texture_structure.py -q` passes: each of the three walls tiles on all four edges, no skull has a lower jaw, and the mortar wall's pillars run the tile's whole height.
- [ ] `python scripts/texture_brief.py --theme tomb --output <scratch>` twice: `structure/` the same bytes.
- [ ] Every slow test that pins a tomb build passes, run by name: `python scripts/heavy.py run -- python -m pytest tests/test_decor_builds.py tests/test_graph_drops.py tests/test_texture_gallery.py -q -n 0`, and any other `git grep -l tomb -- tests` finds with a pinned hash.
- [ ] `python scripts/texture_gallery.py` has regenerated the gallery, and `python scripts/material_snapshot.py --check` is clean after the re-record.
- [ ] A `Behaviour:` commit that re-records only what it moves and names those builds and why; quick tier ✔ (`python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`); gate and full: lead batch.

## Pitfalls
- **Record nothing before phase 4d step 8 has merged** (the lead says when); then merge master in and record once.
- A picture must tile: a shape that crosses an edge wraps. No cracked, broken or jawed skull: it shows as a pattern when the tile repeats.
- Layout numbers go in [`styles/texture_sheet.json`](../../../../../../styles/texture_sheet.json) or the recipe, not in code ([`AGENTS.md`](../../../../../../AGENTS.md), "Architecture conventions").
- A theme row or recipe change needs the gallery regenerated; its test is slow, so the quick tier does not catch it.

## Result
✔ 036f378b · 174 passed; quick ✔ 6127 passed (at 9b14e178); batch `b9accc1c`: gate 889 passed, full 8578 passed, 1 failed (a tree timing test, passes alone)
