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

## Done when
- [ ] For each theme, five theme files, `candidates/<theme>_<a to e>.toml` in this slice: the theme's file with `[[surfaces]]` rows for wall, floor and ceiling (a frieze and a panel where the wall is laid), and `colours_hold = "every zone"`. The five differ in more than a shade: in what the wall is, how it is laid, or how light and warm it is. A comment line in each says its idea in ten words.
- [ ] Each loads as a theme of its own through the setting `EQ_S3D_THEMES`, under the name `<theme>_<letter>`, and builds the same dungeon as the theme at one seed: 16 rooms, medium, graph. All 20 pass the walk gate.
- [ ] One sheet a theme in your scratch folder: five rows, one a candidate, each with the same room and the same corridor from the same two points ([`analyzer/still.py`](../../S-498-blind-look/cards/01-stills.md)), then its pictures flat. A sixth row shows the theme as it is today. The letters are on the sheet, large.
- [ ] Your report lists, for each theme, the ten words of each candidate and which you would pick and why. The lead shows the sheets to the owner.

## Pitfalls
- No candidate may look like another theme's set: hold each beside the fortress, the temple, the tomb and the cave.
- A dug theme's rooms wear the set's rock where their walls are hewn or rough: draw a room that shows it.
- Classic EverQuest textures are dark, low in detail and quiet. Loud stripes and bright colours fail that.
- `EQ_S3D_THEMES` adds a folder of themes; read [`ai/themes.py`](../../../../../../ai/themes.py) first.

## Result
