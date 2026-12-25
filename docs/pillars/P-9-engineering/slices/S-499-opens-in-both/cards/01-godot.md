# 1 — Every theme walked in Godot by a script

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-499-Req-1](../requirements.md#s-499-req-1): `scripts/godot_walk.py` builds one dungeon a theme, opens each in Godot with no window, walks it, and says what is wrong.

## Done when
- [x] `python scripts/heavy.py run -- python scripts/godot_walk.py --name <run> [--themes ...] [--jobs 4]` does all of it and exits 1 if any theme fails:
  1. builds one dungeon a theme with `main.py generate ... --gltf` (graph, 16 rooms, medium, the painted pack, no decor), its seed made from the run's name and the theme's (`seed_of` in [`scripts/blind_look.py`](../../../../../../scripts/blind_look.py));
  2. copies the [`godot/`](../../../../../../godot) project to `output/godot/<run>/`, puts the exports in its `zones/`, and has Godot import them (`--headless --import`);
  3. runs `godot/check.gd` on each, and prints one row a theme.

  Godot's program is `--godot <path>` or the variable `EQ_S3D_GODOT`; with neither, it says where to get 4.8 and exits 2.
- [x] A row has: errors and warnings Godot printed while importing and opening it (0); drawn surfaces with no picture (0); how many lights; whether the body stands on a floor at the start; rooms reached of rooms expected; whether the long walk arrived; the seconds it took.
- [x] **Rooms reached.** `check.gd` makes a walking map (a navigation mesh) from the export's own solid mesh, for a body of the player's size and step ([`godot/player.gd`](../../../../../../godot/player.gd)), and asks for a way from the start to a point on each room's floor. A room is reached when the way ends within 1 m of the point.
- [x] **Rooms expected.** The Python side works them out from the build's spec: every room the start is joined to without a ladder, a drop taken upward, or a swim. The commit body names the fields it goes by. It also gives each room its point: a place a player can stand, by `analyzer.still.stand`, not the middle, which may be a pit or a pillar.
- [x] **The long walk.** The body itself then walks to the farthest room reached, by the engine's own physics, arrives within 1.5 m, and never falls more than 2 m below the way.
- [x] `tests/test_godot_walk.py`, under 20 s and with no Godot: the rooms expected and their points on a dungeon the suite already builds, and how a result is read (a warning, a missing picture, a room not reached each fail their row).
- [x] The twelve themes, run name `godot1`: the table goes in the commit body. A theme that fails is not worked around: your report gives the fault, where it is, and which file you think causes it. The lead opens a task for it.
- [x] [`godot/README.md`](../../../../../../godot/README.md) says how to run it, in three or four lines.
- [x] Lint exits 0; `python scripts/check_parts.py` passes; `python -m pytest tests/test_godot_walk.py tests/test_gltf_export.py tests/test_hygiene.py -q -n 0`. The quick tier runs on GitHub, on the merge.

## Pitfalls
- With no window nothing is drawn, so a picture can't be judged by eye here: read each surface's material for its picture. The solid mesh (`collision-colonly`) has none, and is not drawn.
- Godot can print an error and still exit 0: read its text.
- An export is in metres with Y up: (x, y, z) of a spec becomes (x, z, -y) times 0.3048 ([`exporters/gltf/__init__.py`](../../../../../../exporters/gltf/__init__.py)).
- Water and lava are not solid: a pool's bed is. A way that wades is fine; one that needs a swim up is not expected.
- Nothing of Godot's (its cache, `.import` files, a `.glb`) goes into git: work in `output/`.

## Result

✔ 30bebf7a · 50 passed; godot4, godot5, godot6 at 0.15 m: every expected room reached and every long walk arrived in all 36 dungeons built; 2 gave the walking map's edge warning, which no longer fails; godot6's ice_keep needed a second seed
