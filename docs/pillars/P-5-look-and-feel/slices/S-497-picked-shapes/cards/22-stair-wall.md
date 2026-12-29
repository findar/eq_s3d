# 22 — The wall beside a stair is laid level

Index entry: [`tasks.md`](../tasks.md) task 22.

## Goal
[P-5-425](../../../OPEN.md#p-5-425), found by [the second blind look](../../../../../acceptance/RESULTS-2026-12-27-blind.md#what-the-checker-proved). The low stone wall beside a stair (task 11's rail) has its stones sheared along the slope, its coping squeezed about 7 to 1, and its foot dropping 2 u in steps over the wall's bricks.

## Done when
- [x] A sloped stone rail, beside a stair or along a bridge, has its body in level courses cut by the slope at top and foot. Every stone coping, level or sloped, shows on its sides and ends a plain slice at the stones' own scale. Beside a stair the foot follows the stair's own line.
- [x] A test in `tests/test_rails.py` over every stone rail of the look's temple and sanctum, a sanctum with stair walls and a bridge: no upright face whose two picture directions are under 75 degrees apart, or differ in scale over 1.5 to 1. It fails without the change.
- [x] Stills before and after from the points of `z02_05` and `z02_10` in `output/blind/look2/key.json`, looked at.
- [x] The corpus, the room recordings and the byte pins, each case that moves explained; `python scripts/tier.py quick`.

## Pitfalls
- Timber rails stay byte for byte. A level body keeps its one course; only the picture on its two ends changes.

## Result
Stair walls `7b2896fe`, then every stone rail in the next `Behaviour:` commit on the branch · `test_rails.py` 56 passed; the quick tier ran on `7b2896fe` (7218 passed); gate and full: lead batch.
