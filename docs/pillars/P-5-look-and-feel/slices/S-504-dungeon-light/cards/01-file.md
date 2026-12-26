# 1 — The file lights a room as the page does

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-504-Req-1](../requirements.md#s-504-req-1) and [S-504-Req-2](../requirements.md#s-504-req-2). What to write, and why, is in the [design](../design.md#what-we-write).

## How it is today
Read on 2026-12-26:

- `exporters/eq/__init__.py` `_zon` writes `ZonLight(light.name, *light.position, *light.colour, light.radius)`: the scene's own name, place and colour. `entries` writes no `.lit`.
- `exporters/gltf/__init__.py` `lights` takes the scene's colour as sRGB and makes it linear. The page's sidecar has it as it is, and the page reads it as linear light. So the glTF's lamps are more strongly coloured than the page's.
- `generators/export.py` `export_archive` copies a build's archive under another short name: `ter_<name>.ter` becomes `ter_<short>.ter`, and every other file but the `.zon` keeps its name.
- The page's light is in `web/src/scene.ts`: `SKY_INDOOR` with the three sky lights' colours and places, `ZONE_LIGHT_INTENSITY` and three's window for a lamp with decay 0, `lavaPoolLights` and its `LAVA_` numbers (decay 2), and `INDOOR_ZONE_TYPES`.

## Done when
- [x] **The sum.** A new module, `exporters/eq/light.py`, gives the stored light of a mesh where it stands. In linear light, at each vertex with unit normal `n`: `(ambient x 1.1 + max(0, n . sun) x sun x 0.45 + max(0, n . fill) x fill x 0.25) / pi`, plus for each lamp `colour x 2.0 / pi x max(0, n . way) x (1 - (distance / radius)^4)^2`, plus each lava pool as `lavaPoolLights` has it, from the scene's volumes, with no limit on how many. Then sRGB, clipped to 255, alpha 0. A vertex of a material that glows is white. No Python loop over vertices, and at most 2 s on a dungeon of 40 rooms.
- [x] **The files.** A dungeon's archive has `ter_<name>.lit` beside `ter_<name>.ter`, and `<object name>.lit` for every object it places (its model's vertices, turned, scaled and moved as the object is). `to_scene` marks the world model of a dungeon (`spec.zone_type == "dungeon"`) with a new key in `extras["eq"]`, `sky`: `"indoor"`, and `scene/__init__.py`'s table has its row. A scene without it gets no `.lit`. The names are in lower case.
- [x] **An Export keeps the light.** The terrain's `.lit` is renamed with its `.ter`: a dungeon exported as another short name has `ter_<short>.lit`, and no file of the old name (`tests/test_export.py`).
- [x] **The lamps.** Every zone's are written at `(-y, x, z)` with their colour coded to sRGB, named `LIT_<name>` where the light is stored and `LIB_<name>` where it isn't. One function does it and links the design. `core/zon.py`'s `ZonLight` says which frame its numbers are in, and the scene's `Light.colour` that it is linear light.
- [x] **glTF.** `lights` writes the scene's colour with no decoding. `LIGHT_PER_METRE` is lowered so that a room's floor under its lamp is as bright as before, and its comment says from what: over the lamps of a built temple, tomb and cave, the mean of the brightest channel times the strength stays within 5% of today's.
- [x] **The format check** (`analyzer/rof2check.py`) fails a `.lit` that isn't `EQGP` or whose count isn't its mesh's vertex count, inside the checks it has: the terrain's in `ter_roundtrip`, an object's in `zon_model_ref`.
- [x] **Tests** in `tests/test_file_light.py`, each failing before the change:
  - a lamp at (10, 20, 5) is written at (-20, 10, 5), and a dungeon's lamps, turned back, stand inside their rooms;
  - a lamp of (0.5, 0.1, 0.02) is stored as its sRGB code;
  - with no lamp, a level floor's corner is (95, 94, 99) within 2 and a level roof's (43, 50, 61) within 2; with one lamp over a floor, a corner under it and one at half its reach have the sum above, worked out in the test by hand; every alpha is 0; a lava surface's corners are white;
  - each `.lit` of a built dungeon with a ladder has the count of its mesh, and the format check fails one that is a colour short;
  - a city's and a wilderness's archive has no `.lit`, and their terrain is what it was;
  - the numbers of the sky, the lamps and the lava are the page's: the test reads them out of `web/src/scene.ts`.
- [x] Docs: `docs/LESSONS.md`, "File formats", has three short facts with a link to the design: where a zone's stored light is and what a terrain gets without it; what the third letter of a lamp's name does; a lamp's place is a quarter turn from the mesh. Its entry on the version 1 `.zon` stays.
- [x] The whole corpus is recorded again, and for every case the commit says what moved: the `.zon` everywhere, and the new `.lit` files in a dungeon. Terrains, pictures, plans and room recordings don't move.
- [x] Lint exits 0, `python scripts/check_parts.py` passes, and the quick tier runs once, under the lock.

## Pitfalls
- Many tests read a lamp's place, name or colour out of the `.zon` and compare it with the spec (`tests/test_generators.py`, `tests/test_decor_builds.py`, `tests/test_site_decor_builds.py`). Read it back in the test through one helper that the new test file has too. Don't loosen a test.
- An archive has more entries now: a test that lists or counts them says so for a dungeon.
- The mesh the exporter gets is in full width and the `.ter` in 32 bits. The order of the vertices is what counts.
- The scene's lamps are the finished list (the rooms', the entryway's, the Props' and the fill lights). The page picks the nearest eight at a time; the file takes all of them.

## Result

✔ 44549a11 · quick ✔ 6696 passed, 1 failed: `tests/test_texture_control.py` held a stone frame to "library"; mended, its file 17 passed. The slow files that read the change: 337 passed; gate and full: lead batch
