# 2 — The pack provider

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-466-Req-3](../requirements.md#s-466-req-3) and [S-466-Req-5](../requirements.md#s-466-req-5), as [the plan's step 3](../../../../../REARCHITECTURE.md#phase-4c-texture-sheets-from-packs) gives it and [`design.md`](../design.md#the-pack-provider) fits it to the factory: a material a sheet pack names is drawn from its image, a liquid's frames become its loop and a wear variant takes its own picture or the plain one. The library is untouched (task 3 moves it).

## Done when
- [x] `python -m pytest tests/test_pack_textures.py -q`, on a sheet pack written in `tmp_path`:
  - a material the pack names draws its picture, pixel for pixel, with Texture_Mode `pack`; every other material draws the same bytes as with no pack;
  - `texture_mode("procedural")`, `texture_mode("placeholder")` and `EQ_S3D_TEXTURE_PROVIDER` draw no pack picture;
  - a variant material takes its own picture, or the plain one when the pack has none;
  - a liquid with `frames` packs its loop: its `.txt` and every frame in the `.eqg`, `Texture.frames` in the scene;
  - an image for a frieze, panel or doorway frame material wins over the carve; a pack wall with none is carved as a library wall is;
  - two builds in one process with different packs don't share a cached picture;
  - the sidecar's Texture_Manifest names the pack and file of a `pack` material.
- [x] A build reads sheets from the packs `builder.pack_folders` names, with or without Decor.
- [x] `python scripts/check_parts.py` is clean, with no new line in its known list.
- [x] `python scripts/equiv.py check --fast` passes with no re-record; quick tier ✔; gate and full: lead batch.

## Pitfalls
- The provider makes pixels and wraps them in DDS (`rgba_to_dds`), as every provider still returns DDS; the builder and the chain go to pixels in phase 5 (design, "Where the plan and the code differ").
- The factory is in the `generators` part and may not import `builder`. The builder hands the build's sheets to the factory for its thread, as `texture_mode` does.
- The cache keys (`factory._cache_key`, `_walls`) take the provider's name; with packs they need the pack and picture too, or a server that builds twice hands one build the other's art.
- Loading a pack measures every model. Reading sheets for a build with no Decor should not load models it won't place.
- `painted_flips` makes loops only for `procedural` liquids today; a pack's loop goes through the same `.txt` and frame files.
- `builder.pixel_art`: `pack` pictures are drawn smooth, `library` ones sharp.

## Result
✔ ea13ce97 · 5841 passed; gate and full: lead batch
