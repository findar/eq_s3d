# 4 — A replaced wall shows in both exports

Index entry: [`tasks.md`](../tasks.md) task 4.

## Goal
[S-466-Req-3](../requirements.md#s-466-req-3) end to end, the clause of [phase 4c's "Done when"](../../../../../REARCHITECTURE.md#phase-4c-texture-sheets-from-packs) that asks for a test, not a look: a build pointed at a pack with one replaced wall texture shows it in the `.glb` and the `.eqg`.

## Done when
- [x] `python -m pytest tests/test_pack_sheet_build.py -q`: a sheet pack written in `tmp_path` holds one 256 px `dungeon_wall.png` that no provider would draw (a known pattern). A small dungeon of no theme (`dungeon_wall`) is built with `EQ_S3D_PACKS` naming the fixture pack and that pack, and exported with its `.glb`:
  - the `.eqg`'s `dungeon_wall.dds` decodes to that picture;
  - the `.glb`'s image for the `dungeon_wall` material is that picture;
  - every other texture entry of the `.eqg` has the bytes of the same build with no sheet pack;
  - the sidecar names the pack for `dungeon_wall`.
- [x] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- The setting reaches a build through `core.env`; set it with `monkeypatch.setenv`, and clear `builder._SHELVES` and the texture caches, or another test's packs leak in.
- Take the build with no pack from `shared_results` in [`tests/conftest.py`](../../../../../../tests/conftest.py) if one fits; this test's own build is new by nature (a build with a pack no other test reads).
- The page's preview may scale or re-encode a picture; compare the pixels the `.glb` carries, not its bytes.

## Result
✔ a90554ee · 5843 passed; gate and full: lead batch
