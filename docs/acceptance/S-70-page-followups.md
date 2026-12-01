# Step 70: Page follow-ups

[Step 70](../pillars/P-1-web-app/slices/S-70-page-followups/tasks.md) is part of [P-1, Web app and controls](../pillars/P-1-web-app/PLAN.md).

## What changed

W, A, S and D no longer fly the view while a button at the top of the page (**Generate**,
**Map**, **Reset View** and the others) has focus, the way they already stayed out of a form
field ([P-1-27](../pillars/P-1-web-app/OPEN.md#p-1-27)). The page's own idea of a plan now
names every field the server sends, so the plan readout no longer patches the gaps itself
([P-1-28](../pillars/P-1-web-app/OPEN.md#p-1-28)); nothing on the screen should look different.
A race's home theme was already rule data since [step 48](S-48-names.md)
([P-1-24](../pillars/P-1-web-app/OPEN.md#p-1-24)); test 70.3 checks it still builds the same.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each link builds a zone.

## 70.1 W, A, S and D leave the view alone while a button has focus

Click a button at the top of the page, then press the movement keys. The keys belong to the
button now: the view must not move.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&seed=70&generate=1)

- [ ] **[MUST]** Click **Reset View**, then hold W, A, S, D, Q and E in turn. Does the view stay
      still?
- [ ] **[MUST]** Click **Reset View** and press Tab once, so **Map** has focus (it shows a ring),
      then hold W, A, S and D. Does the view stay still, and the map stay shut?
- [ ] **[SHOULD]** Click **Generate** and wait for the zone. If **Generate** still shows its
      focus ring, does holding W leave the view still?
- [ ] **[MUST]** Click the 3D view and press W. Does the view move again?
- [ ] **[MUST]** Click **Map**, then press M. Does the map close? Press M again: does it open?
- [ ] **[SHOULD]** Click **Describe** or **Controls** at the top, then press Space. Does it
      press the button and not lift the view?

## 70.2 The plan readout shows what it did

The plan readout in the side panel should look the same as before this step.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&rule_set=warren&finish=7&seed=70&generate=1)
  (then [a dark dungeon](http://localhost:5180/?mode=describe&prompt=a%20dark%20dungeon&seed=58&generate=1))

- [ ] **[MUST]** Does the first readout say **Rule set: warren** and **Finish: 7**?
- [ ] **[MUST]** Does the dark dungeon's say **Rule set: classic_eq (from theme)**?
- [ ] **[SHOULD]** Do **Walls** and **Features** show when the plan names them?

## 70.3 A race with no theme still builds its home

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=kobold&room_count=8&seed=46&generate=1)
  (then [a froglok zone](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=froglok&room_count=8&seed=46&generate=1))

- [ ] **[MUST]** On the kobold zone's **Map**, are the rooms warren rooms (warren, storeroom,
      collapsed gallery, throne), with no gatehouse, barracks or guard post?
- [ ] **[MUST]** Is the froglok zone a flooded ruin, with water in its rooms?

## Known, not this step

- If **Generate** keeps focus after a build, W does nothing until you click the view. That is
  this step's rule; click the view (which also captures the mouse) to fly.
- The backend serves `.js` as plain text on this machine, so the page must be opened through the
  frontend's own port: [P-1-13](../pillars/P-1-web-app/OPEN.md#p-1-13).

## Reference

<details>
<summary>How it works and what the tests check</summary>

- The movement keys: [`web/src/controls.ts`](../../web/src/controls.ts) `holdsMovementKeys`
  (a form field, by `typingTarget`, or a button) is the camera's rule. The map key and the Room
  view keep to `typingTarget`, so M still works from a focused button.
- The plan types: [`web/src/api.ts`](../../web/src/api.ts) `ZonePlan` names every field of
  [`ai/schema.py`](../../ai/schema.py) `ZonePlan`, and `ZoneLayoutReport` is the sidecar's
  layout block ([`generators/builder.py`](../../generators/builder.py) `layout_sidecar`).
  [`web/src/panel.ts`](../../web/src/panel.ts) reads both with no local widening.
- The race homes: the `[races]` table of
  [`rules/topology/themes.toml`](../../rules/topology/themes.toml), read by
  [`ai/expand.py`](../../ai/expand.py) `race_homes` and `built_theme`.
- Tests: [`tests/test_web_panel.py`](../../tests/test_web_panel.py) (every header button in
  [`web/index.html`](../../web/index.html), and the plan fields against the dataclass) and
  [`tests/test_planner.py`](../../tests/test_planner.py) `TestRaceWithNoTheme`.

</details>
