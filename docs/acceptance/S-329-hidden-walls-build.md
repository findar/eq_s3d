# Step 329: Hidden walls build

[Step 329](../pillars/P-7-engaging/slices/S-329-hidden-walls-build/tasks.md) is part of
[P-7, Engaging](../pillars/P-7-engaging/PLAN.md). It builds the hidden walls that
[step 325](../pillars/P-7-engaging/slices/S-325-hidden-walls/design.md) designed, for
[S-329-Req-1](../pillars/P-7-engaging/slices/S-329-hidden-walls-build/requirements.md#s-329-req-1),
[S-329-Req-2](../pillars/P-7-engaging/slices/S-329-hidden-walls-build/requirements.md#s-329-req-2) and
[S-329-Req-3](../pillars/P-7-engaging/slices/S-329-hidden-walls-build/requirements.md#s-329-req-3).
Waiting on your look ([task 5](../pillars/P-7-engaging/slices/S-329-hidden-walls-build/cards/05-look.md)).

## What changed

A corridor can now end in a **hidden wall**: a panel that looks just like the room's wall, but you walk straight
through it, like the false walls in Lower Guk. It can hide a **secret room** (a small room off the end of the dungeon),
a **shortcut** that saves a long walk round, a **back door** to the boss room, or the way into another race's part of
the dungeon.

Some hidden walls are **one way**. Most of those you can see through from one side only: from the corridor it is an
open doorway, from the room it is a plain wall. A few sit at the top of a drop: you walk through the wall and fall to
the room below, and from below the wall looks whole. A hidden wall is never the only way into a room (only a secret
room hides behind one), and it never traps you.

Hidden walls are **off by default**. The **Hidden walls** box in the Controls (dungeon and city only) turns on a
**few** or **many**. Asking for "secret passages" or "false walls" in a prompt turns them on too.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each link builds a 12-room graph dungeon with moderate height
and many hidden walls. Click **Map** to find the corridor and room named in each test: a hidden wall is a dashed gold
line across a doorway, with an arrow on it when it is one way. Then fly there in 3D. Test 329.4 is in the game, on the
local server.

## 329.1 A secret room behind a wall

Seed 6 hides `room_2` behind the wall of `room_1`, at the end of `corr_9`. It also has the one-way wall of test 329.2.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&hidden_walls=many&seed=6&generate=1)

- [ ] **[MUST]** On the **Map**, is there a dashed gold line across the doorway from `room_1` into `corr_9`?
- [ ] **[MUST]** Standing in `room_1`, does that spot look like the rest of the wall (same stone, no hole, no seam)?
- [ ] **[MUST]** Fly through it. Is there a corridor behind it that leads to `room_2`?
- [ ] **[MUST]** From the corridor side, does the panel look like a wall too (a slab in the doorway, not a hole)?
- [ ] **[SHOULD]** Does the panel sit flush with the wall round it, not stick out or sink in?
- [ ] **[SHOULD]** In a rough rock room, does the flat panel still pass for wall, or does it stand out?
- [ ] **[MUST]** Is `room_2` the only room you can't reach without the hidden wall (every other room has a normal way in)?

## 329.2 A wall you can see through one way

In the same build (seed 6), `corr_2` runs from `room_9` to `room_4`, and its end in `room_4`'s wall is a one-way
hidden wall.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&hidden_walls=many&seed=6&generate=1)

- [ ] **[MUST]** On the **Map**, is there a dashed gold line with an arrow at `corr_2`'s end in `room_4`, pointing into `room_4`?
- [ ] **[MUST]** Standing in `room_4`, does that spot look like plain wall?
- [ ] **[MUST]** Fly down `corr_2` from `room_9`. At the end, do you see an open doorway into `room_4`, not a wall?
- [ ] **[SHOULD]** Does the doorway look like a normal doorway from the corridor side (no flicker or half-drawn wall)?

## 329.3 A back door, a drop and a race's way in

Seed 2002 is a raced dungeon: giants' fortress and goblins' warren. It has a one-way wall at the top of a drop
(`corr_0`, in `room_2`), a hidden back door to the boss room (`corr_2`, in `room_9`) and a one-way shortcut (`corr_13`,
in `room_2`).

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&hidden_walls=many&seed=2002&generate=1)

- [ ] **[MUST]** In `room_2`, does `corr_0`'s doorway look like plain wall?
- [ ] **[MUST]** Fly through it. Does `corr_0` then go down to `room_7` (a drop you couldn't climb back up)?
- [ ] **[MUST]** From `corr_0`'s low end, looking back up, does the top still look like a wall?
- [ ] **[MUST]** Does `room_9`'s doorway into `corr_2` look like wall from inside `room_9`?
- [ ] **[SHOULD]** Is `corr_13`'s big doorway in `room_2` (a giant's door) fully covered by its panel, with no gap at the top or sides?
- [ ] **[MUST]** Does every room still have a normal way in (`room_2`, `room_7` and `room_9` included)?

## 329.4 Walk through a hidden wall in the game

The browser view flies, so it can't tell you if a wall lets you walk through. Only the game can.

- The link: build the zone from the 329.1 link, export it, and walk it on the local server with
  [the guide](../GUIDE.md#4-load-a-generated-zone).

- [ ] **[MUST]** Walk into `room_1`'s hidden wall at `corr_9`. Do you pass through it into the corridor?
- [ ] **[MUST]** Does it look like wall right up until you step into it?
- [ ] **[MUST]** Walk back the other way from `room_2`. Do you pass through again?
- [ ] **[MUST]** In `room_4`, walk into the one-way wall at `corr_2`. Do you pass through it?
- [ ] **[MUST]** Walk `corr_2` from `room_9`. Is its end an open doorway in the game too (the back of the wall not drawn)?
- [ ] **[SHOULD]** On the in-game map (**Ctrl+M**), is a wall line drawn across each hidden doorway, as if it were wall?
- [ ] **[SHOULD]** Do NPCs walk through it too (pull one through, if you can)?

## 329.5 Off by default, and the words

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&seed=6&generate=1)

- [ ] **[MUST]** With the **Hidden walls** box on **none** (the link above), is there no dashed gold line on the **Map**?
- [ ] **[MUST]** Is the **Hidden walls** box there for a dungeon and a city, and gone for a wilderness zone?
- [ ] **[SHOULD]** Type the prompt "a goblin warren full of secret passages" and Generate. Does the plan list
      **Hidden walls: many**, and does the **Map** show some?
- [ ] **[SHOULD]** On the **Map**, can you turn the **Hidden walls** layer off and on?

## Known, not this step

- A true one-way wall with no drop (Plane of Mischief's pair of faces) is not built until a client test shows how the
  game treats it: see [step 325's design](../pillars/P-7-engaging/slices/S-325-hidden-walls/design.md#our-one-way-kinds).
- Outdoor dungeons get no hidden walls yet (the box is for dungeon and city only).
- An edit that adds a lock does not yet check for a key put behind a secret wall.
- The 3D view draws a hidden wall as plain wall; there is no glow or marker on it in 3D, only on the **Map**.

## Reference

<details>
<summary>How it works and what the tests check</summary>

- The choice: [`generators/layout.py`](../../generators/layout.py) `_place_hidden_walls`, after the shafts, with its
  own rng `f"{seed}:hidden"`. Places in order: secret room (a dead end's only corridor), shortcut (the way round at
  least 3 times the corridor), climax back door, District link (the host's end, never the Threshold), drop. Shares:
  few 1/8 secret, 1/10 the rest; many 1/2 secret, 1/3 the rest. 50 in 120 one way (stock's share). `hidden_ways`
  keeps every room but the secret rooms reachable there and back on the graph the player finds; `hidden_solvable`
  runs `gate_solvable` with the panels' one-way arcs (`panel_arc`, read by `gate_oneway` and
  [`generators/edits.py`](../../generators/edits.py) `solvable`).
- The panel: [`generators/geometry.py`](../../generators/geometry.py) `add_hidden_wall`, passable faces in the
  material `hidden_<wall>` (the wall's texture, copied by [`generators/builder.py`](../../generators/builder.py)).
  Two planes 2 u apart (Lower Guk's slab); a one-way panel is the room's plane alone, faced into the room; a drop's
  panel keeps both planes at the drop's upper end. [`analyzer/rof2check.py`](../../analyzer/rof2check.py) allows
  passable `hidden_` faces.
- The records: `ZoneSpec` corridor `hidden` (`end`, `way`, `place`), and the `.zone.json` sidecar's `hidden_walls`
  (`hidden_records`: corridor, room, end, way, place, rect, `from`/`to` when one way, `gate: hidden` and `behind` for a
  secret room). Maps: [`generators/eqmap.py`](../../generators/eqmap.py) draws a wall line across the doorway;
  [`generators/mapview.py`](../../generators/mapview.py) the dashed gold layer `hidden`.
- The words: [`ai/rule_planner.py`](../../ai/rule_planner.py) `match_hidden_walls` ("secret passage", "false wall",
  "hidden door", ...: few; "full of", "lots of", "many" before them: many; "no secret passages": none). Control `hidden_walls`
  ([`ai/schema.py`](../../ai/schema.py)), checked by [`server/app.py`](../../server/app.py).

| Seed | Build | Hidden walls (sidecar) |
|---|---|---|
| 6 | graph, moderate, 12, many | `corr_2` shortcut, one way, in `room_4` (from `room_9`); `corr_9` secret, in `room_1`, behind it `room_2` |
| 2002 | the same, fortress:giant + warren:goblin intrusion | `corr_0` drop, one way, in `room_2` (down to `room_7`); `corr_2` climax, in `room_9`; `corr_13` shortcut, one way, in `room_2` (from `room_6`) |

Measured over graph moderate 12, seeds 1-40, and the raced build, seeds 2001-2010: every build at every level passed
the walk gate, corridor continuity, outlines and rof2check.

| Level | Plain, seeds 1-40 | Raced, seeds 2001-2010 |
|---|---|---|
| few | 13 panels (secret 7, shortcut 6), 2 one way | 1 (shortcut, one way) |
| many | 39 panels in 30 zones (secret 17, shortcut 22), 12 one way | 15 in 9 zones (secret 4, shortcut 5, climax 3, link 2, drop 1), 5 one way |

</details>
