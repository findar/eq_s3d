# 17 — The last floors and the water, painted, and two faults mended

Index entry: [`tasks.md`](../tasks.md) task 17. The art pipeline's session paints and releases the pictures onto a branch of this repository; the lead merges it and records the corpus.

## Goal
[S-500-Req-16](../requirements.md#s-500-req-16): what a dungeon shows most of comes from the owner's art pipeline. Four floors are still drawn by our own code, each about a quarter of its dungeon's surface, the tomb's raw rock floor borrows its wall's picture, and the ruin's sea water is a bright blue net of ours. And [S-500-Req-6](../requirements.md#s-500-req-6): the painted rock has a dark smudge that comes round in level rows, named in 16 pictures of [the look for faults](../../../../../acceptance/RESULTS-2026-12-26-faults.md) and [the trial](../../../../../acceptance/RESULTS-2026-12-26-trial.md), always "when looking".

## Done when
- [x] Five candidates each, painted to the looks the owner picked on 25 December, laid out four by four and in a room: `temple_floor` (ochre sandstone slabs), `lava_floor` and `lava_rock_floor` (packed ash), `ice_rock_floor` (packed snow over rock), `water_floor` (dark wet slate, no blotches in rows). The same for `tomb_rock_floor`, which has no look yet, and `liquid_sea_water`.
- [x] Mended in place, with the rest of each picture as it was: the hatched smudge near column 75, row 173 of `tomb_rock_wall`, and the same patch in `dungeon_rock_wall` and `water_rock_wall`; the darkest marks of `cave_wall`, `lava_wall` and `mine_delve_wall`; the straight cuts in `craft_door_iron_wall`, `war_city_ceiling` and `war_city_wall`, and that wall's one bright plate.
- [x] A roof for the sunken ruin, `water_ceiling`, in the colour of its walls: brown brick over green walls read as another building's lid in five of twelve pictures. Five candidates.
- [x] The owner has picked and accepted ([task 18](18-last-picks.md)).
- [x] `packs/painted_all/`: `pack.toml`, the ledger and `SOURCE.md` name what is there, its count right; `python scripts/pack_ledger.py packs/painted_all` says `fresh` on every line; `python -m pytest tests/test_pack_textures.py tests/test_pack_ledger.py tests/test_theme_colours.py tests/test_texture_conformance.py -q -n 0` passes.
- [x] After the merge the lead records what moved in one `Behaviour:` commit, every difference a picture's, with a quick tier behind it.

## Pitfalls
- A picture's strength is the picked one, a contrast of 7.4 for laid stone; rock is quieter ([decision 16](../archive.md#decisions)).
- `release` empties the folder it writes to: release to a folder of its own and copy over.
- The pools are laid at 40 units a repeat ([task 15](15-floors-pools-rubble.md)): show the water at that size.
- A mended picture must keep its joints where they are: the mesh places carvings and plates by them.

## Result
✔ floors, water, ice wall and mended pictures `b98df54e` (quick 6915 passed), merged in `8813fa8b`; the roof and nine special liquids with six falls `a0524afc`, `fa02f597`, recorded in `d8a047f5` (quick 7074 passed), merged in `fdff20fa`; gate and full: lead batch.
