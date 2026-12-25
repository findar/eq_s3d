# 11 — Fix: a doorway's two sides step alike

Index entry: [`tasks.md`](../tasks.md) task 11.

## Goal
A stone doorway's frame is laid in long and short stones by turns, so its outer edge steps in and out up the side. In the fortress of look 483.1 (seed 1, 12 rooms, `room_2`) each doorway steps on one side only and is straight on the other. The two sides must step alike, course by course.

The cause, measured by the lead at `b9accc1c`: `_surround_doors` in [`generators/mesh/rooms.py`](../../../../../../generators/mesh/rooms.py) moves an outer edge on to a line the wall already has (`SURROUND_SNAP`), which narrows that side. A short stone's end is measured from the opening (`edge = inner + side_ * ws`), so on the narrowed side it lies past the outer edge and nothing is cut.

| Doorway of `room_2` | Side | Width, long course | Width, short course |
|---|---|---|---|
| south (y -238.3) | left | 6.54 u | 6.03 u |
| south | right | 5.97 u | 5.97 u: no step |
| north (y -140.0) | left | 5.71 u | 5.71 u: no step |
| north | right | 6.78 u | 6.03 u |

Approach: measure the short stone's end from the side's own outer edge, by one step the two sides share, so each side steps by the same amount whatever its edge was moved on to. Both sides straight is the fallback for a doorway where one side has no room to step.

Commit kind: `Behaviour:`, with the corpus re-recorded and the moved cases named. The lead gives the word to record: other branches record the same cases.

## Done when
- [ ] On every doorway with a stone frame, over one zone of each theme that has one, the two sides step in the same courses and by the same amount within 0.05 u, or neither steps: `python -m pytest tests/test_door_frame_sides.py -q`. The test fails on the old code.
- [ ] No sliver and no open seam is added beside a frame: `python -m pytest tests/test_walls_build.py tests/test_wall_texel.py tests/test_wall_uvs.py -q` and the frame tests that exist pass, and the walk gate passes on the test's zones.
- [ ] `python scripts/equiv.py check --fast` is all the same after the re-record.
- [ ] A short section for look 483.2 replaces 483.1's in [`docs/acceptance/LOOKS.md`](../../../../../acceptance/LOOKS.md): the same link, asking only about the doorway's two sides.
- [ ] The quick tier passes: `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`.

## Pitfalls
- The snapping is there to leave no thin strip of wall ([`docs/LESSONS.md`](../../../../../LESSONS.md#geometry--fields)): keep it. A step beside a snapped edge must not make a strip thinner than the rest of the code allows.
- The reveals inside the opening read `ctx.reveals`; they must still meet the jambs.
- The picture of a short stone stretches over the stone's own width: keep its scale on both sides alike.
- Pins it will move: most corpus cases with a stone-framed doorway, the recorded rooms in [`tests/fixtures/rooms/`](../../../../../../tests/fixtures/rooms), and pinned digests (`tests/test_decor_builds.py`, `tests/test_graph_drops.py`, `tests/test_export.py`). Name each one edited.

## Result
✔ c67809b7 · 459 passed (the new test and the pin files, on the merged tip); corpus 47 of 47 the same; quick, before the amend: 6170 passed, 2 failed (pins in `test_walls_mixed.py` and `test_material_names.py`, now recorded); gate and full: lead batch
