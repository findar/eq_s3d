# Step 417: Rule editor

[Step 417](../pillars/P-1-web-app/slices/S-417-rule-editor/tasks.md) is part of
[P-1, Web app and controls](../pillars/P-1-web-app/PLAN.md), for
[S-417-Req-1](../pillars/P-1-web-app/slices/S-417-rule-editor/requirements.md#s-417-req-1).
Waiting on your look ([task 4](../pillars/P-1-web-app/slices/S-417-rule-editor/cards/04-look.md)).

## What changed

The recipes and rules that shape a build live in files under `rules/`. Until now you changed
them by hand and found out a word was wrong only when a build failed. A new page, the **Rule
editor**, opens those files. The room recipes and the room Scales show as forms: every list
you pick from is the same list the build checks, so you can't pick a word the build refuses.
Each change is checked by the build's own check as you make it, and **Save** works only when
the file passes. Every other rule file opens as text, checked the same way.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test), but open the Rule editor instead of
the main page for steps 1 and 2. A save changes the rule file on the build machine, so the
last test puts the recipe back the way it was.

## 417.1 The room recipes open as a form

Open the room recipes. The page lists every rule file on the left; `rooms/layouts.toml` is
open, marked "form". Open **By room type** and find **storeroom**.

- Open <http://localhost:5180/rules.html?file=rooms/layouts.toml>

- [ ] **[MUST]** Does the status line say the loader takes it, with no changes?
- [ ] **[MUST]** Does storeroom's first line read dais, far_end, share 0.2, chance 0.3?
- [ ] **[MUST]** In that line's **kind** list, are the only choices pillar, plinth, boulder, dais, sunken and pit?
- [ ] **[SHOULD]** Does **Text** show the file with all its comments, and **Form** bring the form back?

## 417.2 A bad number shows the build's own message

Still on storeroom's dais line, type **1.5** in **chance**. A chance can't be more than 1, so
the status line turns red with the build's message, and Save greys out. Then put **0.3** back.

- Open <http://localhost:5180/rules.html?file=rooms/layouts.toml>

- [ ] **[MUST]** With 1.5, does a red line say `types.storeroom › features[0].chance: found 1.5, expected a number from 0.0 to 1.0`?
- [ ] **[MUST]** Is **Save** greyed out while it's red?
- [ ] **[MUST]** With 0.3 back, does the status say "No changes" again?

## 417.3 Change the storeroom dais and build with it

Set storeroom's dais **chance** to **1** and **share** to **0.4**, and click **Save**. Then
use the box on the right: race goblin, rooms 12, seed 3, and **Build in the viewer** (the link
below is the same build). On the Map, the rooms labelled storeroom (about five of them) should
each have a big raised dais at the far end, about two fifths of the floor.

- Open <http://localhost:5180/rules.html?file=rooms/layouts.toml>, then
- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=goblin&layout=graph&room_count=12&seed=3&generate=1)

- [ ] **[MUST]** Does Save say "Saved rooms/layouts.toml"?
- [ ] **[MUST]** Does every storeroom on the Map have a dais at its far end?
- [ ] **[SHOULD]** Is each of those daises big, close to half the room's floor?
- [ ] **[MUST]** Back in the editor, set chance back to 0.3 and share back to 0.2, and Save. Does the status say the loader takes it?

## Known, not this step

- Only the room recipes and the room Scales have forms. The other rule files (transitions,
  wall styles, shapes, topology, decor and sites) open as text, still checked by their own
  loader; their forms are the slice's follow-ups in its
  [archive](../pillars/P-1-web-app/slices/S-417-rule-editor/archive.md).
- The door themes (`rules/doors/themes.toml`) and District lights (`rules/lights/districts.toml`)
  aren't listed: nothing checks them on load yet.

<details>
<summary>Reference</summary>

- Page: [`web/rules.html`](../../web/rules.html), [`web/src/rules.ts`](../../web/src/rules.ts).
  Routes in [`server/app.py`](../../server/app.py): `GET /api/rules`, `GET /api/rules/file/<path>`,
  `POST /api/rules/check`, `POST /api/rules/save`; the schemas, checks and in-place writes in
  [`generators/rule_schema.py`](../../generators/rule_schema.py).
- A form save writes only the values that changed, in place; a save with no change writes the
  same bytes ([`tests/test_rule_schema.py`](../../tests/test_rule_schema.py)).
- Seed 3 goblin, 12 rooms, `graph` layout: the planned rooms put storerooms at room_5, room_6,
  room_8, room_10 and room_11 (from `plan_to_spec`; a build that rerolls its rooms seed may
  place them differently, so the checks name the Map's labels, not ids).

</details>
