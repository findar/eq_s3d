# Step 59: Room view follow-ups

[Step 59](../pillars/P-5-look-and-feel/slices/S-59-room-view/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md). Waiting on the user's look
([task 4](../pillars/P-5-look-and-feel/slices/S-59-room-view/cards/04-look.md)).

## What changed

The page's list of rooms now lists the places out in the open (Sites) too, by name, so you can
open one in the room view with a click ([P-5-44](../pillars/P-5-look-and-feel/OPEN.md#p-5-44)).
When you give a room a new decor draw (a reroll), the room view now runs the build's floor check:
a thing that would wall off part of the floor is taken out, just as a build would take it out
([P-5-45](../pillars/P-5-look-and-feel/OPEN.md#p-5-45)). The page and the one-room command now
draw a room the same way ([P-5-46](../pillars/P-5-look-and-feel/OPEN.md#p-5-46)).

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Test 59.2 also runs a command: open a
terminal in the project folder (`F:\Dev Projects\eq_s3d`) and paste it. A build's folder is
`output\web\<zone>\v<n>`, where `<zone>` and `<n>` are the zone's name and version in the page.

## 59.1 A Site picked from the room list

A small outdoor dungeon with places out in the open (Sites) on the ground around its hill. The
side panel's **Rooms** list shows the rooms, then each Site by name.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&decor=normal&room_count=5&seed=2&generate=1)
- Then, in the side panel's **Rooms** list, click **Site 1**.

- [ ] **[MUST]** Does the **Rooms** list show each Site after the rooms, named like
      "Site 1 — shrine" (a number and what kind of place it is)?
- [ ] **[MUST]** Does clicking a Site open the room view on it, with its buildings standing up
      (brown blocks) and its title naming the Site the same way?
- [ ] **[SHOULD]** Does the number on each Site's button match how many things the room view shows
      there?
- [ ] **[SHOULD]** Do the Site's things (fire, barrels, and so on) stand round its buildings, on
      the ground?

## 59.2 A reroll that takes out a thing that blocks the floor

The same outdoor dungeon. When it was built, one thing in room_4 walled off part of the floor, so
the build left it out ([Step 57](S-57-room-tools.md), 57.2). Now ask the room view to draw room_4
again with the build's own decor seed: that draw puts the blocking thing back, and the floor check
must take it out again.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&decor=normal&room_count=5&seed=2&generate=1)
- Open room_4 in the room view and note the decor seed shown in its top bar (`seed <s>`).
- Then run, with the zone's name and version from the page and that seed:
  `Invoke-RestMethod -Method Post -Uri http://localhost:5180/api/room_decor -ContentType application/json -Body '{"zone": "<zone>", "version": <n>, "room": "room_4", "decor_seed": <s>}' | Select-Object cut, room_seed, @{n="props"; e={$_.props.Count}}`
- And the one-room command:
  `python scripts/decor_room.py output\web\<zone>\v<n>\<zone>.rooms.json --room room_4 --decor-seed <s> --out output\decor_room`
- Then in the room view, click **⟳ reroll** a few times.

- [ ] **[MUST]** Does the answer show `cut` 1 and the same number of `props` as room_4 has in the
      room view as built?
- [ ] **[MUST]** Does the one-room command name a drop that "cuts floor" and end with
      `room check: ok`?
- [ ] **[SHOULD]** After each reroll, can you see room_4's floor all the way round, with no corner
      walled off? (When a reroll takes a thing out for this, the drops list says "cuts floor".)
- [ ] **[SHOULD]** Does a reroll finish within about ten seconds?

## Known, not this step

- A reroll takes a few seconds, not a blink, because the floor check looks at the whole zone
  (a follow-up in the [step 59 archive](../pillars/P-5-look-and-feel/slices/S-59-room-view/archive.md#follow-ups)).
- The room view's first call in a fresh server is slow
  ([P-5-31](../pillars/P-5-look-and-feel/OPEN.md#p-5-31)).

<details>
<summary>Reference</summary>

| Item | Value |
|---|---|
| Build | Outdoor dungeon, 5 rooms, Decor normal, seed 2 (the page may move the seed if the gate fails it): sidecar `decor.cut` 1, room_4 keeps 4 Props, Sites site0 to site2 (shrine, camp, ruin; 3, 10 and 7 Props) |
| Room list | [`web/src/roomview.ts`](../../web/src/roomview.ts) `roomEntries`: the sidecar's `rooms`, then `sites.sites[n]` as `site<n>`, labelled `Site <n+1> — <kind's words>`; [`tests/test_roomview_list.py`](../../tests/test_roomview_list.py) |
| One redraw | [`generators/decor/room_view.py`](../../generators/decor/room_view.py) `view_room`, used by `POST /api/room_decor` ([`server/app.py`](../../server/app.py)) and [`scripts/decor_room.py`](../../scripts/decor_room.py): as built it reads the sidecar's cut drops (`built_cuts`); every other draw runs `CutCheck` (the build's `drop_cutting_props` on the room's new Props among the build's others, on the gate's walk surface, made once per build) |
| 59.2 | Reroll of room_4 at the build's decor seed: 4 Props, report `cut` 1, one `cuts floor` drop, by route and `decor_room.py` ([`tests/test_room_tools.py`](../../tests/test_room_tools.py) `test_a_reroll_drops_a_prop_that_cuts_floor`). Before step 59 it showed 5 Props |
| Times (this build) | As built: route about 0.2 s, `decor_room.py` 9.3 s before and about 2 s after (no whole-zone staging). Reroll: route 0.2 s before (no check), 4 to 9 s after (one `check_room_props` pass, about 2.8 s, per Prop dropped plus one; the walk surface about 1.5 s, once per build) |

</details>
