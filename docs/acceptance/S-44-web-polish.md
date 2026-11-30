# Step 44: Web polish

[Step 44](../pillars/P-1-web-app/slices/S-44-web-polish/tasks.md) is part of [P-1, Web app and controls](../pillars/P-1-web-app/PLAN.md).

## What changed

Three small fixes to the page. The **Decor** tooltip now says decor goes in the rooms and the
Sites, since Sites get decor too ([P-1-5](../pillars/P-1-web-app/OPEN.md#p-1-5)). A Control
changed by a script, such as a test link or a line typed in the browser console, now shows on
the page just as it is sent when you press **Generate**, even if the script didn't tell the page
it changed ([P-1-6](../pillars/P-1-web-app/OPEN.md#p-1-6)). And we checked that the movement keys
never fly the camera while you are using a slider, list or box, the Hall length slider included
([P-1-7](../pillars/P-1-web-app/OPEN.md#p-1-7)).

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). These tests are about the page itself,
so some steps say what to do instead of building a zone.

## 44.1 The Decor tooltip names rooms and Sites

Hold the mouse over the word **Decor** in the Controls. The tooltip should say the decor goes in
the rooms and the Sites.

- [Link to test](http://localhost:5180/?mode=controls) (just open the page in Controls mode)

- [ ] **[MUST]** Hold the mouse over **Decor**. Does the tooltip say "in the rooms and Sites"?

## 44.2 A Control set by a script is what gets built

A test link or a script can change a Control without the page noticing. Now, when you press
**Generate**, the page catches up first: it shows the new values, hides the Controls that don't
apply, and sends what it shows.

- [Link to test](http://localhost:5180/?mode=controls) (open the page in Controls mode, then
  follow the steps)

1. Press **F12** to open the browser's tools, and click the **Console** tab.
2. Paste this line and press Enter. It changes three Controls without telling the page:
   `document.getElementById('rooms').value = '8'; document.getElementById('hall-length').value = '2.5'; document.getElementById('winding').value = '1.5'`
3. Click **Generate** and wait for the zone to load.

- [ ] **[MUST]** Does the number beside **Hall length** say **2.5**, and the one beside
      **Winding** say **1.5**?
- [ ] **[MUST]** Does the address bar now have `room_count=8`, `hall_length=2.5` and
      `winding=1.5` in it?

4. Now paste this line and press Enter. It changes the zone type without telling the page:
   `document.getElementById('zone-type').value = 'wilderness'`
5. Click **Generate** and wait for the zone to load.

- [ ] **[MUST]** Does the zone that loads look like an open wilderness, not a dungeon?
- [ ] **[MUST]** Do the Controls now show the landscape choices (the four edges, Trees, Sites),
      with **Rooms** and **Hall length** gone?
- [ ] **[MUST]** Does the address bar now have `zone_type=wilderness`, and **no**
      `room_count`?

## 44.3 Movement keys don't fly the camera while you use a Control

When a slider, list or box has the focus, the keys W, A, S, D, Q, E and Space belong to it. They
must not move the camera.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&seed=44&generate=1)

- [ ] **[MUST]** Click the **Hall length** slider, then press W, A, S, D, Q, E and Space. Does
      the 3D view stay still?
- [ ] **[MUST]** Do the same with the **Winding** slider, the **Theme** list and the **Rooms**
      box. Does the 3D view stay still each time?
- [ ] **[MUST]** Do the same in the **Seed** box, and in the description box (click
      **Describe** first). Do the letters type into the box, with the view still?
- [ ] **[MUST]** Now click the 3D view and press W. Does the camera move forward? (This shows
      the keys still work when no Control has the focus.)

## Known, not this step

- The page catches up with a script's change when you press **Generate**, not the moment the
  script runs: until then a hidden Control may still show. A browser gives the page no signal
  for a value changed with no event ([P-1-6](../pillars/P-1-web-app/OPEN.md#p-1-6)).

<details>
<summary>Reference</summary>

The agent's check ran the page from this branch in a headless Chrome, driven over its debugging
protocol, against a backend on port 8020. It caught each `/api/generate` body before it reached
the server.

**Script values (P-1-6).** For each zone type (dungeon with the graph layout and Districts on,
outdoor dungeon, wilderness, city), every Control in the panel and the seed box was set to a
value other than its default, once with no event and once with `input` and `change`, then
Generate was clicked. In all 8 runs, every Control shown was sent with the value set, no hidden
Control was sent, and the two slider readouts matched their sliders (23, 24, 11 and 14 keys
sent).

Before the fix, the body was already right (it reads the controls when it is built), but with no
event the panel lied: on a dungeon the District and Decor seed fields stayed hidden while sent,
on a city the Rule set and the four scale lists stayed shown while not sent, and both readouts
stayed at 1.

**Movement keys (P-1-7).** With nothing focused, W moved the camera 100 to 140 units. With each
of 41 form controls focused in turn (every Controls field across a dungeon with Districts and
Decor on, a wilderness, the seed box and the description box), W, A, S, D, Q, E and Space moved
it 0 units. No code change was needed: `web/src/controls.ts` skips keys aimed at any input,
select or text area.

</details>
