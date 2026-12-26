# 3 — No lone peak in a rock floor or roof

Index entry: [`tasks.md`](../tasks.md) task 3. Last commit on task 1's branch, then the branch's quick tier.

## Goal
[S-500-Req-3](../requirements.md#s-500-req-3). `add_relief` in [`generators/outline.py`](../../../../../../generators/outline.py) limits how steep each edge is, not how far a point stands over all its neighbours. On long edges that lets one floor point rise 5.7 u alone, and one roof point hang 8 u below the rest, a cone with a sharp tip.

| Where to see one, in a dungeon built with `--rooms 16 --pack painted_all` | Seed | Place |
|---|---|---|
| A tent in the warren's floor | 1718275279 | `room_3`, near x 287, y 55 |
| A cone in the war city's roof, marked at once | 1337736133 | `room_8`, near x 165, y -239 |

## Done when
- [x] A small named function pulls a lone point back, and `add_relief` calls it after the loop that limits steepness and before `_cap_fans`, once for the floor and once for the roof:
  - **a point inside the room** (all its edges shared by two cells) is held against the plane that fits its neighbours best, by least squares, read at the point itself. A floor point is at most 1.5 u over it, a roof point hangs at most 3 u under it;
  - **a point on a wall**, roof only, hangs at most 3 u further than its furthest-hanging neighbour.
- [x] It only lowers a floor and only raises a roof. It is repeated with the steepness loop until nothing changes. 1.5 and 3 are two named constants beside `MAX_GRADE`.
- [x] `tests/test_relief.py`, each failing on master:
  - with `outline._noise_01` replaced by a field with one high point among low ones, no inside point of the floor stands more than 1.5 u over its neighbours' plane, and no roof point hangs more than 3 u past it;
  - on a wall, no roof point hangs more than 3 u past its furthest neighbour.
- [x] A plain slope, at every grade up to `MAX_GRADE`, comes out as it went in: a test holds it. ("Over the mean of its neighbours" was tried and bent 1145 of 1176 such points; the plane bends none.) One kind of wall point may move: a room's low corner on a long edge, which a roof's slope hangs more than 3 u past its furthest neighbour; it stops at exactly that. Measured, not promised: 2 of 360 cases in the test, at most 0.59 u; 169 of 17,280 over 40 rooms and 24 directions, at most 1.42 u; the worst all at grade 0.45.
- [x] The warren roofs' test (`test_a_warrens_race_roofs_rise_and_fall`) asks a least share of 0.24, not 0.25: a lone cone's tip no longer counts towards it.
- [x] Over the twelve random zones, in the commit body: how many points moved (11 of the floor in 7 rooms and about 110 of the roof were expected on the first look's zones), the mean height of each room's floor and roof before and after, and no walk gate retry that wasn't there before.
- [x] The two places above, before and after, looked at: a low mound, and a roof that sags. [`analyzer/still.py`](../../S-498-blind-look/cards/01-stills.md) draws them.
- [x] One `Behaviour:` commit. Then `python scripts/check_commits.py master..HEAD` is clean, lint exits 0, and one quick tier under the lock for the branch. Gate and full: lead batch.

## Pitfalls
- "At most 1.5 u over the highest neighbour" was tried for floors and does not work: two points make the tent together.
- A point with fewer than three neighbours, or with all of them in a line, has no plane: use their mean.
- A lower floor can let the roof fall a little further (`height - lift - min_head`): that is expected. Boulders and plinths stand on the floor's height, so they follow it down.
- A floor that banks up at a wall is wanted: floor points on a wall are not touched.
- A race's own roof (`lean`, `dome`, `race_roof`) goes through the same lines. If the rule flattens a shape that step asked for, say so and show it.

## Result

✔ cf55019b · quick ✔ 6495 passed (6491 in the run, four pins re-recorded and run again); gate and full: lead batch
