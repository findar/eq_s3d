# Step 89: Planner follow-ups

[Step 89](../pillars/P-1-web-app/slices/S-89-planner-followups/tasks.md) is part of [P-1, Web app and controls](../pillars/P-1-web-app/PLAN.md).

## What changed

The plan readout beside the view now has a **Topology** line on a dungeon or a city: how the
rooms join, from the words of a description ("linear", "maze", "no loops") or an edit, or
"as drawn" when nothing asked for one ([P-1-34](../pillars/P-1-web-app/OPEN.md#p-1-34)).
With an AI key set, the AI planner now picks up the same words, so "a linear crypt" is linear
with or without a key ([P-1-35](../pillars/P-1-web-app/OPEN.md#p-1-35)). Two labels were
already fixed before this step and are checked here: the Theme list's first choice says the
race's own home is built ([P-1-10](../pillars/P-1-web-app/OPEN.md#p-1-10)), and the Decor
tooltip names the Sites ([P-1-5](../pillars/P-1-web-app/OPEN.md#p-1-5)).

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each link builds a zone.

## 89.1 The readout says how the rooms join

A linear zone has one way through; a maze has loops; a zone whose words name neither is built
"as drawn".

- [Link to test](http://localhost:5180/?mode=describe&prompt=a%20linear%20crypt&seed=89&generate=1)
  (then [a dark maze](http://localhost:5180/?mode=describe&prompt=a%20dark%20maze&seed=89&generate=1),
  [a dark crypt](http://localhost:5180/?mode=describe&prompt=a%20dark%20crypt&seed=89&generate=1)
  and [a city of many loops](http://localhost:5180/?mode=describe&prompt=a%20city%20of%20many%20loops&seed=89&generate=1))

- [ ] **[MUST]** Does the linear crypt's plan readout say **Topology: linear**, next to
      **Rule set: linear**?
- [ ] **[MUST]** Does the dark maze say **Topology: looped**?
- [ ] **[MUST]** Does the dark crypt say **Topology: as drawn**?
- [ ] **[MUST]** Does the city say **Topology: looped**?
- [ ] **[SHOULD]** Does the linear crypt's **Map** show no loop, and the maze's at least one?

## 89.2 No Topology line where the layout takes none

A wilderness and an outdoor dungeon don't take a topology yet, so the readout shouldn't claim
one.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=wilderness&seed=89&generate=1)
  (then [an outdoor dungeon](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&seed=89&generate=1))

- [ ] **[MUST]** Is there no **Topology** line in the wilderness's plan readout?
- [ ] **[MUST]** Is there no **Topology** line in the outdoor dungeon's?

## 89.3 The Theme and Decor labels say what they do

Open **Controls** with **Dungeon** picked. The labels are the test.

- Open the page and click **Controls**: no link needed. For the build, use
  [a kobold dungeon with no theme](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=kobold&seed=89&generate=1).

- [ ] **[MUST]** Does the **Theme** list's first choice read **None: race's own, if any**, not
      a bare "None"?
- [ ] **[MUST]** Rest the mouse on that choice (or on the list). Does its tooltip say a race
      with no theme gets its own (kobolds a warren)?
- [ ] **[MUST]** Rest the mouse on **Decor**. Does its tooltip say "in the rooms and Sites"?
- [ ] **[MUST]** Does the kobold dungeon look like a burrow (rough, dug-out rooms), not a
      stone fortress with fortress floors?

## Known, not this step

- The AI planner path ([P-1-35](../pillars/P-1-web-app/OPEN.md#p-1-35)) needs an AI key on
  the server to see; with no key the page uses the rule planner, which already read these
  words ([step 82](S-82-page-words.md)). The tests check it with a stand-in model.
- The backend serves `.js` as plain text on this machine, so the page must be opened through the
  frontend's own port: [P-1-13](../pillars/P-1-web-app/OPEN.md#p-1-13).

## Reference

<details>
<summary>How it works and what the tests check</summary>

- The readout: [`web/src/panel.ts`](../../web/src/panel.ts) `planRows` adds `["Topology",
  topologyLabel(plan)]` on `TOPOLOGY_ZONE_TYPES` (dungeon, city: the server's
  [`generators/edits.py`](../../generators/edits.py) `TOPOLOGY_ZONE_TYPES`); `""` reads
  "as drawn".
- The AI planner: [`ai/llm_planner.py`](../../ai/llm_planner.py) `with_prompt_words` fills an
  empty `topology` and `rule_set` from the prompt through
  [`ai/rule_planner.py`](../../ai/rule_planner.py) `match_topology` and `match_rule_set`, on the
  same zone types; the model's own choice wins.
- The labels were fixed earlier: the Decor tooltip by `615cc9b8`; the Theme "None" by
  `4fcb7125` and `55eaddcf`; the race homes are the `[races]` table of
  [`rules/topology/themes.toml`](../../rules/topology/themes.toml) (`7a2599eb`).
- The rule planner's plans:

  | Prompt | Zone type | Topology | Rule set |
  |---|---|---|---|
  | a linear crypt | dungeon | linear | linear |
  | a dark maze | dungeon | looped | warren |
  | a dark crypt | dungeon | (as drawn) | (theme's) |
  | a city of many loops | city | looped | (none: a city has no graph layout) |

- Tests: [`tests/test_web_panel.py`](../../tests/test_web_panel.py)
  `test_the_readout_names_the_topology`, `test_no_topology_row_where_the_layout_reads_none`,
  `test_a_linear_crypt_shows_its_topology`, `test_the_theme_none_says_what_it_builds`,
  `test_every_control_has_a_tooltip`; [`tests/test_planner.py`](../../tests/test_planner.py)
  `TestLLMPromptWords`, `TestRaceWithNoTheme`.

</details>
