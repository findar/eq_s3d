# Step 340: Hidden wall ends

[Step 340](../pillars/P-7-engaging/slices/S-340-hidden-wall-ends/tasks.md) is part of
[P-7, Engaging](../pillars/P-7-engaging/PLAN.md). It fixes what you saw at
[step 329](S-329-hidden-walls-build.md), for
[S-340-Req-1](../pillars/P-7-engaging/slices/S-340-hidden-wall-ends/requirements.md#s-340-req-1),
[S-340-Req-2](../pillars/P-7-engaging/slices/S-340-hidden-wall-ends/requirements.md#s-340-req-2) and
[S-340-Req-3](../pillars/P-7-engaging/slices/S-340-hidden-wall-ends/requirements.md#s-340-req-3).
Waiting on your look ([task 3](../pillars/P-7-engaging/slices/S-340-hidden-wall-ends/cards/03-look.md)).

## What changed

You said: "i can't visualize the one way in map, but note unless specified a one way wall usually looks like a solid
wall once you pass through" and "if it's a backdoor into the room it should be disguised on both ends of the
corridor".

- **The map shows one-way walls.** On the **Map**, a one-way hidden wall is now **pink**, thicker than the gold
  two-way ones, with a big arrow through it that points the way you can walk. The key lists it as "one-way hidden
  wall".
- **A one-way wall is a wall from both sides.** Before, you could see through it from the corridor (an open
  doorway). Now it looks like plain wall from both sides. You walk through it one way. Once you are through, the
  wall behind you is solid: you bump into it and can't go back that way.
- **A back door is hidden at both ends.** A shortcut or a back way into the boss room now has a hidden wall at
  **each** end of its corridor, so neither room shows a doorway. A one-way back door lets you in at one end and out
  at the other, and is solid behind you both times. A secret room still has one hidden wall, at the room you find it
  from.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each link builds a 12-room graph dungeon with moderate height
and many hidden walls. Click **Map** to find the corridor and rooms named in each test, then fly there in 3D. The 3D
view flies through walls, so it can only show you how a wall looks; test 340.4 is in the game, on the local server,
and tells you which way you can walk.

## 340.1 A one-way wall on the map

Seed 6: `corr_2` runs from `room_9` to `room_4` and is a one-way back door, walked from `room_9` into `room_4`.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&hidden_walls=many&seed=6&generate=1)

- [ ] **[MUST]** On the **Map**, are there two pink dashed lines on `corr_2`, one in `room_9`'s wall and one in `room_4`'s wall?
- [ ] **[MUST]** Does the arrow on the `room_9` line point out of `room_9`, into the corridor?
- [ ] **[MUST]** Does the arrow on the `room_4` line point into `room_4`?
- [ ] **[MUST]** Can you tell the pink one-way walls from the gold two-way one (`corr_9`, in `room_1`) at a glance?
- [ ] **[SHOULD]** Does the key show a "one-way hidden wall" row, and does hovering a line name its corridor and the way?

## 340.2 A one-way wall looks like wall from both sides

The same build (seed 6), `corr_2`.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&hidden_walls=many&seed=6&generate=1)

- [ ] **[MUST]** Standing in `room_9`, does `corr_2`'s doorway look like plain wall?
- [ ] **[MUST]** Fly through it into `corr_2` and turn round. Does the way you came look like wall too (not a doorway)?
- [ ] **[MUST]** At the far end of `corr_2`, does the way into `room_4` look like wall from the corridor?
- [ ] **[MUST]** Fly through into `room_4` and turn round. Does that spot look like plain wall?
- [ ] **[SHOULD]** Is there no gap, flicker or see-through spot round any of the four faces?

## 340.3 A back door hidden at both ends

Seed 16: `corr_0`, a two-way shortcut between `room_8` and `room_9`. Seed 2002 (raced): `corr_2`, a two-way back door
into the boss room (`room_11`), between `room_10` and `room_11`.

- [Link to test (seed 16)](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&hidden_walls=many&seed=16&generate=1)
- [Link to test (seed 2002)](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&hidden_walls=many&seed=2002&generate=1)

- [ ] **[MUST]** Seed 16: on the **Map**, is there a gold dashed line at both ends of `corr_0`?
- [ ] **[MUST]** Seed 16: from inside `room_8`, and from inside `room_9`, does `corr_0`'s doorway look like plain wall?
- [ ] **[MUST]** Seed 2002: from inside the boss room, does `corr_2`'s doorway look like plain wall? And from the other room?
- [ ] **[MUST]** Does each of these rooms still have a normal, open way in?
- [ ] **[SHOULD]** From inside the corridor, does each end look like wall (a slab), not a hole?

## 340.4 Walk a one-way wall in the game

- The link: build the zone from the 340.1 link, export it, and walk it on the local server with
  [the guide](../GUIDE.md#4-load-a-generated-zone).

- [ ] **[MUST]** In `room_9`, walk into `corr_2`'s wall. Do you pass through into the corridor?
- [ ] **[MUST]** Turn round and walk back. Do you bump into a solid wall?
- [ ] **[MUST]** Walk to the far end and into `room_4`'s wall. Do you pass through into `room_4`?
- [ ] **[MUST]** From `room_4`, walk back into that spot. Is it solid?
- [ ] **[MUST]** Walk `corr_9` (in `room_1`, the secret room's wall) both ways. Do you pass through both ways?
- [ ] **[SHOULD]** On the in-game map (**Ctrl+M**), is a wall line drawn across each hidden doorway, both ends of `corr_2` too?

If the game lets you walk back through a one-way wall, or blocks you going in, say which: the game then treats a
wall's two sides alike, and a one-way wall needs another build.

## Known, not this step

- A one-way wall you can see through from one side (step 329's kind) is not offered any more. A prompt asking for a
  visible one isn't read yet.
- The walk check in the build reads a one-way wall as open both ways; which way it is walked is kept by the room graph
  (the never-a-trap check and the key check), as at step 329.
- The server's map is built from the solid faces too, so NPCs are blocked by a one-way wall both ways.

## Reference

<details>
<summary>How it works and what the tests check</summary>

- The panel: [`generators/geometry.py`](../../generators/geometry.py) `add_hidden_wall`. Two planes 2 u apart in
  `hidden_<wall>`, the wall's texture. Two-way: both passable. One way (flat corridor, `layout.panel_arc`, walked into
  the `end` room): the plane facing the way in passable, the far plane solid (`flags` 0). A drop's panel stays both
  passable at the drop's upper end. `hidden_ends`: a `shortcut` or `climax` panel (`HIDDEN_BACK_DOORS`) fills both
  doorways; `secret`, `link` and `drop` one.
- The placement: [`generators/layout.py`](../../generators/layout.py) `_place_hidden_walls` takes a back door only
  when both its doorways are clear of other doors (`hidden_doorway_clear`); `hidden_ways`, `hidden_solvable`,
  `gate_oneway` and [`generators/edits.py`](../../generators/edits.py) `solvable` read the one way as before.
- The walk gate: [`analyzer/traverse.py`](../../analyzer/traverse.py) `build_walk_surface` never reads a `hidden_`
  face as a wall (`_hidden_faces`), so a one-way panel's solid far face reads open, as every panel read at step 329.
- The maps: [`generators/mapview.py`](../../generators/mapview.py) `_hidden_marks` (one record per panel from
  `hidden_records`; one way in `_ONE_WAY_STROKE` with an arrow out of or into its room), the key row;
  [`generators/eqmap.py`](../../generators/eqmap.py) a wall line across each panel's doorway. The sidecar's
  `hidden_walls` has one record per panel, `end` naming its doorway.
- Tests: [`tests/test_hidden_walls.py`](../../tests/test_hidden_walls.py).

| Seed | Build | Hidden walls (sidecar, one record per panel) |
|---|---|---|
| 6 | graph, moderate, 12, many | `corr_2` shortcut, one way `room_9` to `room_4`, panels in `room_9` and `room_4`; `corr_9` secret, in `room_1` |
| 16 | the same | `corr_0` shortcut, two way, panels in `room_8` and `room_9` |
| 2002 | the same, fortress:giant + warren:goblin intrusion | `corr_2` climax, two way, panels in `room_11` (the boss room) and `room_10` |

Re-read on master 2026-12-14 (the server's `/api/generate`, each validated in one attempt): seed 6 is unchanged; seed 7
now has only a one-way shortcut (`corr_8`, `room_9` to `room_7`) and seed 2001 only a `link` wall, so 340.3 moved to
seeds 16 and 2002. Each of `room_8`, `room_9`, `room_10` and `room_11` there keeps another corridor with no hidden wall.

Measured over graph moderate 12, seeds 1-40, and the raced build, seeds 2001-2010 (builds, the walk gate with corridor
continuity, rof2check and `edits.solvable`):

| Level | Plain, seeds 1-40 | Raced, seeds 2001-2010 |
|---|---|---|
| few | 13 corridors in 13 zones (secret 7, shortcut 6), 2 one way; 6 back doors, all hidden at both ends | 3 in 2 zones (climax 1, shortcut 1, drop 1), 2 one way; 2 back doors, both ends |
| many | 39 in 30 zones (secret 17, shortcut 22), 12 one way; 22 back doors, all both ends (12 one way) | 19 in 9 zones (climax 5, shortcut 8, secret 4, drop 1, link 1), 7 one way; 13 back doors, both ends (6 one way) |

Every build: walk gate 40/40 and 10/10 (rooms 480/480 and 120/120), rof2check 40/40 and 10/10, solvable 40/40 and
10/10.

</details>
