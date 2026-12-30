# 10 — Hewn ceilings vary as the real ones do

Index entry: [`tasks.md`](../tasks.md) task 10.

## Goal
[S-505-Req-1](../requirements.md#s-505-req-1). The height of a room's ceiling varies by 0.21 to 0.54 of it in the real hewn zones (the wall survey's `ceil_spread`). Ours stood at 0.206, under the band and passing on the test's slack alone; the new mouths, which rise to the room's roof, take it to 0.191 and `test_walls_build.py::test_w11_built_zones_measure_like_their_stock_zones[hewn]` fails. About one hewn room in 27 has a level roof ([the archive's notes](../archive.md#notes)).

## Done when
- [x] The commit says how a hewn room's roof is drawn from the band in `rules/walls/hewn.toml` to the built mesh, and where the variation is lost: what the rule asks, what the outline gives, what the survey reads.
- [x] Mended there. The measure stands inside the band itself, near 0.25, not on the slack. The roofs stay large smooth slopes with a few falls: no new small facets, no steps, no more rough; `ceil_flat` stays in its band.
- [x] No headroom lost where a player walks: the walk gate's rule, and no roof below a doorway's head.
- [x] No test loosened and no band moved. Rough and built rooms' own rules stay; name what moves among them and why.
- [x] Stills of six hewn rooms picked by a fixed rule, before and after, looked at one by one, on one sheet.
- [x] `test_walls_build.py` passes whole, with the slow files that read roofs. The corpus, the room recordings and the pins, each case that moves explained; `python scripts/tier.py quick`.

## Result

✔ fe6863493 · quick 7233 passed, the six slow files passed; gate and full: lead batch
