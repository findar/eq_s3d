# 4 — The glTF export

Index entry: [`tasks.md`](../tasks.md) task 4.

## Goal
[S-463-Req-3](../requirements.md#s-463-req-3), as [the plan's step 4](../../../../../REARCHITECTURE.md#phase-3-the-scene-at-the-builds-edge) lists it. Written from the scene, asked for by a flag of `main.py`, off by default.

## Done when
- [x] `python -m pytest tests/test_gltf_export.py`: axes and scale (a known point), the counts of lights, volumes and markers, the collision mesh's name and that it holds the solid triangles only, blend weights, PNG textures.
- [x] The Khronos validator reports no error on a dungeon, a city and a wilderness; its version and output summary go in the commit message.
- [x] Copied stock models are left out, and the export says how many.
- [x] `python scripts/equiv.py check --fast` passes with no re-record.
- [x] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- A copied stock model is `Model.kind == "prop"`. The safe point marker is where a player arrives; there is no other spawn marker.
- Run the validator from the scratch folder on F:, not as a dependency of the repo.
- Godot takes a node named with `-col` or `-colonly` as a collider: check the suffix against its import docs.
- A passable face (water's surface) is not collision.
- Say which EverQuest unit length was used for metres, and put the number in one place.

## Result
✔ `7e24e54f` · 6190 passed, and `tests/test_hygiene.py` with `--gltf` on its list; validator 2.0.0-dev.3.10: 0 errors, 0 warnings; gate and full: lead batch
