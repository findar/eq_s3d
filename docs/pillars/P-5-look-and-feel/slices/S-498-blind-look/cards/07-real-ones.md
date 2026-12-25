# 7 — Stills of a real dungeon, and one way to choose a view

Index entry: [`tasks.md`](../tasks.md) task 7.

## Goal
[S-498-Req-6](../requirements.md#s-498-req-6): real dungeons are drawn by the same program as ours, from views chosen the same way. The lead's scratch scripts did both on 2026-12-25: `F:\Dev Projects\eq_s3d-scratch\leadcheck\stock\stock_still.py` (the loader) and `mkset.py` there (`views`). Port them; read, don't change them.

## Done when
- [x] `core/wld.py` reads which picture each face of a mesh wears: from the mesh's material list (fragment `0x31`) through the material (`0x30`), its texture reference (`0x05`) and texture (`0x04`) to the file name (`0x03`), with the material's render method. An invisible or see-through material says so. What the module gives today stays as it is.
- [x] `still.load_real(name)` gives a dungeon of the client's `<name>.s3d` as a `Zone`: faces turned as ours are, liquids named as liquids, see-through faces left out, no placed models. The folder comes from `EQ_PATH`. With none it raises an error that says what is missing.
- [x] A list of real dungeons in `analyzer/still.py`, each checked to load with every picture found: at least the twelve of [the trial](../../../../../acceptance/RESULTS-2026-12-25-control.md), and as many more as pass. A zone with an open sky, a town or a palace is not one.
- [x] `still.open_views(zone, rng, count)` chooses places by the ground alone, with no spec, so it works for both: a point on a dry floor, a roof over it, at least 15 u from the last, looking along the longest open line between 25 and 160 u. The same random stream gives the same views. `still.views` stays: other cards use it.
- [x] `tests/test_still.py`: `open_views` on a zone the suite already has (every eye over a floor, under a roof, the distances kept); and with `EQ_PATH` set, one real dungeon loads, its floors face up, and a still of it from its first view has no pixel that sees nothing. Without `EQ_PATH` that test is skipped, by the marker the suite uses for it.
- [x] A still of three real dungeons and three of ours, looked at. None is committed, and none is written outside your scratch folder.
- [x] Lint exits 0; `python scripts/check_parts.py` passes. Quick tier under the lock.

## Pitfalls
- A picture's file name in the archive is in lower case; in the fragment it may not be.
- The client's faces are wound the other way from ours (`flipped` in the scratch script).
- Old and new WLD versions differ in how a texture place is stored: `core/wld.py` already knows both.
- The names of the pictures that are water, slime or lava are in `WET` in `mkset.py` for the twelve; a new dungeon may have others.

## Result

✔ 1ba9ca5d · 6310 passed (quick ✔; gate and full: not asked for, no build changes)
