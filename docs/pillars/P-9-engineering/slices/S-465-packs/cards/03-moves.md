# 3 — The door names and the EverQuest model leave the stock code

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
The two moves [the plan's steps 5 and 6](../../../../../REARCHITECTURE.md#phase-4b-props-from-asset-packs) need first: `Pick`, `HALF_TURN` and the door-row naming leave `generators/doors.py`, and the EverQuest exporter offers a scene model as a `TerFile`, not only as bytes.

## Done when
- [x] `Move:` commits only; `python scripts/equiv.py check --fast` passes before each, with no re-record.
- [x] `generators/door_model.py` and `generators/sqlexport.py` import nothing from the stock door lookup.
- [x] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- The old names stay importable from `generators/doors.py` until task 5.

## Result
✔ 0c865216 · 5919 passed; gate and full: lead batch
