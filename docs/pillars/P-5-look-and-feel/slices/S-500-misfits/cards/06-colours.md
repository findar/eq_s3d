# 6 — The picked floors, and a temple's water

Index entry: [`tasks.md`](../tasks.md) task 6. First on its branch, before [task 11](11-cut-frame.md).

## Goal
[S-500-Req-4](../requirements.md#s-500-req-4)'s floors and [S-500-Req-8](../requirements.md#s-500-req-8), as the owner picked them ([decision 9](../archive.md#decisions)). The sheets' floors were made by our own painters ([`candidates/colours.py`](../candidates/colours.py)), so a build can draw the same ones. It was tried in memory on 2026-12-25: with the settings below the temple's and the forge's floors come out as on the sheet, the ruin's and the ice keep's nearly so.

Drawn by today's recipes alone they are wrong: grading pulls every colour toward the average dungeon's, and turned the slate bright green and the snow dark blue.

## Done when
- [x] **Three settings, in a commit of their own that changes no build** (`python scripts/heavy.py run -- python scripts/equiv.py check --fast` passes with nothing recorded):
  - `mean = [r, g, b]` in a recipe row's `params`, for any family: the mean colour of what is drawn. `recipe_rgb` paints the family in that colour, grades it as today, then scales each channel until the picture's mean is that colour (`with_mean` in `candidates/colours.py`, four rounds). `parse_recipes` takes it for every family (today it refuses a parameter the family doesn't list) and holds it to three whole numbers from 0 to 255. A row without it is drawn as before, to the byte.
  - `damp` on `flagstone`, 0 by default: how much darker its damp patches are. With a random generator of its own (`seed + 1`), so that at 0 nothing else moves: `d = clip((fbm(own, base_period=3, octaves=4) - 0.5) * 4, 0, 1)`, and the picture times `1 - damp * d`.
  - `bare` on `ice`, 0 by default: how strongly rock shows through in patches. Its own generator again: `t = clip((0.40 - fbm(own, base_period=5, octaves=5)) * 3.5, 0, 1) * bare`, and the picture goes toward a `cave_rock` picture (scale 10, strata 0.1, crack 0.6, in the colour times 0.36, 0.44 and 0.54) by `t`. Make the patches read as the sheet's do: dark, cracked rock, not smudges.
- [x] **The four floors.** Each theme's `[colours.floor]` takes the mean as its `rgb`, and words that fit:

  | Material | Rows | Family and params | `mean` |
  |---|---|---|---|
  | `temple_floor` | `temple.toml` | `polished`: look `bedded`, accent 146, 108, 74, veins 0.5, layout `running`, block 72 by 48, no `color` | 112, 94, 68 |
  | `water_floor` | `texture_recipes.json` (theme `water`), `sunken_ruin.toml` | `flagstone`: slab 128 by 64, grain 0.2, jitter 0.1, relief 0.1, joint 4, damp 0.35 | 42, 53, 49 |
  | `lava_floor` | `texture_recipes.json` (theme `lava`), `lava_forge.toml` | `earth`: mottle 0.3, grain 0.7, pebbles 0.05 | 62, 49, 42 |
  | `ice_rock_floor` | `texture_recipes.json`: four new rows, themes `ice_rock`, `ice_keep_rock`, `ice_keep_abandoned_rock` and `ice_keep_ruined_rock` (the wear word stands before `_rock`, where `_unworn` doesn't look) | `ice`: fractures 0, sheen 0, bare 0.7 | 161, 169, 179 |

  No other theme's rock floor moves, and the ice keep's paved floor and its `[colours.floor]` stay.
- [x] **The water.** `rules/themes/temple.toml`: `water = "lake_water"`. The temple's row in `test_each_zone_draws_its_own_liquids` says so. New in `tests/test_liquid_looks.py`: the first frame of every dungeon theme's water and slime is no lighter than 58 (Lab), the ice keep let off by name (60.9; a real ice dungeon's water is 73.4). On master it fails for the temple alone (71.6).
- [x] **`tests/test_theme_colours.py`, new**, with the pictures a build draws, over plans of 16 rooms, seeds 1 to 3 (a rarer wall shows in few rooms):
  - every theme, as the game's first dungeons are: floor and wall within 12 in hue and 41 in lightness (Lab), roof and wall within 12 in hue. Hue here is how far apart the two mean colours are in Lab's a and b, as the requirements count it (the ruin's 27), not the degrees that `hue_gap` in `candidates/colours.py` gives: by those the ice keep's paved floor and the roof over two of the tomb's walls fail too. A theme whose floor or wall is grey (a colour strength under 5) is held in lightness only. The wizard's lair is let off the hue rule by name, with the reason ([decision 4](../archive.md#decisions)). So is the roof over the sunken ruin's laid rooms (`water_ceiling` over `water_wall`), 14 to 15 apart: nobody picked a roof, and this task changes none. It fails on master for the temple and the sunken ruin, by name;
  - each of the four floors is drawn with the mean in the table, to 2 levels a channel;
  - a tint and its theme (`lava` and `lava_forge`, `ice` and `ice_keep`, `water` and `sunken_ruin`) have the same family and params for floor, wall and ceiling. Nothing notices today when only one of the two rows is changed.
- [x] **A worn part.** `temple_ruined_floor` and `lava_forge_abandoned_floor` draw their theme's picked floor ([step 501's task 1](../../S-501-painted-default/cards/01-default.md) makes that so), and so does `ice_keep_abandoned_rock_floor` (by its own row above): one line of the test.
- [x] **The painted pack.** `temple_floor`, `water_floor`, `ice_rock_floor`, `lava_floor` and `lava_rock_floor` come out of `packs/painted_all/` in the commit that changes them: picture, `[textures]` line, ledger entry, and the count in SOURCE.md. The last goes because no forge asks for it any more: ash is no masonry, so `_apply_look` leaves it in the rough rooms too. `python scripts/pack_ledger.py packs/painted_all` then finds nothing stale or unasked. Nothing is typed into the ledger. Two tests read these pictures as the pack's, and change with them: the last lines of `test_a_build_packs_the_pictures_the_loop_and_names_the_pack` in `tests/test_pack_textures.py` (a forge's `lava_floor` is our own now, and nothing else in that build is the default pack's), and in `tests/test_pack_setting.py` `test_one_part_of_a_tinted_theme_draws_the_tints_pictures` (water and lava have no floor in the pack any more).
- [x] `python scripts/material_snapshot.py` and `python scripts/texture_gallery.py` are run again; `tests/test_texture_gallery.py` passes.
- [x] The judged forge (graph layout, 16 rooms, seed 1787743069), a temple, a ruin and an ice keep are built with no setting: each passes the walk gate and `analyzer.closed.closed_report` finds no gap. Pictures of each before and after, from the sheets' places (`candidates/colours.py` has them), looked at beside the sheets in `output/picks/`.
- [x] One `Behaviour:` commit a theme, each with the corpus cases that moved and why; the water goes with the temple's. A forge's rooms get back a small rise in their floor (up to 4 u, in 8 of 16 rooms), because ash is natural ground: that is meant. `lava_floor` comes out of `LAID_FLOORS` in `analyzer/look_faults.py` with it, or the next blind look counts those rises as bent stone (5 of the judged forge's 16 rooms).
- [x] `python scripts/check_commits.py master..HEAD` is clean. The quick tier runs once, after task 11.

## Pitfalls
- `library.kind` still calls `lava_floor` built, by its old stock picture. Leave it: the rooms' sizes hang on it, and changing it would lay out every forge anew for nothing a player sees.
- `polished` takes a `color` param that beats the colour it is asked for: with `mean`, leave `color` out.
- A mine with the ice element wears `ice_rock_floor` in its dug passages. `DUG_GROUND` in `generators/wall_styles.py` lists the families a dug floor keeps, and `ice` is not among them: once that floor is `ice`, every edit that adds, joins, drops or resizes a room (`resize.redress`) renames it `ice_rock_rock_floor`, which is drawn as dark rock. Add `ice` to the list, and to `tests/test_theme_colours.py` a line that dressing such a mine a second time changes no name (`mine_delve`, element ice, 12 rooms, seed 1).
- Never edit `generators/textures/painters/liquids.py`: another session owns the liquids.

## Result

✔ 1cb4967a, 09085807, 4a8cc6d5, e262d818, 70202b4e · 556 passed (the files it touches), corpus 47 of 47, room recordings same; quick tier after task 11; gate and full: lead batch
