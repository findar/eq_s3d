# Step 63: Page fixes

[Step 63](../pillars/P-1-web-app/slices/S-63-page-fixes/tasks.md) is part of [P-1, Web app and controls](../pillars/P-1-web-app/PLAN.md).

## What changed

Every Controls field now has a tooltip that says what it does, and the **Decor** one names the
Sites as well as the rooms ([P-1-5](../pillars/P-1-web-app/OPEN.md#p-1-5)). A value set by a
script, with no click or key, now shows on the panel at once, not only at the next Generate
([P-1-6](../pillars/P-1-web-app/OPEN.md#p-1-6), [P-1-22](../pillars/P-1-web-app/OPEN.md#p-1-22)).
W, A, S and D were checked with the **Hall length** slider and the other controls in focus: the
view stays put ([P-1-7](../pillars/P-1-web-app/OPEN.md#p-1-7)). The plan readout now names the
**Rule set** the zone grew by, even when a description chose it
([P-1-25](../pillars/P-1-web-app/OPEN.md#p-1-25)).

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Tests 63.1 to 63.3 are page features:
their link opens the page without building a zone.

## 63.1 Every control says what it does

Rest the mouse on each field's name in the Controls panel. A tooltip should say what the field
does in plain words.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&districts=1)
  (then [a wilderness](http://localhost:5180/?mode=controls&zone_type=wilderness) for the
  Landscape fields)

- [ ] **[MUST]** Does the **Decor** tooltip say the Props stand in the rooms **and Sites**?
- [ ] **[MUST]** Does every field (Zone type, Rooms, Size, Layout, Rule set, Finish, Theme, the
      District fields, the edges, Trees and the rest) show a tooltip?
- [ ] **[SHOULD]** Does each tooltip tell you something the field's name alone doesn't?

## 63.2 A value set by a script shows at once

A script (a test, the console) can set a control with no click and no key. The panel should show
the new value straight away, the way it does when you move the control yourself.

- Open the [page in Controls mode](http://localhost:5180/?mode=controls&zone_type=dungeon), press
  F12, and in the **Console** type each line, pressing Enter after it:
  1. `document.getElementById("hall-length").value = 2.5`
  2. `document.getElementById("zone-type").value = "wilderness"`
  3. `document.getElementById("zone-type").value = "dungeon"`

- [ ] **[MUST]** After line 1, does the number beside the **Hall length** slider read 2.5, and
      the slider sit near its right end, before you press Generate?
- [ ] **[MUST]** After line 2, do the dungeon fields (Rooms, Hall length) hide and the
      **Landscape** group show, at once?
- [ ] **[MUST]** After line 3, are the dungeon fields back?
- [ ] **[SHOULD]** Press **Generate**: does the plan readout's **Hall length** say 2.5?

## 63.3 W, A, S and D leave the view alone while a control has focus

Click a control, then press the movement keys. The keys belong to the control: the view must not
move.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&seed=63&generate=1)

- [ ] **[MUST]** Click the **Hall length** slider, then hold W, A, S, D, Q and E in turn. Does the
      view stay still?
- [ ] **[MUST]** Do the same with the **Winding** slider, the **Rule set** list and the **Rooms**
      box. Does the view stay still each time?
- [ ] **[MUST]** Click the 3D view and press W. Does the view move again?
- [ ] **[SHOULD]** With the **Hall length** slider in focus, do the arrow keys move the slider
      and not the view?

## 63.4 The readout names the rule set

The plan readout in the side panel should name the rule set the rooms grew by: the one you or
the description chose, or the theme's, marked "(from theme)".

- [Link to test](http://localhost:5180/?mode=describe&prompt=a%20dark%20maze&seed=58&generate=1)
  (then [a dark dungeon](http://localhost:5180/?mode=describe&prompt=a%20dark%20dungeon&seed=58&generate=1)
  and [a Classic layout](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=classic&seed=63&generate=1))

- [ ] **[MUST]** Does the dark maze's readout say **Rule set: warren**?
- [ ] **[MUST]** Does the dark dungeon's say **Rule set: classic_eq (from theme)**?
- [ ] **[MUST]** Does the Classic layout's readout have no **Rule set** row?

## Known, not this step

- WASD still flies the view while a button (Generate, Map, Reset View) has focus, as it did
  before: only form fields hold the keys. A follow-up of
  [step 63](../pillars/P-1-web-app/slices/S-63-page-fixes/archive.md#follow-ups).
- The backend serves `.js` as plain text on this machine, so the page must be opened through the
  frontend's own port: [P-1-13](../pillars/P-1-web-app/OPEN.md#p-1-13).

## Reference

<details>
<summary>How it works and what the tests check</summary>

- One way a value reaches the panel: [`web/src/main.ts`](../../web/src/main.ts) `syncControls`
  reads every control and sets which fields show and the slider readouts. An input or change
  event runs it, and so does a script's write with no event:
  [`web/src/panel.ts`](../../web/src/panel.ts) `watchControlWrites` wraps the `value`,
  `checked`, `selectedIndex`, `valueAsNumber` and option `selected` setters of inputs, selects
  and options once, and a MutationObserver catches an attribute or option list changed under the
  panel.
- The movement keys: [`web/src/controls.ts`](../../web/src/controls.ts) `typingTarget` (an
  input of any type, a select, a textarea or an editable node) is the one rule the camera,
  the map key and the Room view share.
- The rule set row: [`web/src/panel.ts`](../../web/src/panel.ts) `ruleSetLabel`, the plan's
  `rule_set`, else the sidecar layout report's `rule_set` with "(from theme)"; only on a Graph
  layout.
- Tests: [`tests/test_web_panel.py`](../../tests/test_web_panel.py), run under node with the
  frontend's esbuild.

</details>
