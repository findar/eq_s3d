# 1 — What a build draws with no setting

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-501-Req-1](../requirements.md#s-501-req-1), [S-501-Req-2](../requirements.md#s-501-req-2), [S-501-Req-5](../requirements.md#s-501-req-5) and [S-501-Req-6](../requirements.md#s-501-req-6).

## How it is today
Read on 2026-12-25:

- `builder.pack_folders()` answers the fixture pack (Props only), or the folders `EQ_S3D_PACKS` names. `asked_pack(name)` puts one committed pack before them, and holds for the spec and the build. With no name it does nothing, and only the build is given packs (`builder.py`, `with texture_packs(pack_sheets())`).
- `factory.get_provider` asks the packs first, then the stock library (`_library_pick` finds a picture for nearly every room surface), then our own recipe. A few recipe families (`CRAFTED_FAMILIES`) go before the library.
- So `mine_delve_wall`, `warren_wall` or any name a theme will get in [step 496](../../S-496-theme-materials/tasks.md) draws a stock picture today, with the painted pack or without.

- A dungeon with a race names its materials after it (`goblin_fortress_wall`), and no pack has such a name. So with the painted pack asked for by name, a dungeon of any of the ten races draws 0 to 1% of its rooms' and passages' surfaces from it. With the race's word taken off the name it would be all of them (130 plans, every race and theme, 2026-12-25).
- Three themes have a tint, and a whole dungeon of theirs is named by it: `lava_wall`, `ice_wall`, `water_wall`. As one part (District) of a dungeon they are named by the theme, `lava_forge_wall`, `ice_keep_wall`, `sunken_ruin_wall`, which the pack doesn't know. So a forge that is one part of a dungeon draws none of its painted pictures.
- A worn part's name (`temple_abandoned_wall`, `lava_forge_ruined_floor`) finds the painted picture of the plain name. But `recipes.resolve` takes the wear word for a theme it doesn't know and falls back to set stone, whatever the theme.

## Done when
- [x] With no setting, `packs/painted_all` is read after any pack the build is asked for and any `EQ_S3D_PACKS` names: a named pack's picture wins, the painted ones fill the rest. Props come from where they come from today. The pack's name is one constant beside `FIXTURE_PACK`.
- [x] The spec and the build see the same packs, inside `asked_pack` or out of it. A test plans and builds one temple with plain calls and with `asked_pack("painted_all")`, and every entry of the two archives is the same. It fails on master.
- [x] A room surface of a dungeon that no pack paints draws our own recipe, the fallback one too, and never a stock picture. Cities (`conformance.theme_for`), Sites, wilderness ground and liquids keep the order they have. A test over every theme, and over `mine_delve_wall`, `warren_wall`, `war_city_wall` and `cave_ceiling`, holds it.
- [x] A race's material that no pack names takes the picture its plain name has: `packed.find` looks for the whole name first, by all its rules, then for the name without the race's word (`semantics.set_race` knows it). The texture scale a race has (`builder.material_density`) stays. A test over every race and every material the painted pack fills holds it, and one that a raced wall's band and panels lie on the painted courses (`matched_layout`). A goblin's fortress and a giant's temple, built with no setting, are looked at.
- [x] A part named by a theme with a tint (`Theme.tint`, `ai/themes.py`) finds the tint's picture where the pack has none under its own name, also with a race's word or a wear word in the name. A test over the three themes, every surface the pack paints for the tint, two races and both wear words; it fails on master.
- [x] `recipes.resolve` takes the wear words (`packs.sheets.VARIANTS`) off a name that has no entry of its own, so a worn part draws its theme's recipe, in the worn colour it is asked for. A test over every theme and both words; it fails on master.
- [x] `texture_mode("procedural")` still draws no pack. `texture_mode("library")` still draws the stock pictures, so the default pack stays out of it; a pack asked for by name still wins, as today.
- [x] No server or test process mixes them: the texture cache's key already holds a pack's `token`; `_walls` and `matched_layout` hold it too. A test builds a default zone, then a `library` one, then the default again, and the first and last are the same.
- [x] The corpus: every city and wilderness case is unchanged, but for those with a dungeon in them. The commit body lists the changed cases in two groups: pictures only, and pictures and shape, with the reason for the shape (a band or a panel laid on the painted courses). Any change that is neither is explained, or it is a bug.
- [x] Each test whose pin moved is re-pinned, not loosened; a test about the stock library asks for it by name (`texture_mode("library")`).
- [x] The twelve random zones, built with no setting, are the zones `--pack painted_all` builds: the same entries, theme by theme. They pass the walk gate.
- [x] How long a build takes before and after, for one medium dungeon, is in the commit body.
- [x] One `Behaviour:` commit; `python scripts/check_commits.py master..HEAD` is clean. Quick tier under the lock, once, after [task 2](02-words.md). Gate and full: lead batch.

## Pitfalls
- `factory.py` must not import `builder.py`. What the default packs are can live in `textures/packed.py`, read once, and be the value `_build_packs` has when nobody has set it.
- The gate and the corpus have never walked the painted courses' bands. A gate failure is a real one: report the seed.
- `scripts/equiv.py` blanks `EQ_S3D_PACKS` for every case; that now means the painted pictures.

## Result

✔ affbd357 (pins 653cd5fa) · quick 6402 passed, its 17 failures re-recorded or updated and rerun green; gate and full: lead batch
