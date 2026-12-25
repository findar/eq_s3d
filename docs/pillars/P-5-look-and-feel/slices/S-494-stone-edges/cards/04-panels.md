# 4 — Carvings shown whole

Index entry: [`tasks.md`](../tasks.md) task 4.

## Goal
[S-494-Req-4](../requirements.md#s-494-req-4), its first half, by [the design](../design.md#4-a-carving-that-loses-its-side). [Task 8](08-bond.md) is the other half.

## Done when
- [ ] One function says which part of a matched tile's picture is its carving: the brief's place when a pack painted that tile, the wall's own when we carve it (`factory._matched_tile`). The brief (`brief.carving`) and the mesh (`_set_walls`) both read it.
- [ ] A piece keeps its place and its size on the wall (`matched.layout` of the wall as painted), and its four corners take the four corners of the carving. The two sizes differ a little, so the picture is stretched a little: by a few hundredths at most, and the commit body says how much for each set. A frieze's rows go the same way; its run along the wall doesn't change.
- [ ] `tests/test_matched_walls.py`: for every panel and frieze picture in every pack under [`packs/`](../../../../../../packs), the part the mesh shows is the part the brief names, to one pixel. It fails on master for the wizard's lair and the tomb.
- [ ] `panelpic.py` by [the measuring kit](../design.md#6-measuring) shows the yellow box round the whole carving for the fortress, the temple, the tomb and the wizard's lair. Look at the picture. The random tomb has no panel: build one that has (`--pack painted_all`), put it in place of your copy of that zone, and give its seed in the commit body.
- [ ] The twelve random zones, built with the change by [the measuring kit](../design.md#6-measuring), all pass the walk gate.
- [ ] One `Behaviour:` commit with the corpus and pins re-recorded: only the cases `python scripts/heavy.py run -- python scripts/equiv.py check` names, listed in the body with why each changed. `python scripts/check_commits.py master..HEAD` is clean.
- [ ] Quick tier under the lock: `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`. Gate and full: lead batch.

## Pitfalls
- The recipes draw a wall in a colour, and the joints are found by brightness: draw the brief's wall in the colour the brief used, or the place may differ by a pixel.
- A build in placeholder pictures must keep the painted build's geometry (`matched_layout`'s docstring): only texture coordinates change here.

## Result
