# 1 — Texture field

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-223-Req-1](../requirements.md#s-223-req-1). Add a Textures control (Default, Recipe, Library) and a `textures` URL key; the build takes it as its texture provider choice, the env override still winning when set; a room edit or reroll keeps its parent's choice.

## Done when
- [x] A dungeon and a city built from the page with Library and with Recipe, their GLBs' textures named; the URL key round-trips; the env override still wins; the server and web tests; `cd web; npx vite build`.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- `docs/LESSONS.md`: movement keys suppressed while typing in a field. Step 219's archive has the modes.

## Result
✔ d5b00e62 · quick ✔ 4353 passed; gate ✔ 815 passed; full ✔ 7317 passed (lead batch `90823c9a`; its 1 failure, `test_elevation_grade_cap`, was the master bug step 351 fixed, passed in lead batch `df5af516`)
