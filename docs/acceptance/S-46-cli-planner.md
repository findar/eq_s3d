# Step 46: CLI and planner follow-ups

[Step 46](../pillars/P-1-web-app/slices/S-46-cli-planner/tasks.md) is part of [P-1, Web app and controls](../pillars/P-1-web-app/PLAN.md).

## What changed

The command line can now do everything the page's Controls can: Theme, Race, Element, Winding,
Hall length, and a race for each District ([P-1-8](../pillars/P-1-web-app/OPEN.md#p-1-8)). A
race with no theme now builds that race's own kind of place. Kobolds get a warren and frogloks a
sunken ruin, where before every race got a fortress
([P-1-10](../pillars/P-1-web-app/OPEN.md#p-1-10)). With no race, nothing changes. The Theme list's **None** now says so. And the
words "cave outdoor dungeon" build an outdoor dungeon, as they say
([P-1-17](../pillars/P-1-web-app/OPEN.md#p-1-17)).

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Test 46.1 is on the command line, so it
gives a command to paste instead of a link.

## 46.1 The command line has every control

The new flags use the page's names. One command sets the ones that were missing, and the zone it
builds is a small kobold tomb with long, twisty halls and ice.

- No link: in a terminal in the repo folder, paste:
  `python main.py generate s46cli --zone-type dungeon --rooms 9 --dungeon-theme tomb --dungeon-race kobold --elemental-tint ice --winding 1.75 --hall-length 2 --districts --district-theme tomb:goblin --district-theme warren --seed 46`
  then open the `.zone.json` in the folder it prints, and the `.glb` there in any glTF viewer.

- [ ] **[MUST]** Does the command finish and print "Traversability: validated"?
- [ ] **[MUST]** Does `python main.py generate --help` list `--dungeon-theme`, `--dungeon-race`,
      `--elemental-tint`, `--winding` and `--hall-length`?
- [ ] **[MUST]** Does `python main.py generate x --zone-type wilderness --dungeon-race giant`
      stop with a message that the race only applies to a dungeon, city or outdoor dungeon?
- [ ] **[SHOULD]** In 3D, are the halls long and twisty, and the first area's rooms goblin-sized?

## 46.2 Kobolds with no theme build a warren

A dungeon with a race but no theme is built the way that race lives. Kobolds dig warrens: rough
rock, dens, a chieftain's throne room at the end. There should be no gatehouse, barracks or
fortress flagstone.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=kobold&room_count=8&seed=46&generate=1)

- [ ] **[MUST]** Does the Theme list's first choice read **None: race's own, if any**?
- [ ] **[MUST]** On the **Map**, are the rooms warren rooms (warren, storeroom, collapsed
      gallery, throne), with no gatehouse, barracks or guard post?
- [ ] **[MUST]** In 3D, do the walls and floors look like rough dug rock, not dressed fortress
      stone?
- [ ] **[SHOULD]** Does it feel like a kobold burrow you could hunt in?

## 46.3 Frogloks and lizardmen get their own places too

Frogloks with no theme build a sunken ruin, like Guk. Lizardmen build a temple, like
Cazic-Thule. Giants and sarnak still build fortresses: that is their own.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=froglok&room_count=8&seed=46&generate=1)
  (then change Race to **Lizardman** and **Giant** and Generate again)

- [ ] **[MUST]** Is the froglok zone a flooded ruin, with water in its rooms?
- [ ] **[MUST]** Is the lizardman zone a temple, with shrines and an inner sanctum?
- [ ] **[MUST]** Is the giant zone still a fortress, with a gatehouse and a throne room?
- [ ] **[MUST]** With Race **None** and Theme **None**, are the rooms plain (no warren, temple
      or fortress rooms on the Map), as before this step?

## 46.4 "Cave outdoor dungeon" builds an outdoor dungeon

The words name the zone type outright, so the planner builds an outdoor dungeon: a cave under a
hill, entered from open ground.

- [Link to test](http://localhost:5180/?mode=describe&prompt=cave%20outdoor%20dungeon&seed=46&generate=1)

- [ ] **[MUST]** Does the result say the zone type is an outdoor dungeon?
- [ ] **[MUST]** Do you start on open ground, with a way into a hill?
- [ ] **[SHOULD]** Does "a dark cave to explore" (Describe) still build an ordinary dungeon?

## Known, not this step

- Prompt words don't choose a rule set ("maze", "linear"):
  [P-1-9](../pillars/P-1-web-app/OPEN.md#p-1-9), waiting on
  [P-7-1](../pillars/P-7-engaging/OPEN.md#p-7-1).
- The Content field names are still `dungeon_theme`, `dungeon_race`, `elemental_tint`:
  [P-1-15](../pillars/P-1-web-app/OPEN.md#p-1-15).

<details>
<summary>Reference</summary>

| Race | Built as, with no theme |
|---|---|
| goblin, kobold, gnoll, troll, ogre | warren |
| froglok | sunken ruin |
| lizardman | temple |
| dragon | cave |
| giant, sarnak | fortress |

The table is the `[races]` table of [`rules/topology/themes.toml`](../../rules/topology/themes.toml)
(since step 48), read by `race_homes` in [`ai/expand.py`](../../ai/expand.py); the plan keeps the
Theme empty and the spec carries the race's theme. New CLI flags: `--winding` (0 to 2),
`--hall-length` (0.5 to 3), `--dungeon-theme`, `--dungeon-race`, `--elemental-tint` (`""` is
none), `--decor-layers` (the old `--decor-layer` still works), `--district-theme PURPOSE[:RACE]`.
`--theme` stays the old alias for `--zone-type`. Tests:
[`tests/test_cli_controls.py`](../../tests/test_cli_controls.py),
[`tests/test_planner.py`](../../tests/test_planner.py) `TestRaceWithNoTheme`.

</details>
