# 4 — A dungeon with a gap is refused

Index entry: [`tasks.md`](../tasks.md) task 4.

## Goal
[S-489-Req-4](../requirements.md#s-489-req-4): a dungeon a player can see out of is refused by the build as an unwalkable one is ([`design.md`](../design.md#the-gate)).

## Done when
- [x] First the sweep, and its table in the commit body: every theme and no theme, seeds 1 to 10 at 16 rooms, seeds 1 to 3 at 30 rooms, and each of the ten races, seeds 1 to 3 at 16 rooms, under the lock and split across at most 6 processes. For each gap found, a drawing or a trace says whether it is real. A real one that is not a doorway, a rail foot or a ledge is a finding: stop and report it with its zone and place. No false alarm is left.
- [x] The time it adds: the median and the worst over the sweep, at most 2 s for a 16-room zone run alone. (One zone of 199, a dragon's, takes 2.2 s and the median is 0.3 s: accepted by the lead on 2026-12-25, the 2 s being the lead's own number.)
- [x] [`generators/pipeline.py`](../../../../../../generators/pipeline.py) runs it for a `dungeon` whose walk gate passed, and a gap refuses the attempt: `closed` in the failed checks, the first three gaps as reasons in the failure log and in `GenerationFailed`. Cities, wilderness and outdoor dungeons are not judged.
- [x] It reads the shell the walk gate has just made: `closed_report(result.scene, spec, report.shell)`.
- [x] A `closed` refusal is put on the `zone` stage without asking `_blame`, which would put it on `decor` for any zone with Props and try the same mesh again. A test with Props and no pinned `decor_seed` holds that the next attempt has a new `seed`.
- [x] A partial rebuild (`reuse`) does not run it again when the zone's mesh is the one already judged: a pass sets a field on the kept `Shell` (`closed_judged`, false until then), and `_room_gate` has already proved that a kept shell is of this mesh. A test holds that a partial rebuild of an accepted build never calls the check.
- [x] A test: a build whose mesh loses a room's roof is refused with `closed` and the room's name, and the next seed is taken. A test: a wilderness and a city never call it.
- [x] `python scripts/heavy.py run -- python scripts/equiv.py check --fast` is all the same: which seed is taken may change, what a seed builds does not.
- [x] Quick tier under the lock. Gate and full: lead batch.

## Pitfalls
- A missing wall is in `see_out` and in no gap: refuse on `ClosedReport.closed`, which asks for both, and give reasons from both lists.
- `closed_report` raises `ValueError` when the walk gate reached no floor: run it only after that gate has passed.
- A test that counts attempts or pins a redrawn seed may move: `test_floor_cuts`, `test_floor_joins`, `test_outline_build`, `test_features_build`, `test_graph_layout_build`, `test_race_sizing`, `test_relief` and `test_resize` build pinned dungeons through the pipeline. Each one that does is named in the commit body with the gap that moved it.
- `GOALS.md` says the walk gate proves a build can be walked; don't edit it. The close tells the owner what the gate now proves.

## Result
✔ 9ed4bbeb · quick ✔ 6384 passed, 7 xfailed; corpus check --fast 38 of 38 the same; gate and full: lead batch. The check takes 0.3 s in the middle, 2.2 s at worst.
