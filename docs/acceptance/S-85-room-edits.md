# Step 85: Room edits

[Step 85](../pillars/P-6-iterative-feedback/slices/S-85-room-edits/tasks.md) is part of [P-6, Iterative feedback](../pillars/P-6-iterative-feedback/PLAN.md).

## What changed

The **Feedback** box can now add rooms and take them out. `add a room` puts a new room beside
another one, joined by a straight, flat hall. `remove room 7` takes a room and its halls out,
and closes the walls its doors were in. Before, both said "not yet supported"
([P-6-1](../pillars/P-6-iterative-feedback/OPEN.md#p-6-1)).

A room the zone can't do without (the way in, or one that is the only way to other rooms) is
not taken out: the notes say why. When a District loses its way in or its boss room, it gets a
new one, so its labels never name a room that is gone
([P-6-12](../pillars/P-6-iterative-feedback/OPEN.md#p-6-12)). And `more loops` on a zone with no
room for a new loop now says so and makes no new version
([P-6-10](../pillars/P-6-iterative-feedback/OPEN.md#p-6-10)).

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test then types an edit into the
**Feedback** box and presses **Apply**. The new or changed rooms are tinted.

## 85.1 Add a room

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&room_count=12&districts=1&seed=2&generate=1)
- Edit to type: `add two rooms`

- [ ] **[MUST]** After **Apply**, do the notes say which two rooms were added, and off which room?
- [ ] **[MUST]** On the **Map**, are there two new rooms, each joined by one hall?
- [ ] **[MUST]** In 3D, can you walk from the old room down the new hall into each new room?
- [ ] **[MUST]** Do the new rooms have walls all round, a floor and a ceiling, with no holes?
- [ ] **[SHOULD]** Do the new rooms look like the rooms around them (the same walls and stone)?
- [ ] **[MUST]** Press **Undo**. Is the zone just as it was before the edit?

## 85.2 Add a room of a kind

- [Link to test](http://localhost:5180/?mode=controls&zone_type=city&seed=50&generate=1)
- Edit to type: `add a forge room`

- [ ] **[MUST]** After **Apply**, is there one new room, joined by one hall?
- [ ] **[SHOULD]** In the room panel, is the new room a forge?
- [ ] **[MUST]** In 3D, can you walk into it?

## 85.3 Remove a room

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&room_count=12&districts=1&seed=2&generate=1)
- Edit to type: `remove room 11`

- [ ] **[MUST]** After **Apply**, do the notes say room 11 and its hall were taken out?
- [ ] **[MUST]** On the **Map**, is room 11 gone, and its hall with it?
- [ ] **[MUST]** In 3D, is the wall where room 11's hall used to start whole again, with no hole
      or doorway to nowhere?
- [ ] **[MUST]** Can you still walk from the way in to every room that is left?
- [ ] **[SHOULD]** Room 11 was the boss room of its District. Do the notes name the room that
      is the boss room now?
- [ ] **[MUST]** Press **Undo**. Is room 11 back?

## 85.4 A room the zone needs stays

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&room_count=12&districts=1&seed=2&generate=1)
- Edits to type, one at a time: `remove room 1`, then `remove room 0`

- [ ] **[MUST]** After `remove room 1`, do the notes say it would cut other rooms off, and is no
      new version made?
- [ ] **[MUST]** After `remove room 0`, do the notes say it is the entrance, and is no new
      version made?

## 85.5 No room for a loop

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=5&seed=1&generate=1)
- Edit to type: `more loops`

- [ ] **[MUST]** Do the notes say no more loops fit these rooms and the zone is unchanged?
- [ ] **[MUST]** Is no new version made (the header still shows v1)?

## Known, not this step

- A room in the middle of a crowded zone may have no free space beside it: `add a room off`
  that room says so. A new room always hangs off by a straight, flat hall; it never makes a
  stair, a loop or a new Level.
- An outdoor dungeon and a wilderness answer that their rooms can't be added or taken out yet
  ([P-6-11](../pillars/P-6-iterative-feedback/OPEN.md#p-6-11) is the same limit for loops).
- A room a bridge crosses is not taken out.
- Each **Apply** draws afresh, so `add a room` puts the room somewhere different each time.

<details>
<summary>Reference</summary>

- `add_room {target?, count 1-3, type?, seed?}` and `remove_room {target}`
  (`generators/edits.py` `_add_room`, `_remove_room`, `_relink`). Both build in full and are
  lasting ops: a replan (`set_verticality`, `set_topology`, a rooms reroll) replays them; an
  added room replays its recorded `seed`.
- add: a ring search over the anchor's four walls (drawn order), door offsets 0, ±0.5, ±1 of
  the wall's free half, gaps of the zone's median hall run (at least 2 corridor widths) times
  1, 1.5, 0.6, sizes from up to four of the anchor District's ordinary rooms at 1 and 0.7.
  Clearance in plan: the new room a corridor width from everything, its hall 2 u from
  everything but its two rooms (rooms, halls, stairwells, wound paths).
- remove: refused for the entrance, a room a Bridge crosses, fewer than three rooms, a removal
  that leaves a room not walkable to and back from the entrance (drops one-way), or an
  unsolvable lock. A gone climax moves to the deepest room left in its District (role and
  boss).
- `more loops`: `set_topology` lays the rooms out again as the replan will
  (`_no_loop_fits`); a `topology_unchanged` answer is the refusal.
- Measured on 9 zones, one candidate per edit: 101 room edits applied, all passing the gate;
  53 refused with a reason. Tests: `tests/test_edits_rooms.py`, `tests/test_edits_topology.py`.

</details>
