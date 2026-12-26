# The stage for the candidate sets (S-496)

Paint a set of pictures for one of four themes and see it on that theme's own built dungeon.
Nothing in the project changes: no build reads these theme files.

## The three commands

Run them from the root of the repository.

```
python docs/pillars/P-5-look-and-feel/slices/S-496-theme-materials/candidates/stage.py build <theme file>
python docs/pillars/P-5-look-and-feel/slices/S-496-theme-materials/candidates/stage.py brief <theme file> --output <folder>
python docs/pillars/P-5-look-and-feel/slices/S-496-theme-materials/candidates/stage.py sheet <theme file> a=<folder> b=<folder>[@<theme file>] ... --output <png>
```

- A theme file is one of the files in this folder; its name alone will do (`war_city.toml`).
  [`picked/`](picked) holds the four as they go into the project once the owner has picked: the
  theme's own file with the picked set's rows, and colours and words that say what its pictures
  show. A picture is accepted against the brief written from those.
- `build` builds the zone and lists each material name it asks for. A set is one
  `<material name>.png` for each name that starts with the theme's name, 256 x 256. A doorway
  frame (`..._doorframe_wall`) needs none: it is cut from its wall.
- `brief` writes the artist's brief, with a template picture for each name. It samples eight
  zones, so it may name a few materials the stage's one zone does not.
- `sheet` draws today's row and one row for each folder. It builds what is not built yet (about
  ten seconds a zone), a second theme file's zone too. A folder may also paint a name marked `*`
  below. A picture the folder lacks is named and drawn as the game would draw it: a rock roof or a
  frame from the folder's wall, anything else as the zone was built. A file no surface asks for is
  named too.

Built zones are kept in `output/theme_stage/` (`--zones <folder>` puts them elsewhere). A changed
theme file is built again by itself. After a change to the generator, delete that folder. Run one
`sheet` at a time, or give each its own `--zones`: two at once write over each other's rows.

The zone is built with our own pictures, and a folder's pictures are then put on it. The carved
band and panel sit where our own wall's courses put them, so keep the courses the brief's
templates show.

## A worked example

```
STAGE=docs/pillars/P-5-look-and-feel/slices/S-496-theme-materials/candidates
python $STAGE/stage.py brief war_city.toml --output output/theme_brief/war_city
(paint output/sets/war_city_a/war_city_wall.png, war_city_floor.png and the rest)
(paint output/sets/war_city_b/ for the iron plate: war_city_wall.png, war_city_floor.png, ...)
python $STAGE/stage.py sheet war_city.toml a=output/sets/war_city_a b=output/sets/war_city_b@war_city_2.toml --output output/picks/theme_war_city.png
```

In PowerShell the first line is `$STAGE = "docs/..."`.

Each sheet shows, from the same three points in every row: a built room (or the most built one),
a room with rock walls (in the mine and the warren, a second room), a passage, and the set's
pictures flat.

## What each theme's zone asks for

One zone a theme: seed 12345, 16 rooms, medium, graph layout, no props. Sizes are the units one
picture covers. Names marked `*` are not part of the set: the pack already paints them, or they
are liquids and door casings that the zone draws itself.

| Theme file | Name | Family | Units |
|---|---|---|---|
| `mine_delve.toml`: bare picked rock | `mine_delve_wall` | cave_rock | 24.1 |
| | `mine_delve_floor` | earth | 28.1 |
| | `mine_delve_ceiling` | cave_rock | 28 |
| | `water_rock_wall`, `water_rock_floor`, `water_rock_ceiling` * | cave_rock | 24.1, 28.1, 28 |
| | `liquid_water`, `liquid_lava` * | | |
| `mine_delve_2.toml`: lined with planks | `mine_delve_wall` | timber | 24.1 |
| | `mine_delve_floor` | earth | 28.1 |
| | `mine_delve_ceiling` | vault | 28 |
| | `water_rock_*`, `liquid_*`, `craft_door_casing_wall` * | | |
| `warren.toml` | `warren_wall` | earth | 24.1 |
| | `warren_floor` | earth | 28.1 |
| | `warren_ceiling` | earth | 28 |
| `war_city.toml`: big blocks | `war_city_wall` | dressed_stone | 24.1 |
| | `war_city_frieze_wall` (band), `war_city_panel_wall` (panel) | dressed_stone | 24.1 |
| | `war_city_floor` | cobble | 28.1 |
| | `war_city_ceiling` | vault | 28 |
| | `war_city_rock_wall`, `war_city_rock_floor`, `war_city_rock_ceiling` | cave_rock | 24.1, 28.1, 28 |
| `war_city_2.toml`: iron plate | `war_city_wall` | metal | 24.1 |
| | `war_city_floor` | cobble | 28.1 |
| | `war_city_rock_floor` | cave_rock | 28.1 |
| | `war_city_ceiling` | vault | 28 |
| | `craft_door_iron_wall` * | | |
| `corrupted_sanctum.toml` | `corrupted_sanctum_wall` | dressed_stone | 24.1 |
| | `corrupted_sanctum_frieze_wall` (band), `corrupted_sanctum_panel_wall` (panel) | dressed_stone | 24.1 |
| | `corrupted_sanctum_floor` | polished | 28.1 |
| | `corrupted_sanctum_ceiling` | vault | 28 |
| | `corrupted_sanctum_rock_wall`, `corrupted_sanctum_rock_floor`, `corrupted_sanctum_rock_ceiling` | cave_rock | 24.1, 28.1, 28 |
| | `liquid_water`, `liquid_slime` * | | |

The warren, both mines and the iron war city wear their wall on every room, so a set of theirs
has no rock wall. Today our own generator draws every name in the table except the three
`water_rock_*`, which the pack `painted_all` paints (`water_rock_wall.png`).

Today's row is today's build for the war city and the sanctum; for the mine and the warren, whose
zones a candidate lays anew, it is the theme with no surfaces of its own in the plain dungeon's
pictures. A sheet fails if a row's zone does not have today's three places.
