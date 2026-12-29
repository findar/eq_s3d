# 22 — The wall beside a stair is laid level

Index entry: [`tasks.md`](../tasks.md) task 22.

## Goal
[P-5-425](../../../OPEN.md#p-5-425), found by [the second blind look](../../../../../acceptance/RESULTS-2026-12-27-blind.md#what-the-checker-proved). The low stone wall beside a stair (task 11's rail) has its stones sheared along the slope, its coping squeezed about 7 to 1, and its foot dropping 2 u in steps over the wall's bricks.

## Done when
- [x] The body's courses lie level and are cut by the slope at top and foot; the coping wears its own strip along the slope, at the size a level rail's has; the foot follows the stair's own line.
- [ ] A test in `tests/test_rails.py`, over the temple of the look (seed in `output/blind/look2/zones/temple/*/v1/*.spec.json`) and a sanctum: no upright frame-stone face whose two picture directions are under 75 degrees apart, and none whose scale differs over 1.5 to 1 between them. It fails without the change.
- [x] Stills before and after from the points of `z02_05` and `z02_10` in `output/blind/look2/key.json`, looked at.
- [x] The corpus, the room recordings and the byte pins, each case that moves explained; `python scripts/tier.py quick`.

## Pitfalls
- Level rails and bridges' rails stay byte for byte.

## Result
`7b2896fe` · quick 7218 passed; gate and full: lead batch. Open: the second item holds for stair walls only (sanctum seed 2, as the look's sanctum has none); a sloped bridge rail's stones still lean, which the pitfall keeps byte for byte.
