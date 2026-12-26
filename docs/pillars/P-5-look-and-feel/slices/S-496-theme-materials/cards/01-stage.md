# 1 — A stage for the candidates

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
The first half of [S-496-Req-2](../requirements.md#s-496-req-2): the art session can paint a set of pictures for one of the four themes and see it on that theme's own built dungeon, before anything in the project changes.

What each theme is, from its own file's words. The last column is a start, not an order: the ideas are the art session's.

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
- [x] For each theme a theme file `candidates/<theme>.toml` in this slice: the theme's own file with `colours_hold = "every zone"` and `[[surfaces]]` rows for wall, floor and ceiling, and a frieze and a panel where the wall is laid. A row's family says how a picture is laid and how large it is, so it is chosen for what the place is, not for how our own generated picture looks. Where a theme can be two kinds of place (a mine of bare rock, or one lined with planks), it has a second file, `<theme>_2.toml`.
- [x] `candidates/stage.py`, run from the root of the repository, has three commands:
  - `build <theme file>` builds that theme's zone (one seed a theme: 16 rooms, medium, graph, no props) and lists every material name it asks for, with its family and where its picture comes from: the pack, and under which name, or our own generator;
  - `brief <theme file> --output <folder>` writes the artist's brief for it, as [`scripts/texture_brief.py`](../../../../../../scripts/texture_brief.py) does for a theme;
  - `sheet <theme file> a=<folder> b=<folder> ... --output <png>` draws today's row and one row for each folder of pictures: the same built room, the same rock room and the same corridor from the same three points ([`analyzer/still.py`](../../S-498-blind-look/cards/01-stills.md)), then the set's pictures flat, with large letters. A folder's picture goes before the pack's of the same name. A name the zone asks for that a folder doesn't have is printed. A row may name a theme file of its own.
- [x] Every zone passes the walk gate and has no gap, and every name a row gives resolves to that row (`generators.textures.recipes.resolve`): the command fails if one doesn't.
- [x] Drawn smoothly, as the client and the web viewer do: each picture enlarged four times (bicubic) before it is drawn, the still drawn at twice its size and averaged down.
- [x] Tried from end to end on all four themes with two rows of stand-ins, accepted pictures of other themes in another colour: each shows on the surface it is named for. The report says where the four sheets are.
- [x] `candidates/README.md` tells the art session how to use it: the three commands, one worked example, and what each theme's zone asks for.

## Pitfalls
- The generator reads the themes from `ai.themes.THEMES_DIR`, once a process. Copy `rules/themes/` to your scratch folder, write the candidate over `<theme>.toml` there, then, before any generator is imported: `import ai.themes as T; T.THEMES_DIR = Path(<that folder>); T._kept.cache_clear()`. One theme file a process. The theme keeps its own name, since rooms, shape and light all go by it.
- `colours_hold` lays the mine's and the warren's zones anew, so today's row can't be today's build. It is a control file with that one line changed and no rows, its `<theme>...` names drawn with the plain `dungeon` picture each has today.
- `scripts/blind_look.py build` can't draw a candidate: it starts `main.py` in a process of its own.
- The branch must have [step 501's](../../S-501-painted-default/requirements.md) task 1, which says where a name's picture comes from.

## Result

✔ 3a594c65 · no test suite (nothing a test reads changes); lint and check_parts pass
