# Step 57: Room tools

[Step 57](../pillars/P-5-look-and-feel/slices/S-57-room-tools/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md). Waiting on the user's look
([task 4](../pillars/P-5-look-and-feel/slices/S-57-room-tools/cards/04-look.md)).

## What changed

The tools that show one room now show it the way the build made it. Before, a room could keep a
Prop the build had taken out because it blocked the floor
([P-5-43](../pillars/P-5-look-and-feel/OPEN.md#p-5-43)), and the one-room command dressed every
room of a zone with areas in the same look ([P-5-29](../pillars/P-5-look-and-feel/OPEN.md#p-5-29)).
A place out in the open (a Site) can now be opened on its own too, with its buildings standing
([P-5-30](../pillars/P-5-look-and-feel/OPEN.md#p-5-30)). Two drawing tools also caught up: the
Site plans draw the stone that stands in for another
([P-7-51](../pillars/P-7-engaging/OPEN.md#p-7-51)), and the zone inspector now draws the zone from
the side, so you can see floors stacked one over another
([P-9-13](../pillars/P-9-engineering/OPEN.md#p-9-13)).

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Some tests here also run a command: open a
terminal in the project folder (`F:\Dev Projects\eq_s3d`) and paste it. A build's folder is
`output\web\<zone>\v<n>`, where `<zone>` and `<n>` are the zone's name and version in the page.

## 57.1 A room with an area's own look

A dungeon of 12 rooms in two areas: a fortress, then a cave. Open a room in each area in the room
view. Then stage the whole zone's decor with the command and compare.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&decor=normal&districts=1&room_count=12&district_plan=fortress,cave&seed=3&generate=1)
- Then run, with the zone's folder: `python scripts/stage.py decor output\web\<zone>\v<n>\<zone>.rooms.json --out output\stage`
- And for one cave room: `python scripts/decor_room.py output\web\<zone>\v<n>\<zone>.rooms.json --room <room> --out output\decor_room`

- [ ] **[MUST]** In the room view, does a cave room look like a cave (no benches or banners), and a
      fortress room like a fortress?
- [ ] **[MUST]** Does the room view show the same things in the same spots as the room in the 3D
      view of the zone?
- [ ] **[MUST]** Does the stage command say `room check: ok` and the same number of Props as the
      page's Decor panel?
- [ ] **[SHOULD]** Does the one-room command name the cave area's decor rules (`cave`) for the cave
      room?

## 57.2 A room without the Prop the build took out

A small outdoor dungeon. When it was built, one thing in room_4 blocked part of the floor, so the
build left it out. The room view must leave it out too.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&decor=normal&room_count=5&seed=2&generate=1)

- [ ] **[MUST]** In the room view of room_4, is the list of dropped things showing one that
      "cuts floor"?
- [ ] **[MUST]** Do room_4's things in the room view match room_4 in the 3D view of the zone, with
      nothing extra?
- [ ] **[SHOULD]** Can you see room_4's floor all the way round in the room view, with no corner
      walled off?

## 57.3 A place out in the open, on its own

The same outdoor dungeon has places out in the open (Sites) on the ground around the hill. The
page's room list doesn't list them yet, so open one by asking the server for it.

- Open a terminal and run (the zone's name and version from the page):
  `Invoke-RestMethod -Method Post -Uri http://localhost:5180/api/room_decor -ContentType application/json -Body '{"zone": "<zone>", "version": <n>, "room": "site0"}'`.
  Open the `glb_url` it answers on `http://localhost:5180` to download the model, and open that
  `.glb` (the Windows 3D Viewer opens it).

- [ ] **[MUST]** Does the answer say the room is a `site`?
- [ ] **[MUST]** Does the model show the Site's buildings standing up (brown blocks), not flat on
      the ground?
- [ ] **[SHOULD]** Do the Site's things (fire, barrels, and so on) stand round its buildings, on the
      ground?

## 57.4 A stand-in stone in the Site plans

The Site plans page draws each kind of place as a small map. A shrine sometimes has a flat altar
stone in the middle instead of a tall monument; the plans now draw that.

- Run `python scripts/topology_rules.py draw-sites --out output\rules` and open `output\rules\sites.html`.

- [ ] **[MUST]** Under **shrine**, does at least one plan show a purple altar stone in the middle,
      and say "standing in for monument" when you hover on it?
- [ ] **[SHOULD]** Does the shrine's POI in that plan sit on the altar stone?

## 57.5 Floors stacked in the side view

A small outdoor dungeon with dramatic height goes three floors down into its hill
([Step 40](S-40-levels.md)). The inspector draws it from above and from the side.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&room_count=5&verticality=dramatic&seed=1&generate=1)
- Then run: `python -m analyzer.inspect output\web\<zone>\v<n>\<zone>.eqg`

- [ ] **[MUST]** Under the tables, are there two drawings side by side, **Top (X-Y)** and
      **Side (X-Z)**?
- [ ] **[MUST]** In the side drawing, can you see floors (`=`) below the hill's ground, at more
      than one height, one under another? (The hill's own ground covers the top floor's height.)
- [ ] **[SHOULD]** Do the heights on the left of the side drawing look right for the zone (the hill
      top highest)?

## Known, not this step

- The page's room list shows rooms only, not Sites, which is why 57.3 uses the server directly
  (a follow-up in the [step 57 archive](../pillars/P-5-look-and-feel/slices/S-57-room-tools/archive.md#follow-ups)).
- A reroll in the room view (a new decor seed) doesn't run the build's floor check, so it can show
  a Prop a build would leave out (the same archive).
- The room view's first call in a fresh server is slow
  ([P-5-31](../pillars/P-5-look-and-feel/OPEN.md#p-5-31)).

<details>
<summary>Reference</summary>

| Item | Value |
|---|---|
| 57.1 build | Dungeon, 12 rooms, Districts fortress then cave, Decor normal, seed 3 (the page may move the seed if the gate fails it). [`tests/test_room_tools.py`](../../tests/test_room_tools.py) builds it with `room_2` on its own decor seed 4242: every room, corridor and Site equal to the build by model and position (0.01 u) through `stage.py decor`, the room view route and `decor_room.py` |
| 57.2 build | Outdoor dungeon, 5 rooms, Decor normal, seed 2: sidecar `decor.cut` 1, room_4 keeps 4 Props, its drop `cuts floor: cuts 136 u^2 of floor ... in room_4 off from the entrance` ([`tests/test_decor_cut_drop.py`](../../tests/test_decor_cut_drop.py)) |
| Room view route | `POST /api/room_decor` in [`server/app.py`](../../server/app.py): as built (no `decor_seed`, the build's level and layers) the sidecar's cut drops leave their Props out (report `cut`); `decor_layers` go on every District's theme; a Site's GLB adds a `structures` node, 12 u columns of each Structure's plan |
| Staging | [`scripts/stage.py`](../../scripts/stage.py) `decor` reads `<name>.spec.json` (the rooms stage writes one, equal to the build's) and the TER beside the rooms file: layers, room decor seeds, the District record and `builder.drop_cutting_props` |
| 57.3 Site | seed 2: Sites site0 to site2 on the ground Socket; site0's GLB nodes `room`, `structures`, `prop_0` to `prop_2` |
| 57.4 | [`scripts/topology_rules.py`](../../scripts/topology_rules.py) `_site_spots` makes placement's `instead` draw; shrine's monument line: `instead = { altar_stone = 0.15 }` |
| 57.5 | [`analyzer/inspect.py`](../../analyzer/inspect.py) `views`: 40 x 12 cells, `=` a face wound up with normal Z >= 0.7, `#` the rest. Seed 1 (gate on, kept): room floors at Z -172, -70, 32 and 46; the side view's rows are 48 u, with `=` rows at -148, -101 and -53 under the hill's ground (Z -5 to 376) |

</details>
