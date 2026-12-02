# Step 98: Page tidy

[Step 98](../pillars/P-1-web-app/slices/S-98-page-tidy/tasks.md) is part of [P-1, Web app and controls](../pillars/P-1-web-app/PLAN.md).

## What changed

Words like "looping" or "no loops" now set how the rooms join under a hill too, not only in a
dungeon or a city: an outdoor dungeon's plan readout gets a **Topology** line, and its Map
shows the loops it asked for ([P-1-38](../pillars/P-1-web-app/OPEN.md#p-1-38)). The page now
takes the list of zone types that have a Topology line from the server, so it can't drift from
it ([P-1-37](../pillars/P-1-web-app/OPEN.md#p-1-37)). The map already names a District in plain
words ("District 1 — corrupted sanctum"); that is checked here, beside the readout
([P-1-21](../pillars/P-1-web-app/OPEN.md#p-1-21)).

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each link builds a zone.

## 98.1 Loop words under a hill

An outdoor dungeon that asks for loops has more of them; one that asks for none has none. They
have 8 rooms: a small one under a hill often has no room for another loop.

- [Link to test](http://localhost:5180/?mode=describe&prompt=a%20looping%20goblin%20barrow%20of%208%20rooms&seed=98&generate=1)
  (then [a goblin barrow of 8 rooms](http://localhost:5180/?mode=describe&prompt=a%20goblin%20barrow%20of%208%20rooms&seed=98&generate=1)
  and [an outdoor dungeon of 8 rooms with no loops](http://localhost:5180/?mode=describe&prompt=an%20outdoor%20dungeon%20of%208%20rooms%20with%20no%20loops&seed=98&generate=1))

- [ ] **[MUST]** Is each one an outdoor dungeon (a hill with a way in from open ground)?
- [ ] **[MUST]** Does the looping barrow's plan readout say **Topology: looped**, next to
      **Rule set: warren**?
- [ ] **[MUST]** Does the plain barrow say **Topology: as drawn**?
- [ ] **[MUST]** Does the one with no loops say **Topology: linear**, and does its **Map** show
      no loop (one way through, side rooms off it)?
- [ ] **[SHOULD]** Does the looping barrow's **Map** show at least one loop, more than the
      plain barrow's?
- [ ] **[MUST]** Can you walk from the way in to the deepest room of the looping barrow?

## 98.2 The Topology line only where rooms join

The readout's list comes from the server now. It should show on a dungeon and under a hill,
and not on open ground.

- [Link to test](http://localhost:5180/?mode=describe&prompt=a%20linear%20crypt&seed=98&generate=1)
  (then [a wilderness](http://localhost:5180/?mode=controls&zone_type=wilderness&seed=98&generate=1))

- [ ] **[MUST]** Does the linear crypt say **Topology: linear**?
- [ ] **[MUST]** Is there no **Topology** line in the wilderness's plan readout?

## 98.3 District names in plain words

The Map and the readout use the same name for each District, with spaces, not underscores.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&room_count=16&verticality=moderate&districts=1&district_relationship=intrusion&district_plan=corrupted_sanctum,sunken_ruin&seed=2000&generate=1)

- [ ] **[MUST]** Open the **Map**. Does it label the Districts **District 1 — corrupted
      sanctum** and **District 2 — sunken ruin**, with no underscores?
- [ ] **[MUST]** Does the plan readout's **Districts** line use the same two names?
- [ ] **[SHOULD]** Rest the mouse on a District's area on the Map. Does its tooltip give the
      same name?

## Known, not this step

- "a looping goblin hill" plans a dungeon, not an outdoor dungeon: "hill" alone doesn't name
  one ("barrow", "cave in a hill" and "outdoor dungeon" do).
- [Step 89's](S-89-planner-followups.md) test 89.2 says an outdoor dungeon has no Topology
  line; since this step it has one.
- The backend serves `.js` as plain text on this machine, so the page must be opened through the
  frontend's own port: [P-1-13](../pillars/P-1-web-app/OPEN.md#p-1-13).

## Reference

<details>
<summary>How it works and what the tests check</summary>

- The words: [`ai/rule_planner.py`](../../ai/rule_planner.py) `_TOPOLOGY_ZONE_TYPES` is
  dungeon, city and outdoor dungeon, pinned to
  [`generators/edits.py`](../../generators/edits.py) `TOPOLOGY_ZONE_TYPES` (now one list for the
  words and the `set_topology` edit). The words still pick the rule set.
- The page: `/api/controls` ([`server/app.py`](../../server/app.py) `list_controls`) sends
  `topology_zone_types`; [`web/src/main.ts`](../../web/src/main.ts) `refreshControls` sets
  [`web/src/panel.ts`](../../web/src/panel.ts) `CONTROL_ZONE_TYPES.topology` from it, and
  `planRows` shows the Topology row where `usesControl(zone_type, "topology")`.
- District names: [`generators/mapview.py`](../../generators/mapview.py) `district_label`
  (fixed in `6c88f33f`, step 45); the page's `districtLabel` in
  [`web/src/api.ts`](../../web/src/api.ts) uses the server's `words`.
- The rule planner's plans:

  | Prompt | Zone type | Topology | Rule set |
  |---|---|---|---|
  | a looping goblin barrow of 8 rooms | outdoor dungeon | looped | warren |
  | a goblin barrow of 8 rooms | outdoor dungeon | (as drawn) | (theme's) |
  | an outdoor dungeon of 8 rooms with no loops | outdoor dungeon | linear | linear |
  | a linear crypt | dungeon | linear | linear |

- Loops (cycle rank) of the planned layout, 8 rooms, at seed 98: looping 2, plain 1, no
  loops 0. At seeds 1 to 8: "no loops" 0 every time; a plain barrow 1, 1, 0, 2, 1, 1, 1, 1; a
  looping barrow 2, 2, 1, 3, 2, 2, 1, 1. With 5 rooms (the default) at seed 98 the looping and
  plain barrows both have 1.
- Over 2438 prompts from the tests, one plan changed: "a cave in a hill with many loops" now
  has topology looped.
- Tests: [`tests/test_planner.py`](../../tests/test_planner.py)
  `test_outdoor_words_set_the_topology_and_keep_the_rule_set`,
  `test_an_outdoor_linear_word_reaches_the_build`;
  [`tests/test_web_panel.py`](../../tests/test_web_panel.py)
  `test_the_readout_names_the_topology`, `test_the_topology_row_waits_for_the_servers_list`,
  `test_a_prompts_topology_shows`, `test_the_readout_names_districts_as_the_map_does`;
  [`tests/test_server.py`](../../tests/test_server.py)
  `test_controls_list_the_topology_zone_types`;
  [`tests/test_mapview_layers.py`](../../tests/test_mapview_layers.py)
  `test_the_map_names_districts_in_plain_words`.

</details>
