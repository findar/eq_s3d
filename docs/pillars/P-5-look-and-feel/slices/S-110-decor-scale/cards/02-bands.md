# 2 — Bands at stock scale

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-110-Req-2](../requirements.md#s-110-req-2). Measure the decor band sweep at stock scale; where a big Prop (NIHCHAIN803 at 24) can't fit a room, keep it out at the fit check rather than shrinking it; read a lid in the surveys only where stock zones have sky; map a Prop by a cut floor's edge to its room in the decor survey.

## Done when
- [x] Band sweep results before and after; Props refused for size counted; both surveys' lid reading tested on a generated zone and a stock dungeon.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ ce9bf4c3 197525c8 · quick ✔ 4065 passed; gate ✔ 815 passed; full ✔ 7317 passed (lead batch `90823c9a`; its 1 failure, `test_elevation_grade_cap`, was the master bug step 351 fixed, passed in lead batch `df5af516`). Bands pass before and after (per room median dungeon 3.60 → 4.00, city 6.75 → 7.75); 229 of 1231 first tries refused no spot, 170 by models 20 u or more, none shrunk; lid tested on city 11, dungeon 1, kurn and qeynos2
