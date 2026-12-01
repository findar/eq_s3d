# Step 77: Page readout

[Step 77](../pillars/P-1-web-app/slices/S-77-page-readout/tasks.md) is part of [P-1, Web app and controls](../pillars/P-1-web-app/PLAN.md).

## What changed

The plan readout names the rule set a description's zone grew by, even when the words picked a
theme and the theme picked the set ([P-1-25](../pillars/P-1-web-app/OPEN.md#p-1-25)); that row
was already there since [step 63](S-63-page-fixes.md), and this step checks it end to end. The
page now loads when it is opened through the server's own port, in a background tab too
([P-1-29](../pillars/P-1-web-app/OPEN.md#p-1-29)). It never was the hidden tab: the server sent
the page's script as plain text on this machine, so the browser would not run it
([P-1-13](../pillars/P-1-web-app/OPEN.md#p-1-13) was the same fault).

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each link builds a zone.

## 77.1 A cave warren's readout names its rule set

Build a zone from a description. The side panel's plan readout should say which rule set the
rooms grew by.

- [Link to test](http://localhost:5180/?mode=describe&prompt=a%20cave%20warren&seed=77&generate=1)

- [ ] **[MUST]** Does the readout say **Mode: description (rule)**?
- [ ] **[MUST]** Does it have a row **Rule set: warren (from theme)**?
- [ ] **[SHOULD]** On the **Map**, are the rooms warren rooms (warren, storeroom, collapsed
      gallery and the like)?

## 77.2 The page loads through the server's port, in a background tab

Open the page from the server itself (port 8000, not the page's usual port), in a tab you are
not looking at. When you switch to it, the page should have loaded its lists and built a zone.

- Open the server's page in a background tab: hold Ctrl and click
  [this link](http://localhost:8000/?mode=controls&zone_type=dungeon&seed=77&generate=1). The
  server must be on this step's code, with the page built (`cd web; npx vite build`).

- [ ] **[MUST]** Wait a minute, then switch to that tab. Did a zone build (the status line
      shows a seed and a poly count)?
- [ ] **[MUST]** Does the **Zone type** list in **Controls** hold every zone type, with their
      names, not only the four the page starts with?
- [ ] **[SHOULD]** Open the same link in the tab you are looking at. Does it load the same way?

## Known, not this step

- After **Generate** the button may keep focus, so W does nothing until you click the view:
  [P-1-32](../pillars/P-1-web-app/OPEN.md#p-1-32).
- The description words that name a layout shape still pick a rule set, not the new topology
  field: [P-1-33](../pillars/P-1-web-app/OPEN.md#p-1-33).

## Reference

<details>
<summary>How it works and what the tests check</summary>

- The readout: [`web/src/panel.ts`](../../web/src/panel.ts) `planRows` and `ruleSetLabel`: the
  plan's own `rule_set`, else the sidecar layout block's set marked "(from theme)", shown by
  [`web/src/main.ts`](../../web/src/main.ts) `updatePanel`. "a cave warren" plans the `warren`
  theme with an empty `rule_set` ("warren" is a Purpose word,
  [`ai/rule_planner.py`](../../ai/rule_planner.py) `match_rule_set`), and the warren grows by
  its own set ([`rules/topology/themes.toml`](../../rules/topology/themes.toml)).
- The load: [`server/app.py`](../../server/app.py) `serve_scripts_as_javascript` pins `.js` and
  `.mjs` to `text/javascript` in Python's `mimetypes`, which StaticFiles reads. On Windows it
  reads the registry, and this machine's `HKCR\.js` says `text/plain`; the browser refuses a
  module script of that type, so the page made no `/api` request at all. The start-up never
  waits on an animation frame: in the hidden Browser pane, where frames are held back, the
  fixed page fetched `/api/zone_types` and `/api/controls` and built "a cave warren" (readout
  **Rule set: warren (from theme)**).
- [`web/src/scene.ts`](../../web/src/scene.ts) `resize`: a hidden window lays out at 0 x 0, so
  the size is held at 1 x 1 or more (it was negative).
- Tests: [`tests/test_web_panel.py`](../../tests/test_web_panel.py)
  `test_a_cave_warren_shows_its_rule_set` and
  [`tests/test_server.py`](../../tests/test_server.py)
  `test_page_scripts_are_served_as_javascript`.

</details>
