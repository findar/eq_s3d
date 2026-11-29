# 2 — Cliff openings stand tall for their width

Index entry: [`tasks.md`](../tasks.md) task 2. [S-36-Req-2](../requirements.md#s-36-req-2), [S-36-Req-4](../requirements.md#s-36-req-4). Open item [P-7-39](../../../OPEN.md#p-7-39).

## Goal
A giant's or dragon's cliff opening is as tall for its width as stock's: the scarp's face is scaled to the race's Mouth.

## Finding (step 35 task 12)
- Giant and dragon cliff openings are 200-300 u wide and 65-86 u tall (height over width ~0.3; stock p10 0.48, p50 0.61). The scarp's ~110 u face caps them (`SCARP_STEP`, `SCARP_RISE` in `generators/wilderness/matrix.py`).

## Done when
- [ ] The scarp's face height is scaled from the race's Mouth (the area layer reads the plan's race, as the host size does); cliff openings' height over width at or over 0.48 for every race over seeds 1-20 at 12 rooms (table in the commit body); Rock_Cover over the Tunnel kept.
- [ ] Task 1's Tunnel bar still holds; the scarp stays walkable round (the gate's bowl check passes).
- [ ] Byte changes only for hosts with a scarp; quick tier; `-m gate` and the full suite alone at close.

## Pitfalls
- A taller face is a bigger cliff in the area: check it in the map's Way in layer and say what wasn't eyeballed.

## Result
✔ 0a1c0c9 · 4676 passed (gate 750)
