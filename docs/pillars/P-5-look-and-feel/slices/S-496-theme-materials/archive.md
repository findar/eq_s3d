# Archive — S-496 Four themes get their own stone

## What landed

| Task | Commit | What |
|---|---|---|
| 1 | `3a594c65` | A stage that puts a candidate set of pictures on a theme's own built zone |
| 5, 2 | — | Five painted sets a theme, 20 in all, and one picked for each |
| 6 | `b062a2f0` | The pack takes the four picked sets |
| 3 | `9645ad5f`, `fd574869`, `2c658004`, `82b8a046` | The mine (coal seam), the warren (scooped clay), the war city (riveted iron, grey setts) and the corrupted sanctum (ash-grey shrine stone) draw their own stone |

## Decisions

1. Opening (2026-12-25): the candidates are theme files, not pictures alone, so the owner picks what a build draws and nothing has to be copied by eye afterwards.

2. Rock rooms need no new code (2026-12-25): `<theme>_rock_wall` is the shared rock in the theme's own wall colour, so a theme with a laid wall still has rock of its own shade. A theme that is dug all through gets a wall that is not laid.
3. The sets are painted before the pick, not after (the lead, 2026-12-25). As first planned the owner would have picked from generated pictures and again from painted ones, and in between four themes would have lost the plain set's painted pictures. A worker makes a stage that puts any set of pictures on the theme's own built zone; the art session paints the five.

4. A candidate's timber or metal wall is not natural rock, so its roof shows only with a `vault` ceiling row: `mine_delve_2.toml` and `war_city_2.toml` carry one (task 1). Today's row on a sheet is the shipped build for the war city and the sanctum, and a control zone for the mine and the warren.

5. What a set may not be (the lead, 2026-12-25, on the first round of twenty): another theme. A purple shrine stone was the wizard's lair again and a green marble the sunken ruin, so each new wall is laid three by three beside every settled theme's before the owner sees it. A patch of colour that comes round in rows counts as a repeat, as a patch of light does. The sanctum's stains are blood, as its pools are.

6. Picked by the owner, 2026-12-25, from the second sheets. **Mine: b, the coal seam** (black lumpy rock, coal crumbs on an earth floor; its faint blue sheen is drawn by code), on the rows of `mine_delve.toml`. The copper mine, d, was liked second: the one to take if there is ever another kind of mine. **War city: b, riveted plates of rusty iron** with an iron roof over the grey street (the rivets are drawn by code), on the rows of `war_city_2.toml`. **Corrupted sanctum: e, ash-grey shrine stone with old dark blood seeping from its joints** (the blood is drawn by code). **Warren: b, clay scooped out by hand**, trodden straw on its floor (the scoop marks are drawn by code), on the rows of `warren.toml`. It had two answers at first, a (earth full of roots) and three minutes later b, and was asked once more. The four theme files as they go into the project are in [`candidates/picked/`](candidates/picked).
7. Picked by the owner, 2026-12-25: the iron city's round doors get a casing of **black iron, one row of big bolts** (b of five; `craft_door_iron_wall`), because it alone shows where the door is from across a room; and the shrine gets a **door frame of its own stone** (`corrupted_sanctum_doorframe_wall`), old blood in its joints and no runs, which would go sideways on the jambs.

8. The pack lays a picture by its name, so task 6's pictures moved five Districts cases of the corpus with no new record; task 3 recorded them with the themes. A change to a pack needs `equiv.py check`.

## Follow-ups

## Notes
