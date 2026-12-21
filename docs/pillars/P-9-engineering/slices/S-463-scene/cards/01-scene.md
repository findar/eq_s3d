# 1 — The scene, saved and loaded

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-463-Req-1](../requirements.md#s-463-req-1). The data classes of [the plan's scene](../../../../../REARCHITECTURE.md#the-scene) in a new `scene/` package, with `save(scene, path)` and `load(path)`. Arrays, not an object per vertex.

## Done when
- [x] `python -m pytest tests/test_scene.py`: a scene with one of everything saves, loads and compares equal, 64-bit positions to the last digit.
- [x] `python scripts/check_parts.py` passes with `scene` in `folders`; `scene` imports nothing of ours but `model`.
- [x] `python scripts/lint.py` type-checks `scene/` with no new finding, and `python scripts/build_pages.py` packs the folder.
- [x] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- No new dependency: the page runs this under Pyodide.
- The save format is ours and has a version number. No pickle: a scene file may come from someone else.
- List every `extras["eq"]` key in the package's docstring; task 2 fills them.

## Result
✔ 40ec9305 · quick ✔ 6186 passed; gate and full: lead batch
