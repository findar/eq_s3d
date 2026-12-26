# 1 — A pack names one liquid, and says how large it is

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-503-Req-2](../requirements.md#s-503-req-2), and the size of [S-503-Req-1](../requirements.md#s-503-req-1). No build changes: no pack names a liquid yet.

## How it is today
Read on 2026-12-25, on the code step 501 leaves:

- The materials are `liquid_lava`, `liquid_water` and `liquid_slime`. `liquid_looks.apply_liquid_looks` points the texture of the last two at the zone's own liquid (`liquid_sea_water.dds`, `liquid_blood.dds`). Green slime is the material's own name. Water has no liquid of that name: a theme that says nothing has `liquid_dark_water`.
- `builder.paint_name` gives the name our own painter goes by, from the texture. The packs are asked first and by the material's name (`_draw_textures`, `painted_flips`, `texture_manifest`, `pack_baseline`).
- `assign_texel_densities` sizes room surfaces only. A liquid has no size of its own, so the mesh lays it at 100 units a repeat.
- A shaft's falling water is a material of its own, `liquid_waterfall`, drawn as `liquid_<water>_fall`. The mesh asks for it while it builds (`liquid_looks.fall_material`), and it takes the pool's size.
- The artist's brief reads plans, not builds, so it asks for `liquid_water` in every theme and for no fall.

## Done when
- [x] **By what it is drawn as.** The packs are asked for the liquid a material is drawn as, by its texture's name. Where none has it, for the material's own name, but only where that is no liquid of its own: `liquid_water` in a pack fills any water nobody has painted, and `liquid_slime` is green slime and nothing else. One function beside `paint_name` says so, and all four places ask it.
- [x] **How large.** A liquid's entry in `[textures]` may have `repeat = 40`, the units one repeat of its picture covers: a number, over 0 and at most 200. `packs/sheets.py` reads it and names a wrong one; `scripts/check_pack.py` refuses it on anything but a liquid; `packs/__init__.py` has it in its table and its example. A liquid drawn from such a picture is laid at that size. Every other liquid stays at 100.
- [x] **Decided in every build.** The size goes with the picture, so a zone saved with one and built again with other textures is laid for what it draws now. A fall takes the size of its own picture, not the pool's.
- [x] **Tests** in `tests/test_pack_liquids.py`, with a small pack made for them (dark water in two frames with a repeat, its fall, and green slime). Each fails before the change:
  - a cave's water and a fortress's slime come from the pack; a sanctum's blood and a ruin's sea water don't;
  - the pool's texture repeats every 40 units on the mesh, and every 100 when our own textures are asked for; the same after a rebuild from the saved zone;
  - the `.eqg` has the loop's frames and their list under the texture's own name, and the sidecar names the pack and the file.
  Use the smallest plan or a hand-made spec that has a pool, as [`tests/test_liquid_looks.py`](../../../../../../tests/test_liquid_looks.py) does.
- [x] **The brief** names a liquid by what it is drawn as, so each theme asks for its own, and asks for a water's fall where a plan has a water column (`CorridorSpec.shaft`). `python scripts/pack_ledger.py packs/painted_all` finds nothing stale or unasked. The liquid slot in [`styles/texture_sheet.json`](../../../../../../styles/texture_sheet.json) says how it is now: a loop, painted by us where no pack has it, its size the pack's to say.
- [x] `python scripts/heavy.py run -- python scripts/equiv.py check --fast` passes with nothing recorded. The commit is no `Behaviour:`.
- [x] Lint exits 0, `python scripts/check_parts.py` passes, and the quick tier runs once, under the lock.

## Pitfalls
- `tests/test_packs.py` and `tests/test_pack_textures.py` have packs that name `liquid_water`: that name must go on working.
- Wilderness lakes and a city's sewer are water too, and keep their pictures: nothing in this task is about dungeons alone.
- `texel_density` on a room surface is never decided twice (a density already set is left alone). For a liquid it is, so keep the two apart.

## Result
`2c103269` and the column-foot fix after it · quick 6434 passed, 7 xfailed (before the fix; no second run, the lead's batch covers it); after it 476 passed in the liquid, shaft and water tests, equiv 38 of 38; gate and full: lead batch.
