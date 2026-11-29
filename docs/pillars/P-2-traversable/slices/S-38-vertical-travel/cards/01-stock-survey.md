# 1 — Stock's vertical travel, measured

Index entry: [`tasks.md`](../tasks.md) task 1. [S-38-Req-1](../requirements.md#s-38-req-1), [S-38-Req-2](../requirements.md#s-38-req-2), [S-38-Req-3](../requirements.md#s-38-req-3). Open item [P-7-38](../../../../P-7-engaging/OPEN.md#p-7-38).

## Goal
Targets for rests and shapes come from stock, not taste.

## Done when
- [x] `scripts/stair_survey.py` reads stock dungeons (Classic-PoP `.s3d`/WLD first, then `.eqg`; `EQ_PATH`) and finds
      stairs: runs of near-horizontal treads stepping up 2-8 u. Per stair: total rise, rise per flight between landings
      (a tread at least ~2 player widths deep), riser height, tread depth, turn per landing (straight, switchback,
      spiral), and flooded vertical shafts (water volumes taller than wide joining floors) where it can see them.
- [x] Results for at least 20 stock dungeons in the commit body: p10/p50/p90 of rise per flight and of riser height,
      shape shares, and any water shafts named by zone. If a `vertical` block in `styles/dungeon.json` is warranted,
      it is added and read nowhere yet (tasks 2-3 read it).
- [x] Quick tier.

## Pitfalls
- Stock stairs are often ramps with stepped art: report both, and say which the survey counts.

## Result
✔ 870ea8d · 3385 passed
