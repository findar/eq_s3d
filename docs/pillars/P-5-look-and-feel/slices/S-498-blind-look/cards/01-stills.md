# 1 — Stills, and the shuffled set

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-498-Req-1](../requirements.md#s-498-req-1), [Req-2](../requirements.md#s-498-req-2) and [Req-3](../requirements.md#s-498-req-3): the scratch scripts that made the first look, turned into a module and a command.

They are in `F:\Dev Projects\eq_s3d-scratch\evaldraw\` (read, don't change): `build.py` (the zones), `draw.py` (`load`, `rays`, `stand`, `shot`, `spots`), `mkjudge.py` (the set and its key), `plant.py` (planted faults). They work; make them readable.

## Done when
- [ ] `analyzer/still.py`: load a built `.eqg`; find an eye point where a player can stand; draw a still of any size from a point toward a point; list a zone's views (each room from two ends, each corridor from one). Pure numpy and Pillow, no browser, no window. Each function's docstring says what it leaves out (ladders, doors, props, shadows).
- [ ] `python scripts/blind_look.py build --name <run>` builds one dungeon a theme into `output/blind/<run>/`: graph layout, 16 rooms, medium, the painted pack, no props, the seed made from the run's name and the theme's. `--themes`, `--pack` and `--jobs` (4 by default) as options. It names any zone the walk gate refused.
- [ ] `... draw --name <run>` writes the judges' folder: 11 pictures a zone, random views in four rooms and two corridors, named by zone and number only, zones and pictures shuffled. `key.json` goes beside that folder, not in it.
- [ ] One picture in ten has a planted fault, drawn from a changed copy of the mesh: a wall or roof face missing, a wall's picture stretched three times one way, or a roof in another theme's picture. The fault is in view, over at least 1% of the picture. The key says which and where.
- [ ] The same run name gives the same pictures, byte for byte.
- [ ] `tests/test_still.py`, on one small hand-made room: a still shows the wall it faces in that wall's colour; a missing face shows as void; `stand` refuses a point inside a solid. Under 5 s.
- [ ] Build and draw take under 4 minutes together on this machine, alone; the commit body gives both.
- [ ] Look at six of the pictures. Lint exits 0; `python scripts/check_parts.py` passes. Quick tier under the lock.

## Pitfalls
- Builds are heavy: run `build` through `python scripts/heavy.py run -- ...`.
- A back face is not drawn, so the eye sees through it, as in the client.
- `output/` is not tracked. Commit no pictures.

## Result

✔ aeb9a107 · 6232 passed (quick ✔; gate and full: not asked for, no build changes)
