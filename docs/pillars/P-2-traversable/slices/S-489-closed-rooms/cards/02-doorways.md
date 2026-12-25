# 2 — The two doorway faults

Index entry: [`tasks.md`](../tasks.md) task 2.

**Starts when** [step 488](../../../../P-5-look-and-feel/slices/S-488-rough-walls/tasks.md)'s task 4 is on master: both re-record the corpus.

## Goal
[S-489-Req-3](../requirements.md#s-489-req-3): no doorway leaves a gap. Both faults are traced and both fixes are proven in memory: [`design.md`](../design.md#the-two-doorway-faults). Two `Behaviour:` commits, one a fault, in that order.

## Done when
- [x] Fault A: `_add_rough_leg` lays a y-running leg's roof from `(a1, p1, h1)`. A test in `tests/test_closed.py` or `tests/test_rough_corridors.py` lays a leg with a widened mouth in all four directions and holds that the roof is as wide as the floor at both ends of each piece; it fails on the old line.
- [x] Fault B: the wall over a door is closed where the roof crosses the door's top, by a small named function with a docstring. A test holds the four cases of a sloping roof over a door (above at both ends, above at one, below at one, below at both), built by hand; the two middle ones fail on the old code.
- [x] The twelve zones again, like for like: run `F:\Dev Projects\eq_s3d-scratch\evaldraw\build.py` from your worktree's code into a folder of your own (it names the main checkout and its output folder at the top: copy it and change both), then the check of task 1 on each. No gap at any doorway, no place that sees out, and all twelve pass the walk gate. The before and after counts go in the commit body.
- [x] The two filed sightings are closed: a tomb of 12 rooms at seed 6, `room_1` ([P-5-410](../../../../P-5-look-and-feel/OPEN.md#p-5-410)), and a goblin warren at seed 1, `room_3`'s south doorway ([P-5-378](../../../../P-5-look-and-feel/OPEN.md#p-5-378)).
- [x] A test holds it on real builds: `tests/test_closed.py` runs the check on zones the suite already builds (through `shared_results`), at least four themes, and finds no doorway gap. No new build unless none fits; say which are used.
- [x] Re-recorded in the same commit as the change that moved it: the corpus (`python scripts/equiv.py record --force <case>...` for the cases `check` names, no others), the room fixtures and any golden or pinned count. The commit body lists every case that moved and says why it did, and says that no case failed its gates.
- [x] `python scripts/check_commits.py master..HEAD` is clean.
- [x] Quick tier under the lock, as in [task 1](01-check.md). Gate and full: lead batch.

## Pitfalls
- Only those two functions of the held files are open to you. If a gap needs another one, stop and say so.
- Look at the whole diff of a re-recorded case before you keep it: only faces at doorways may change. A layout, a prop or a floor that moved means something else broke.
- The wall's picture runs on over the door: keep the `uv` rule of the faces beside it, or a seam shows.
- An `ossuary` room dresses its walls after this code ([`generators/mesh/rooms.py`](../../../../../../generators/mesh/rooms.py), the banding at the top of the file): check a tomb's bone room over a door too.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): a patch on `generators.geometry` doesn't reach the moved code; commit message from a file in your worktree.

## Result
✔ f2cc10b9 · quick 6251 passed, 7 xfailed; gate and full: lead batch. No doorway gap in the twelve dungeons or the two sightings, and none sees out. Left for task 3: 1 gap in the fortress (ledge slit), 3 in the tomb and 10 in the wizard's lair (post feet). Not at a doorway, also task 3's: 3 at pit bends in the P-5-378 warren. 24 dungeons nobody had built, on seeds drawn after the branch was done: all walk, 29 gaps from 128, every one a wall's foot of task 3. The real-build test makes four builds of its own, since no shared one keeps its scene.
