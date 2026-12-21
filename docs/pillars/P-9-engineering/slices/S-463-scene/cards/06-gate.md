# 6 — The walk gate and the maps read the scene

Index entry: [`tasks.md`](../tasks.md) task 6.

## Goal
[S-463-Req-4](../requirements.md#s-463-req-4). See [the design](../design.md#how-the-gate-moves). Positions narrowed to 32 bits, so the gate judges what ships.

## Done when
- [x] First, alone: a commit that makes `scripts/equiv.py` pass the build result to the gate; the full list passes with no re-record.
- [x] Then the `Move:`: the full list passes with no re-record, verdicts, walk detail and map files included.
- [x] `grep -n "PfsArchive\|from_file\|eqg_path" analyzer/traverse.py generators/pipeline.py` finds nothing on the gate's path.
- [x] `bowl_report` and `outdoor_dungeon_report` are in the part map as `validate` code that reads the scene.
- [x] The gate's own tests pass: `python scripts/heavy.py run -- python -m pytest tests/ -q -m gate`.
- [x] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- The outdoor gate also builds a ZON of its own, through `_gate_zon` in `generators/wilderness/build.py` and `ZoneBuilder._build_zon`: it reads the scene too.
- Pick Props and Sites out by `Model.kind`, not by the `decor_` and `site_` names. Climbs are matched on the upper-case `OBJ_LADDER`, and a scene model's name is lower case.
- The corpus sees a changed verdict, not a check that stopped looking ([step 461's archive](../../S-461-safety-nets/archive.md), decision 16): run the gate's tests before the commit, and plant a fault or two.
- The shell cache is keyed on TER bytes: the build passes them in, or every partial rebuild is slow.
- A model's positions are 32-bit in the archive too: narrow them as well as the zone's.

## Result
✔ 6c824e59, 07833687, 71b78483 · corpus 57 of 57 the same · gate ✔ 889 passed, 10 xfailed · quick ✔ 6186 passed; full: lead batch
