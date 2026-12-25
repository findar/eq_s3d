# 4 — Carvings shown whole

Index entry: [`tasks.md`](../tasks.md) task 4.

## Goal
[S-494-Req-4](../requirements.md#s-494-req-4), by [the design](../design.md#4-a-carving-that-loses-its-side).

## Done when
- [ ] One function says which part of a matched tile's picture is its carving: the brief's place when a pack painted the tile, the wall's own when we carve it. The brief and the mesh both read it.
- [ ] The place on the wall is still the painted wall's (`matched.layout`), and the piece's UVs show the carving's own part of the picture. A frieze's rows go the same way.
- [ ] `tests/test_matched_walls.py`: for every panel and frieze picture in every pack under [`packs/`](../../../../../../packs), the part the mesh shows is the part the brief names, to one pixel. It fails on master for the wizard's lair and the tomb.
- [ ] [P-5-405](../../../OPEN.md#p-5-405): on the lair's drawn wall (`textures=recipe`) the panel's right side is at 187.5 of 256 and a joint of the course over it at 186.7. Say why `_off_the_perpends` lets that through, and fix it there. The place moves for that wall alone, or the body says which others.
- [ ] `panelpic.py` (copy it with `lib.py` from `F:\Dev Projects\eq_s3d-scratch\evaldraw\faults\`) shows the yellow box round the whole carving for the fortress, the temple, the tomb and the wizard's lair. Look at the picture.
- [ ] The twelve random zones, built with the change by a copy of `build.py` from `F:\Dev Projects\eq_s3d-scratch\evaldraw\`, all pass the walk gate.
- [ ] One `Behaviour:` commit with the corpus and pins re-recorded: only the cases `python scripts/equiv.py check` names, listed in the body with why each changed. `python scripts/check_commits.py master..HEAD` is clean.
- [ ] Quick tier under the lock: `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`. Gate and full: lead batch.

## Pitfalls
- The recipes draw a wall in a colour, and the joints are found by brightness: draw the brief's wall in the colour the brief used, or the place may differ by a pixel.
- Build a tomb with panels to check it: the random tomb has none.

## Result
