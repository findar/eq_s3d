# 1 — The file lights a room as the page does

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-504-Req-1](../requirements.md#s-504-req-1) and [S-504-Req-2](../requirements.md#s-504-req-2). What to write, and why, is in the [design](../design.md#what-we-write).

## How it is today
Read on 2026-12-25:

- `exporters/eq/__init__.py` `_zon` writes `ZonLight(light.name, *light.position, *light.colour, light.radius)`: the scene's own place and colour.
- `_ter` writes version 2 unless the mesh has a blend, a second UV or a colour (`wide`), and a version 3 vertex with no colour of its own is `0xFFFFFFFF`. `extras["eq"]["version"]` says which version the build asked for (`--ter-version`, 2 by default).
- `exporters/gltf/__init__.py` `lights` takes the scene's colour as sRGB and makes it linear. The page's sidecar has it as it is, and the page reads it as linear light. So the glTF's lamps are more strongly coloured than the page's.
- The page's indoor sky is in `web/src/scene.ts`: `SKY_INDOOR` (ambient 1.1, sun 0.45, fill 0.25), the colours and places of the three lights where they are made, and `INDOOR_ZONE_TYPES`.

## Done when
- [ ] **Place.** Every zone's lamps are written at `(-y, x, z)`. One function does it, and says why in a line that links the design. `core/zon.py`'s `ZonLight` says which frame its numbers are in.
- [ ] **Colour.** A lamp's colour in the file is the scene's coded to sRGB, times 0.7. The scene's `Light.colour` is linear light, and its docstring says so.
- [ ] **The corners.** A dungeon's terrain (`spec.zone_type == "dungeon"`, not an outdoor dungeon) is version 3 whatever version was asked for. Each vertex's colour is the page's indoor sky on a surface that faces along the vertex's normal, coded to sRGB, with alpha 0: `sky(n) = (ambient x 1.1 + max(0, n . sun) x sun x 0.45 + max(0, n . fill) x fill x 0.25) / pi`, colours in linear light, the two directions from the page's own places for them. `to_scene` marks the world model with a new key in `extras["eq"]`, `even_light`, and `scene/__init__.py`'s table has its row. A scene without it is written as today. A mesh with a colour of its own keeps it.
- [ ] **glTF.** `lights` writes the scene's colour with no decoding. `LIGHT_PER_METRE` is lowered so that a room's floor under its lamp is as bright as before, and its comment says from what: over the lamps of a built temple, tomb and cave, the mean of the brightest channel times the strength stays within 5% of today's.
- [ ] **Tests** in `tests/test_file_light.py`, each failing before the change:
  - a lamp at (10, 20, 5) is written at (-20, 10, 5), and a dungeon's lamps, turned back, stand inside their rooms;
  - a lamp of (1, 1, 1) is stored as 0.7 each, one of (0.5, 0.1, 0.02) as 0.7 times its sRGB code;
  - in a small dungeon the terrain is version 3, a level floor's corner is (95, 95, 99) within 2, a level roof's (43, 50, 61) within 2, and every alpha is 0;
  - a city's and a wilderness's terrain is what it was;
  - the numbers of the sky are the page's: the test reads them out of `web/src/scene.ts`, as `tests/test_view_lights.py` does.
- [ ] The format check (`analyzer/rof2check.py`) passes on a dungeon, a city and a wilderness.
- [ ] Docs: `docs/LESSONS.md`, "File formats", has three short facts with a link to the design: a lamp's place in a `.zon` is a quarter turn from the mesh; the client uses light and pictures as stored; every terrain of the client's has light in its corners, in version 3's vertices or a `.lit`.
- [ ] The whole corpus is recorded again, and for every case the commit says what moved: the terrain and the `.zon` in a dungeon, the `.zon` alone elsewhere. Room recordings, plans and pictures don't move.
- [ ] Lint exits 0, `python scripts/check_parts.py` passes, and the quick tier runs once, under the lock.

## Pitfalls
- Many tests read a lamp's place or colour out of the `.zon` and compare it with the spec (`tests/test_generators.py`, `tests/test_decor_builds.py`, `tests/test_site_decor_builds.py`). Turn it back in the test through one helper that the new test file has too. Don't loosen a test.
- Tests that pin a terrain's bytes or its version for a dungeon (`tests/test_walls_mixed.py`, `tests/test_decor_builds.py`, `tests/test_hygiene.py` and others) get a new pin, with a line that says why.
- `exporters/eq/read.py` reads a terrain back and `generators/to_scene.py` takes a vertex colour that isn't white for a tint. A zone read back from its archive must not come out tinted.
- `generators/decor/`, `analyzer/still.py` and the walk gate read the terrain too: version 3's vertex is 44 bytes, and `core/ter.py` reads both.

## Result
