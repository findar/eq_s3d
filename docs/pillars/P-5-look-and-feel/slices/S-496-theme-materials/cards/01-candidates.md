# 1 — Five candidates a theme

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-496-Req-2](../requirements.md#s-496-req-2): something to pick from.

What each theme is, from its own file's words:

| Theme | It is | So |
|---|---|---|
| `mine_delve` | rough-hewn floor, ore dust, cart ruts; pick-scarred rock, timber props | rock and packed dirt, no paving |
| `warren` | packed earth, straw; a dug burrow, roots | earth all round, warmer and softer than a cave |
| `war_city` | battle-worn street stone, ash; fortified wall, scorch marks | big plain blocks, dark and sooty; heavier than the fortress |
| `corrupted_sanctum` | defiled flagstone, dark stains; blighted shrine stone, profane signs | a temple gone wrong: its shapes, in sick dark colours |

## How a theme's rows reach a room
Checked on 2026-12-25, one plan a theme (graph, 16 rooms, seed 12345):

- Only with `colours_hold = "every zone"` does a one-theme zone wear its theme's own names. That line also lays the mine's and the warren's zones anew (room sizes, corridor paths), so a candidate can't be held beside today's build of those two.
- **A laid wall family** (`dressed_stone`, `brick`, `flagstone`, `cobble`, `planks`, `plaster`) stays on built rooms only. Hewn and rough rooms move to `<theme>_rock_wall`: the shared rock, in the theme's own wall colour. That is all 16 of the warren's rooms, all of the mine's, 8 of the sanctum's 16 and 1 of the war city's.
- **Any other wall family** (`earth`, `cave_rock`, `timber`, ...) is the theme's own on every room, with the row's settings. So the mine and the warren need one of these, or their five candidates differ in the floor alone.
- **The roof.** A room with a natural wall takes the roof of its wall's set ([step 493](../../S-493-roofs-match-walls/design.md#the-rule)): the theme's ceiling row where the wall is the theme's own. A room with a laid wall shows the ceiling row only when its family is `vault`.
- **A frieze and a panel** are not rows: they are `frieze = "..."` and `panel = "..."` in the wall row's `params`, for `dressed_stone` and `brick` only, as in [`rules/themes/tomb.toml`](../../../../../../rules/themes/tomb.toml).

## Done when
- [ ] For each theme, five theme files, `candidates/<theme>_<a to e>.toml` in this slice: the theme's file with `colours_hold = "every zone"` and `[[surfaces]]` rows for wall, floor and ceiling. The five differ in more than a shade: in what the wall is, how it is laid, or how light and warm it is; the `[colours]` may change too. A comment line in each says its idea in ten words.
- [ ] Each is built as the theme itself, under the theme's own name, since rooms, shape and light all go by the name. A small driver in `candidates/` copies `rules/themes/` to your scratch folder, writes the candidate over `<theme>.toml` there, then, before any generator is imported: `import ai.themes as T; T.THEMES_DIR = Path(<that folder>); T._kept.cache_clear()`, and builds in that process with `plan_to_spec` and `ZoneBuilder`. One candidate a process, one seed a theme: 16 rooms, medium, graph. The five of a theme have the same rooms and corridors, and all 20 pass the walk gate.
- [ ] Every material a candidate means to show resolves to its row: `generators.textures.recipes.resolve(name)` gives the row's family, from the theme. The driver checks it and fails if one doesn't.
- [ ] One sheet a theme in your scratch folder: five rows, one a candidate, each with the same built room, the same rock room and the same corridor from the same three points ([`analyzer/still.py`](../../S-498-blind-look/cards/01-stills.md)), then its pictures flat. The letters are on the sheet, large. A sixth row shows today's pictures on the same zone: a control file with that one line changed and no rows, its `<theme>...` pictures drawn under the plain `dungeon` name each has today.
- [ ] Your report lists, for each theme, the ten words of each candidate and which you would pick and why. The lead shows the sheets to the owner.

## Pitfalls
- No candidate may look like another theme's set: hold each beside the fortress, the temple, the tomb and the cave.
- Classic EverQuest textures are dark, low in detail and quiet. Loud stripes and bright colours fail that.
- `scripts/blind_look.py build` can't draw a candidate: it starts `main.py` in a process of its own.
- Your branch must have [step 501's](../../S-501-painted-default/requirements.md) task 1, or a candidate is drawn with the stock library's pictures and shows nothing of its own.

## Result
