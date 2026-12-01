# Step 82: Page and words

[Step 82](../pillars/P-1-web-app/slices/S-82-page-words/tasks.md) is part of [P-1, Web app and controls](../pillars/P-1-web-app/PLAN.md).

## What changed

After you click **Generate**, W now flies the view as soon as the zone loads. Before, the
button kept the keys until you clicked the view
([P-1-32](../pillars/P-1-web-app/OPEN.md#p-1-32)). Words like "linear", "maze" or "more
loops" in a description now set how the rooms join, not only the rule set the rooms grow by
([P-1-33](../pillars/P-1-web-app/OPEN.md#p-1-33)). "No loops" now means no loops: before, the
word "loops" in it asked for the most loops. Two fixes leave the screen as it was: the page's
idea of an edited zone names its tint ([P-1-31](../pillars/P-1-web-app/OPEN.md#p-1-31)), and
[step 46's](S-46-cli-planner.md) notes name the right race table
([P-1-30](../pillars/P-1-web-app/OPEN.md#p-1-30)).

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each link builds a zone.

## 82.1 W flies the view right after Generate

Click **Generate** and keep your hands off the mouse. Once the zone is in, the movement keys
should fly the view without a click on it first.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&seed=82&generate=1)

- [ ] **[MUST]** Click **Generate** and wait for the new zone. Without clicking anything, hold
      W. Does the view move forward?
- [ ] **[MUST]** Does the **Generate** button stop showing its focus ring once the zone is in?
- [ ] **[MUST]** Click **Reset View**, then hold W. Does the view stay still (a button you
      clicked yourself still keeps the keys, as in [step 70](S-70-page-followups.md))?
- [ ] **[SHOULD]** Type a description in the box at the top and press Enter. While you type,
      do W, A, S and D type letters and leave the view still?

## 82.2 A "linear" description builds one way through

A linear zone has one way through and no loops: on the map you can never walk in a circle
back to a room you left. A maze has loops.

- [Link to test](http://localhost:5180/?mode=describe&prompt=a%20linear%20crypt&seed=82&generate=1)
  (then [a crypt with no loops](http://localhost:5180/?mode=describe&prompt=a%20crypt%20with%20no%20loops&seed=82&generate=1)
  and [a dark maze](http://localhost:5180/?mode=describe&prompt=a%20dark%20maze&seed=82&generate=1))

- [ ] **[MUST]** Does the linear crypt's plan readout say **Rule set: linear**?
- [ ] **[MUST]** On the linear crypt's **Map**, is there no loop: every way out of a room
      either dead-ends or goes on, never back round to a room you already passed?
- [ ] **[MUST]** Does "a crypt with no loops" also say **Rule set: linear**, and has its map no
      loop?
- [ ] **[MUST]** Does the dark maze say **Rule set: warren**, and can you find at least one loop
      on its map?
- [ ] **[SHOULD]** Do all three zones walk end to end with no gap or wall in the way?

## Known, not this step

- The plan readout doesn't show the topology itself; the Map and the zone's `.zone.json` (its
  `layout.topology`) do. Noted as a follow-up in
  [step 82's archive](../pillars/P-1-web-app/slices/S-82-page-words/archive.md#follow-ups).
- An outdoor dungeon's words still pick only the rule set: its rooms under the hill don't take
  a topology yet ([step 73's archive](../pillars/P-6-iterative-feedback/slices/S-73-rebuild-edits/archive.md#follow-ups)).
- The backend serves `.js` as plain text on this machine, so the page must be opened through the
  frontend's own port: [P-1-13](../pillars/P-1-web-app/OPEN.md#p-1-13).

## Reference

<details>
<summary>How it works and what the tests check</summary>

- The focus: [`web/src/main.ts`](../../web/src/main.ts) `runGenerate` blurs **Generate** once
  `showBuild` has the zone in, when it still has focus. The camera's rule is
  [`web/src/controls.ts`](../../web/src/controls.ts) `holdsMovementKeys`, which skips a
  focused button.
- The edit block: [`web/src/api.ts`](../../web/src/api.ts) `ZoneSidecar.edit` is a
  `ZoneEditBlock` (the block [`server/app.py`](../../server/app.py) `_write_edit_block` writes,
  with its `EditTint`), so [`web/src/scene.ts`](../../web/src/scene.ts) reads
  `sidecar.edit?.tint` with no local widening.
- The words: [`ai/rule_planner.py`](../../ai/rule_planner.py) `match_topology` now also sets
  `ZonePlan.topology` on a dungeon or a city (the zone types
  [`generators/edits.py`](../../generators/edits.py) `TOPOLOGY_ZONE_TYPES` lays out again).
  "no loops", "without loops" and "loopless" are linear; "few loops", "fewer loops" and "less
  loops" branching; a looped word elsewhere still wins.
- At seed 82 through `plan_to_spec` (the page's generate may draw again for quality):

  | Prompt | Topology | Rule set | Rooms | Loops |
  |---|---|---|---|---|
  | a linear crypt | linear | linear | 5 | 0 |
  | a crypt with no loops | linear | linear | 5 | 0 |
  | a dark maze | looped | warren | 9 | 3 |
  | a dark crypt | (none) | (theme's) | 5 | 0 |

- Tests: [`tests/test_web_panel.py`](../../tests/test_web_panel.py)
  `test_the_sidecar_type_names_the_edit_block`, `test_generate_is_unfocused_once_a_build_loads`;
  [`tests/test_planner.py`](../../tests/test_planner.py) `TestTopologyWords`.

</details>
