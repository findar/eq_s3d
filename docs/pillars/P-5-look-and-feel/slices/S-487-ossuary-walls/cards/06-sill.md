# 6 — A sill of long slabs, two bricks to a slab

Index entry: [`tasks.md`](../tasks.md) task 6.

## Goal
The ledge under the bone walls reads as part of the tomb's masonry, as the ledge of a real stone alcove does. It was seven bricks on edge, squashed flat, and read as a fence. It becomes long straight slabs, flush with the wall, each two bricks long, with clean joints, on an ordinary grout line. A joint of the sill falls over the middle of a brick, never on the grout below it.

## Done when
- [x] `python -m pytest tests/test_texture_structure.py tests/test_texture_sheet.py tests/test_tag_materials.py -q` passes: the slabs are two bricks long, and on a built room every joint, on every wall from corner to corner, is over the middle of a brick, for each of the three positions the brick's joints take from course to course.
- [x] A trim whose sheet block names no `walls`, and a wall with no courses, are laid as before.
- [x] Two `Behaviour:` commits: the picture and its size, then the shift. Each names the builds it moved and why; the shift's shows that no vertex position, face or flag changed.
- [x] Every slow test that pins a tomb build passes, run by name; the gallery is regenerated; `python scripts/material_snapshot.py --check` is clean.
- [x] Look 487.4 is in [`docs/acceptance/LOOKS.md`](../../../../../acceptance/LOOKS.md); quick tier ✔; gate and full: lead batch.

## Pitfalls
- [`generators/mesh/rooms.py`](../../../../../../generators/mesh/rooms.py) is held by phase 5. Only `_band_walls` is open to this task, and only for the shift.
- Layout numbers go in [`styles/texture_sheet.json`](../../../../../../styles/texture_sheet.json) (`ossuary.sill`), not in code. How far a course steps along comes from the wall's own bond.
- The tile is laid about 24 times as wide as it is tall, so detail painted across it shows as streaks.

## Result
✔ 76bf57e9 · 570 passed (the tomb tests by name); quick ✔ 6146 passed; batch `b9accc1c`: gate 889 passed, full 8578 passed, 1 failed (a tree timing test, passes alone)
