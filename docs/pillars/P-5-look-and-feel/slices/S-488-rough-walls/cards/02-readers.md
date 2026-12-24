# 2 — Decor reads a leaning wall

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-488-Req-6](../requirements.md#s-488-req-6), before any wall leans ([`design.md`](../design.md#what-reads-a-wall)):

- `_wall_faces` in [`generators/room_context.py`](../../../../../../generators/room_context.py) reads a leaned piece of wall from its line at the foot, where today it skips a triangle that stands on three plan points.
- `_on_wall` in [`generators/builder.py`](../../../../../../generators/builder.py) allows a wall prop the extra move the lean at its spot calls for, and still drops a prop that overhangs a short piece.

## Done when
- [x] On a small made-up wall with a knee moved in 2 u, the context gives the same wall faces as on the upright one: a new test in `tests/test_room_context.py`; `python -m pytest tests/test_room_context.py -q` passes.
- [x] On the same wall, a torch above the knee stands flush with the leaning face and is not dropped, and one past the end of a short piece still is: a new test beside the ones for `_on_wall`; `python -m pytest tests/test_decor_builds.py -q -k wall` passes.
- [x] No build changed: `python scripts/equiv.py check --fast` is all the same. If a build moves, some wall leans a little already: leave that part out, say so in the Result, and it goes into task 3.
- [x] The quick tier passes: `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`.

## Pitfalls
- Tests it will move: [`tests/test_decor_builds.py`](../../../../../../tests/test_decor_builds.py) pins `WALL_MOVE < 3.0` and the drop of a prop whose wall is 3 u off. Keep `WALL_MOVE` as it is for an upright wall, so the pin stands; if it can't, say why. The recorded rooms in [`tests/fixtures/rooms/`](../../../../../../tests/fixtures/rooms) should not move in this task; if one does, stop.
- `generators/decor/placement.py` has a number set just under `WALL_MOVE` and says so in its comment. It isn't owned here: read it, and report if it must move.
- `wall_seams` in [`generators/transitions.py`](../../../../../../generators/transitions.py) reads upright faces only, and [`tests/test_transition_rules.py`](../../../../../../tests/test_transition_rules.py) builds zones for it. Check whether a leaned face drops out in a way that hides a seam, and put the answer in the Result for task 3.

## Result
✔ 50716852 · quick ✔ 6165 passed; batch `b9accc1c`: gate 889 passed, full 8578 passed, 1 failed (a tree timing test, passes alone). For task 3: `wall_seams` never drops a leaned face and a doorway's seam stays whole, but a seam in an inside corner of 75 degrees or more can read shorter; `BEND_DEPTH` in `placement.py` stays as it is ([decisions 9 to 11](../archive.md#decisions))
