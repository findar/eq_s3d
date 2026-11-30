# Step 48: Names and labels

[Step 48](../pillars/P-1-web-app/slices/S-48-names/tasks.md) is part of [P-1, Web app](../pillars/P-1-web-app/PLAN.md)
and [P-4, True layout](../pillars/P-4-true-layout/PLAN.md). Waiting on the user's look
([task 4](../pillars/P-1-web-app/slices/S-48-names/cards/04-look.md)).

## What changed

The page and the map now get their plain names ("corrupted sanctum", not "corrupted_sanctum") from one place, the
server, so they can't drift apart ([P-1-23](../pillars/P-1-web-app/OPEN.md#p-1-23)). Two District names on the map
no longer sit on top of each other: a name that would cover another moves just beside it
([P-4-6](../pillars/P-4-true-layout/OPEN.md#p-4-6)). Which home a race builds when you pick no theme (a kobold's
warren, a froglok's sunken ruin) now lives in the rule files, not the code; the zones it builds are the same as
before ([P-1-24](../pillars/P-1-web-app/OPEN.md#p-1-24)).

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Tests 48.1 and 48.2 are on the map: click **Map** once the
zone has loaded.

## 48.1 The map and the page use the same names

A dungeon in three Districts (a lava forge joins the two asked for), all with long theme names. The map, the key and
the page should all name them the same way.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&room_count=24&verticality=moderate&districts=1&district_relationship=intrusion&district_plan=corrupted_sanctum,sunken_ruin&seed=2001&generate=1)

- [ ] **[MUST]** Do the District names on the map read "District 1 — corrupted sanctum" and "District 2 — sunken
      ruin" and "District 3 — lava forge", with spaces, not underscores?
- [ ] **[MUST]** Does the Plan panel show the very same names?
- [ ] **[MUST]** Do the Theme, Race and Rule set lists still show plain words ("Corrupted sanctum", "Classic eq"),
      and does the District relationship list still read the same?
- [ ] **[SHOULD]** Does the panel's Theme line still read in plain words?

## 48.2 District names stay apart on the map

Three Districts whose tops line up. Before this step two of the names were drawn on top of each other here.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=classic&room_count=30&verticality=moderate&districts=1&district_relationship=intrusion&district_plan=corrupted_sanctum,sunken_ruin,tomb&seed=2003&generate=1)

- [ ] **[MUST]** Can you read every District name on the map, with none on top of another?
- [ ] **[MUST]** Is every name clear of the key in the top right corner?
- [ ] **[SHOULD]** Does each name still sit near its own District's coloured area?

## 48.3 A race with no theme still builds its own home

A kobold dungeon with no theme picked. It should still be a kobold warren, just as in
[step 46](S-46-cli-planner.md).

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=kobold&room_count=8&seed=46&generate=1)

- [ ] **[MUST]** Does the panel's Theme line say warren, with no gatehouse or barracks among the rooms?
- [ ] **[SHOULD]** Does it look like the same zone as [step 46's test 46.2](S-46-cli-planner.md#462-kobolds-with-no-theme-build-a-warren)
      (same seed)?

## Known, not this step

- A name the server doesn't know (say a District Purpose you typed wrong, quoted in a warning) now shows as you
  typed it, underscores and all; known names are in plain words.
- The 3D view is unchanged: the map only draws, and the race homes build the same zones.

<details>
<summary>Reference</summary>

The one rule is `generators/mapview.plain_words`; `/api/controls` sends `words` (every rule set, theme, race,
element and District relationship) and the page looks names up (`web/src/api.ts` `wordsFor`).

Label scan (layered map, `outline_missing`): graph and classic, 12/16/24/30 rooms, intrusion/factional/rivals,
plans fortress:giant + warren:goblin, corrupted_sanctum + sunken_ruin, and those + tomb. Before, seeds 2000-2003:
30 of 288 builds had two labels overlapping (48.1 and 48.2 among them). After, seeds 2000-2009: 0 of 720, no label
off the map. Pinned in `tests/test_mapview_layers.py::test_district_labels_stay_apart`.

Race homes: `rules/topology/themes.toml` `[races]`. Every race x dungeon/city/outdoor dungeon x seeds 7, 46 and 1001
(8 rooms): 90 specs, the same hash before and after the move.

Not seen in the page by the agent (its browser pane was hidden); checked through the server and the map's SVG.

</details>
