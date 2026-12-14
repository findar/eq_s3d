# Step 346: Entryways

[Step 346](../pillars/P-7-engaging/slices/S-346-entryways/tasks.md) is part of
[P-7, Engaging](../pillars/P-7-engaging/PLAN.md), for
[S-346-Req-2](../pillars/P-7-engaging/slices/S-346-entryways/requirements.md#s-346-req-2).
Waiting on your look ([task 4](../pillars/P-7-engaging/slices/S-346-entryways/cards/04-look.md)).

## What changed

You said: "almost every everquest dungeon has some kind of entryway, usually a Z or L shape connecting to the first
room."

- **Every dungeon has an entryway.** You no longer start inside the first room. You start in a passage that leads to
  it. The passage is shaped like a **Z** or an **L**, about half and half, like the stock dungeons
  ([the survey](../pillars/P-7-engaging/slices/S-346-entryways/design.md#what-stock-does)).
- **It is a dead end behind you.** The far end of the passage is a plain wall. The zone line fills the last bit of it,
  behind where you stand, so you never walk past it to reach the first room.
- **It is the size of the people who built it.** A human dungeon's passage is about 18 u wide and 120 to 270 u long.
  A giant's is about 66 u wide and 440 to 930 u long.
- **It is not a room.** The first room is still the entrance: the pacing and gating notes don't change, and no
  hidden wall, drop or gate is put in the passage.
- **Cities don't get one** (their gate is the way in), nor do outdoor dungeons (you walk in from the ground).

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each link builds a 12-room graph dungeon with moderate
height. Click **Map** to see the passage: it is the thin corridor that leaves the green entrance room and goes
nowhere else. Then fly to it in 3D. The 3D view flies through walls and does not start where a player would, so test
346.4 is in the game, on the local server, and tells you where you land.

## 346.1 A Z entryway

Seed 9: the passage leaves `room_0` by its west wall, goes out, steps sideways, and goes out again (legs about 49,
50 and 73 u).

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&seed=9&generate=1)

- [ ] **[MUST]** On the **Map**, does a corridor leave `room_0` and end in a dead end, with no other room on it?
- [ ] **[MUST]** Is it shaped like a Z: out, a sideways step, then out again the same way?
- [ ] **[MUST]** In 3D, is the dead end a solid wall (not a hole into the dark)?
- [ ] **[MUST]** Is the passage floor level, with no step or gap where it meets `room_0`?
- [ ] **[SHOULD]** Does the passage use the same wall and floor look as `room_0`?

## 346.2 An L entryway

Seed 1: the passage leaves `room_0` by its south wall and turns once (legs about 123 and 116 u).

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&seed=1&generate=1)

- [ ] **[MUST]** On the **Map**, does a corridor leave `room_0`'s south side and turn once to a dead end?
- [ ] **[MUST]** In 3D, can you see down each leg, with the corner between them clear?
- [ ] **[MUST]** Is the dead end a solid wall?
- [ ] **[SHOULD]** Does it look like a hand-made way in, not a stray corridor?

## 346.3 A giant's entryway

Seed 2006 (raced, fortress:giant + warren:goblin): a wide Z passage off `room_0`'s west wall, about 66 u wide and
720 u long.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2006&generate=1)

- [ ] **[MUST]** On the **Map**, is there a long Z passage off `room_0` that ends in a dead end?
- [ ] **[MUST]** In 3D, is it much wider and taller than a human passage, sized for giants?
- [ ] **[SHOULD]** Does it feel about as long as the way into a stock giant zone, not endless?

## 346.4 Walk in from the zone-in, in the game

- The link: build the zone from the 346.1 link (then 346.2), export it, and walk it on the local server with
  [the guide](../GUIDE.md#4-load-a-generated-zone).

- [ ] **[MUST]** When you zone in, are you standing in the passage, near its dead end, not in a room?
- [ ] **[MUST]** Is the dead end's wall just behind you (a few steps), with the passage ahead of you?
- [ ] **[MUST]** Walk the passage. Do you reach `room_0` without jumping, sliding or getting stuck?
- [ ] **[MUST]** Do you land on the floor (not fall through it, not stuck in a wall)?
- [ ] **[SHOULD]** Walk back to the dead end. Is it a solid wall you bump into?
- [ ] **[SHOULD]** Is it about as long a walk as the way into Befallen, Unrest or Mistmoore?

If you land somewhere else, say where: the safe point is written in the zone's SQL, and the game may lift you.

## Known, not this step

- No straight entryways yet: stock has some, mostly short stubs ([follow-up 2](../pillars/P-7-engaging/slices/S-346-entryways/archive.md#follow-ups)).
- The passage is level and as tall as other corridors; stock ones are sometimes taller, or climb ([follow-ups 3 and 4](../pillars/P-7-engaging/slices/S-346-entryways/archive.md#follow-ups)).
- No door or gate on the passage, and no light in it ([follow-ups 5 and 8](../pillars/P-7-engaging/slices/S-346-entryways/archive.md#follow-ups)).
- The **Map** doesn't mark the zone-in yet ([follow-up 6](../pillars/P-7-engaging/slices/S-346-entryways/archive.md#follow-ups)).

## Reference

<details>
<summary>How it works and what the tests check</summary>

- The passage: [`generators/layout.py`](../../generators/layout.py) `_add_entryway`, run last in a dungeon's layout
  from its own salted rng. A `CorridorSpec` with `entryway` `"z"` or `"l"` and no `to_room`
  ([`generators/zone_spec.py`](../../generators/zone_spec.py)). Z: the length 20 to 45 H, the jog 0.25 to 0.55 of it,
  the two stubs equal. L: each leg 7 to 23 H. It leaves a wall of the entrance room that has no door, facing away from
  the other rooms first; it keeps half its width from rooms, never crosses a corridor or stairwell, and keeps the walk
  gate's 16 u cell rule.
- Routing: [`generators/routing.py`](../../generators/routing.py) `entry_wall` and `corridor_route` (an L's second leg
  turns by the `entryway` field).
- The end wall: [`generators/geometry.py`](../../generators/geometry.py) `add_end_wall`.
- The safe point: `layout.entryway_landing`, on the passage's line max(15% of its length, 3 H) from the dead end,
  5 u over the floor; [`generators/builder.py`](../../generators/builder.py) puts it back on the built (wound) line.
- The zone line: `layout.entryway_zoneline` (from [`ai/expand.py`](../../ai/expand.py)), 2 H deep against the end
  wall.
- Skipped by the room graph: `layout.room_links` (gates, drops, hidden walls, shafts and the pacing read rooms only).
- The walk gate: [`analyzer/traverse.py`](../../analyzer/traverse.py) `corridor_continuity` walks it from the room to
  its dead end.
- The sidecar's `layout.entryway`: the corridor, shape, legs, length, width, room and wall.
- Tests: [`tests/test_entryway.py`](../../tests/test_entryway.py).

| Seed | Build | Entryway (sidecar) |
|---|---|---|
| 9 | graph, moderate, 12 | Z off `room_0` W, legs 48.6, 50.4, 73.0 u (172.0 u), 18 u wide |
| 1 | the same | L off `room_0` S, legs 123.2, 116.0 u (239.2 u), 18 u wide |
| 2006 | the same, fortress:giant + warren:goblin intrusion | Z off `room_0` W, legs 302.2, 267.3, 149.2 u (718.7 u), 66 u wide |

Re-read on master 2026-12-14 (the server's `/api/generate`, each validated in one attempt): seeds 1, 3 and 2001 now
build an L, a straight passage and an L, so the tests moved to seeds 9, 1 and 2006. Master also builds straight,
winding and U passages.

Measured over graph moderate 12, seeds 1-40, and the raced build, seeds 2001-2010 (`generate_validated`: the walk
gate with corridor continuity, rof2check), before and after this step:

| | Plain, seeds 1-40 | Raced, seeds 2001-2010 |
|---|---|---|
| Entryways | 40 of 40: Z 19, L 21 | 10 of 10: Z 5, L 5 |
| Length, width | 122.6 to 267.0 u (20 to 45 H), median 212.9; 18 u | 443.3 to 926.8 u, median 646.2; 66 u |
| Safe point in the passage | 40 of 40 (one under a room 102 u over it) | 10 of 10 |
| Built first try, before and after | 40 and 40 | 10 and 10 |
| Rooms reached, before and after | 480/480 and 480/480 | 120/120 and 120/120 |
| Corridors continuous, rof2check | 40, 40 | 10, 10 |
| Pacing (depths and roles) unchanged | 40 of 40 | 10 of 10 |

</details>
