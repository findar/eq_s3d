# Step 93: Outdoor edits

[Step 93](../pillars/P-6-iterative-feedback/slices/S-93-outdoor-edits/tasks.md) is part of [P-6, Iterative feedback](../pillars/P-6-iterative-feedback/PLAN.md).

## What changed

The **Feedback** box now works on the rooms under an outdoor dungeon's hill. `more loops`,
`fewer loops` and `make it linear` join its rooms another way
([P-6-11](../pillars/P-6-iterative-feedback/OPEN.md#p-6-11)). `add a room` and `remove room 5`
add and take out rooms ([P-6-14](../pillars/P-6-iterative-feedback/OPEN.md#p-6-14)). Before,
all of them said an outdoor dungeon's rooms can't be changed yet.

A new room stays inside the hill, under enough rock, and away from the tunnel you walk in by.
A wilderness has no rooms, so it still says no, and says why.

When a room is taken out, every room's depth (how many halls in from the way in it is) is
counted again, and a hall is no longer called a drop's way back once the drop is gone
([P-6-15](../pillars/P-6-iterative-feedback/OPEN.md#p-6-15)).

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test then types an edit into the
**Feedback** box and presses **Apply**. The new or changed rooms are tinted.

## 93.1 More loops under the hill

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&room_count=8&seed=2&generate=1)
- Edit to type: `more loops`

- [ ] **[MUST]** After **Apply**, do the notes say the rooms were planned again with more loops?
- [ ] **[MUST]** On the **Map**, is there now a ring: a way round from one room back to it
      without walking the same hall twice?
- [ ] **[MUST]** In 3D, can you walk in through the tunnel and reach every room?
- [ ] **[MUST]** Does the hill look whole from outside, with no room or hall poking out of the
      ground?
- [ ] **[MUST]** Press **Undo**. Is the zone just as it was before the edit?

## 93.2 Make it linear

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&room_count=12&seed=1&generate=1)
- Edit to type: `make it linear`

- [ ] **[MUST]** After **Apply**, on the **Map**, is there no ring left: one way only to each
      room?
- [ ] **[MUST]** In 3D, can you walk in through the tunnel and reach every room?

## 93.3 Add a room under the hill

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&room_count=8&seed=2&generate=1)
- Edit to type: `add a room`

- [ ] **[MUST]** After **Apply**, do the notes say which room was added, and off which room?
- [ ] **[MUST]** On the **Map**, is there one new room, joined by one hall?
- [ ] **[MUST]** In 3D, can you walk from the old room down the new hall into the new room?
- [ ] **[MUST]** Does the new room have walls all round, a floor and a ceiling, with no holes?
- [ ] **[MUST]** Outside, is the hill still whole over the new room (no hole, no wall showing)?
- [ ] **[MUST]** Is the tunnel still open from outside into the first room?
- [ ] **[MUST]** Press **Undo**. Is the zone just as it was before the edit?

## 93.4 Remove a room under the hill

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&room_count=8&seed=2&generate=1)
- Edit to type: `remove room 5`

- [ ] **[MUST]** After **Apply**, do the notes say room 5 and its hall were taken out?
- [ ] **[MUST]** On the **Map**, is room 5 gone, and its hall with it?
- [ ] **[MUST]** In 3D, is the wall where room 5's hall used to start whole again, with no hole
      or doorway to nowhere?
- [ ] **[MUST]** Is the tunnel still open from outside into the first room?
- [ ] **[MUST]** Can you still walk from the tunnel to every room that is left?
- [ ] **[MUST]** Press **Undo**. Is room 5 back?

## 93.5 A wilderness says no

- [Link to test](http://localhost:5180/?mode=controls&zone_type=wilderness&seed=4&generate=1)
- Edits to type, one at a time: `add a room`, then `more loops`

- [ ] **[MUST]** Do the notes say a wilderness has no rooms, and is no new version made?

## Known, not this step

- A small hill may have no room for a new loop: `more loops` then says no more loops fit these
  rooms under the hill, and makes no new version.
- A new room always hangs off by a straight, flat hall, as in
  [step 85](S-85-room-edits.md); beside a room with no free space under the hill it says so.
- A prompt's loop words still pick an outdoor dungeon's rule set, not its loops (only the
  edit sets them).
- Rooms can't be made bigger or smaller under a hill yet.

<details>
<summary>Reference</summary>

- `set_topology` on an outdoor dungeon: `ai/expand.py` passes `plan.topology` to
  `outdoor_dungeon_spec`, `layout_in_envelope` sets it on the layout; each Envelope attempt
  runs `_looped` (a looped pass counts only when it fits the Envelope). `_no_loop_fits`
  measures the replan: refused unless it has more loops than the version.
- `add_room` under a hill (`generators/edits.py` `_Hill`): the new room and its hall inside the
  Envelope (saved Rock_Cover and floor limit, the ground as the Apron digs it), clear of the
  Tunnel and Apron capsules (`stages.entrance_keep_clear`). The walls are drawn again with
  the Tunnel's door (`outdoor_dungeon.tunnel_doors`).
- `remove_room`: `_true_depths` (corridor hops from the entrance, drops one way) and
  `_stale_returns` (a return stays only while its District pair's other links all drop).
- Measured: see the step 93 commits (`Task: S-93-outdoor-edits/1`, `/2`, `/3`).
  Tests: `tests/test_edits_outdoor.py`, `tests/test_edits_rooms.py`.

</details>
