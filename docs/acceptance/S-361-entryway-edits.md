# Step 361: Entryway edits

[Step 361](../pillars/P-7-engaging/slices/S-361-entryway-edits/tasks.md) is part of
[P-7, Engaging](../pillars/P-7-engaging/PLAN.md), for
[S-361-Req-1](../pillars/P-7-engaging/slices/S-361-entryway-edits/requirements.md#s-361-req-1) and
[P-7-150](../pillars/P-7-engaging/OPEN.md#p-7-150).
Waiting on your look ([task 3](../pillars/P-7-engaging/slices/S-361-entryway-edits/cards/03-look.md)).

## What changed

Since [step 346](S-346-entryways.md) every dungeon starts in a passage (the entryway) that leads to the first room.
This step makes the edits in the **Feedback** box treat that passage right.

- **A new room is no longer pushed far away.** `add a room` stands a new room off its neighbour by the usual gap
  between rooms. It used to count the long entryway as one of those gaps. In a giant's dungeon that made the gap
  about twice as long as it should be.
- **The zone line goes with the passage.** When you make the first room bigger or smaller, the passage moves with
  its wall (it already did). Now the zone line at the passage's dead end moves too, so it stays behind where you land.
- **Nothing else changed for the passage.** Every edit was tried on both test zones: none cuts the passage off, lets
  a room or hall run into it, or leaves it floating. There is no "move a room" edit; bigger and smaller are the ones
  that move a wall.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test then types an edit into the **Feedback** box and
presses **Apply**. The changed rooms are tinted. Click **Map** to see the passage: the thin corridor that leaves the
green entrance room and goes nowhere else.

## 361.1 A bigger first room, and its passage

What it's for: the first room grows, and its passage moves out with the wall it leaves by. You should see the same Z
passage, just as long, still joined to `room_0`'s south wall.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&seed=1&generate=1&focus=room_0)
- Edit to type: `make room 0 bigger`

- [ ] **[MUST]** After **Apply**, is `room_0` bigger on the **Map**, with the passage still leaving its south wall?
- [ ] **[MUST]** Is the passage the same Z shape and length as before, ending in a dead end?
- [ ] **[MUST]** In 3D, is there a doorway where the passage meets `room_0`, with no wall across it and no gap?
- [ ] **[MUST]** Does the passage miss every other room and hall (nothing runs into it or through it)?
- [ ] **[MUST]** Press **Undo**. Is the zone just as it was?

## 361.2 A smaller first room

What it's for: the same, the other way. The passage comes in with the wall.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&seed=1&generate=1&focus=room_0)
- Edit to type: `make room 0 smaller`

- [ ] **[MUST]** Is `room_0` smaller, with the passage still joined to its south wall?
- [ ] **[MUST]** In 3D, can you fly from the passage's dead end into `room_0` with no wall or gap in the way?

## 361.3 New rooms beside the first room

What it's for: rooms added beside the first room stand clear of the passage, and the passage is left just as it
was.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&seed=1&generate=1&focus=room_0)
- Edit to type: `add three rooms off room 0`

- [ ] **[MUST]** On the **Map**, are there three new rooms, none on top of the passage or its hall crossing it?
- [ ] **[MUST]** Is the passage the same as before (same wall, same shape, same dead end)?
- [ ] **[MUST]** In 3D, can you walk from the passage into `room_0` and on into each new room?

## 361.4 A giant's dungeon: new rooms stand at a normal gap

What it's for: in a giant's dungeon the passage is very long (about 575 u). New rooms used to stand twice as far
out as the halls between its rooms. Now they stand about as far as the other rooms do.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2001&generate=1&focus=room_0)
- Edits to type, one at a time (press **Undo** between them): `add a room off room 0`, then `make room 0 bigger`

- [ ] **[MUST]** After `add a room off room 0`, is the new room's hall about as long as the other halls round
      `room_0`, not much longer?
- [ ] **[MUST]** Is the long Z passage off `room_0`'s west wall still the same, with nothing running into it?
- [ ] **[MUST]** After `make room 0 bigger`, is the passage still joined to `room_0`'s west wall, the same shape?
- [ ] **[SHOULD]** In 3D, does the bigger room still look right where the passage comes in (wall each side of the
      doorway, no hole)?

## Known, not this step

- No "move a room" edit exists yet; making a room bigger or smaller is how a wall moves.
- The zone line only exists when the request asks for one (a prompt naming a zone line); the links above have none,
  so 361.1 can't show it. The tests check it ([`tests/test_edits_rooms.py`](../../tests/test_edits_rooms.py)).
- Other things about the passage itself (straight ones, a light, a door) are the
  [step 346 follow-ups](../pillars/P-7-engaging/slices/S-346-entryways/archive.md#follow-ups).

## Reference

<details>
<summary>How it works and what was measured</summary>

- [`generators/edits.py`](../../generators/edits.py): `_ring` (the gap and the hall a new room copies) and
  `_join_halls` read `layout.room_links`, the halls between rooms, not the entryway; `_relink` too.
  `_carry_entry_zonelines` moves a zone line in the passage by the same move a resize gave the passage
  ([`generators/resize.py`](../../generators/resize.py) moves the passage with its wall).
- Tests: [`tests/test_edits_rooms.py`](../../tests/test_edits_rooms.py)
  `test_add_room_counts_no_entryway_and_keeps_it_joined`,
  `test_a_resized_entrance_room_takes_its_zone_line_with_the_entryway`.

Every edit tried on graph moderate 12, plain seed 1 (a Z off `room_0` S, 264.4 u, 18 u wide) and raced seed 2001
(fortress:giant + warren:goblin intrusion, a Z off `room_0` W, 575.5 u, 66 u wide), the entryway checked after each
(still out of the entrance room's open wall with its door cut, clear in plan of every room and hall on its storey,
the safe point on it), before and after this step:

| Edit | Plain 1 | Raced 2001 |
|---|---|---|
| set_purpose, reroll_room, reroll_decor, set_decor_level, set_verticality | applied, joined | applied, joined |
| add_lock on `room_2`, `room_3` (`room_1`: refused, it would shut every room off) | applied, joined | applied, joined |
| widen, narrow, taller, lower `room_0` and `room_1` | applied, joined | applied, joined |
| add_room off `room_0` (1, 2, 3), off a drawn room | applied, joined | applied, joined |
| add_room off `room_1` | refused (no free space) | applied, joined |
| remove_room, each room | 4 applied, joined; 7 refused (would cut the zone); `room_0` refused (the entrance) | 5 applied, joined; 6 refused; `room_0` refused |
| add_region in `room_0` (water, lava, ice, basin, slime, fissure) | applied, joined | applied, joined (basin, slime: no room) |
| set_topology looped | refused (no loop fits) | refused |

No edit cut the entryway off, floated it or ran into it, before or after. What was wrong, and is fixed:

| | Before | After |
|---|---|---|
| Median hall run (the gap a new room stands off), plain 1 | 62.2 u (the entryway's 260.4 u counted) | 58.1 u |
| The same, raced 2001 | 377.8 u (the entryway's 571.6 u counted) | 181.0 u |
| A zone line in the entryway after `room_0` widens or narrows by 0.25 / 0.5 (plain 1 asking for one) | 10.2 / 20.4 u off its place at the end wall | 0.0 u |

Built through `/api/edit` (one candidate, the walk gate first try) at both seeds, before and after: widen `room_0` by
0.5, narrow it by 0.3, add three rooms off `room_0`, add two rooms off a drawn room, remove `room_5`, widen `room_1` by
0.5: 12 of 12 built and passed, each with the entryway joined and the safe point on it.

</details>
