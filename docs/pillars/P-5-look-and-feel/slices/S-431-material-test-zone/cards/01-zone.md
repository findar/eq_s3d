# 1 — Material test zone

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-431-Req-1](../requirements.md#s-431-req-1), [S-431-Req-2](../requirements.md#s-431-req-2), [S-431-Req-3](../requirements.md#s-431-req-3). Build through the normal pipeline (a hand-made ZoneSpec with the rooms laid out, not a new geometry path), so the textures look exactly as they do in a generated zone. List the materials from the rules and the texture library, not a hand list. Use procedural textures by default (no API).

## Done when
- [x] A test lists every material the rules and library hold and checks the built zone uses each one (and no other); the zone walks 100%; `python scripts/material_test_zone.py --out <dir>` writes the `.eqg`, SQL, maps and GLB; a fake material added in a test shows up with no code change; the build takes under 5 minutes.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Don't touch the liquid sections of `generators/textures/` or `rules/` (another session owns liquids); read them only. Steps 429 and 430 own `generators/outline.py`, `generators/layout.py`, `generators/routing.py` and `generators/geometry.py`; don't edit them.

## Result
✔ 08572427 · quick ✔ 5602 passed; gate and full: lead batch; batch gate ✔ 855 passed (`727298d0`), full ✔ 7847 passed (`97fdeee4`)
