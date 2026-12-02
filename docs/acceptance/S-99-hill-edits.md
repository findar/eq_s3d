# Step 99: Hill edits

[Step 99](../pillars/P-6-iterative-feedback/slices/S-99-hill-edits/tasks.md) is part of [P-6, Iterative feedback](../pillars/P-6-iterative-feedback/PLAN.md).

## What changed

You can now make a room bigger, smaller, taller or lower under an outdoor dungeon's hill
([P-6-17](../pillars/P-6-iterative-feedback/OPEN.md#p-6-17)). The room stays inside the hill,
under enough rock, and away from the tunnel you walk in by. The first room, where the tunnel
comes in, can be made taller or lower but not wider, since the tunnel meets its wall.

Each room's depth (how many halls in from the way in it is) now always matches the halls you
walk, in every zone, not only after a room is taken out
([P-6-16](../pillars/P-6-iterative-feedback/OPEN.md#p-6-16)). A room added later counts on from
the right number.

`more loops` on a small hill still says no on most seeds, and now we know why
([P-6-18](../pillars/P-6-iterative-feedback/OPEN.md#p-6-18)): see "Known, not this step".

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test then types an edit into the
**Feedback** box and presses **Apply**. The changed rooms are tinted.

## 99.1 A bigger room under the hill

What it's for: a room under the hill grows, and the hill stays whole over it. You should see
room 1 wider, with its halls still meeting its doors.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&room_count=8&seed=2&generate=1)
- Edit to type: `make room 1 bigger`

- [ ] **[MUST]** After **Apply**, do the notes say room 1 was widened, and by how much?
- [ ] **[MUST]** On the **Map**, is room 1 bigger than before, with every hall still joined to
      it?
- [ ] **[MUST]** In 3D, can you walk in through the tunnel and reach every room, room 1 too?
- [ ] **[MUST]** Does room 1 have walls all round, a floor and a ceiling, with no holes?
- [ ] **[MUST]** Outside, is the hill still whole over room 1 (no hole, no wall showing)?
- [ ] **[MUST]** Press **Undo**. Is the zone just as it was before the edit?

## 99.2 A taller first room, and a wider one says no

What it's for: the first room, where the tunnel comes in, can grow taller, but not wider. You
should see a higher ceiling there and the tunnel still open into it.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&room_count=8&seed=2&generate=1)
- Edits to type, one at a time: `make room 0 taller`, then `make room 0 bigger`

- [ ] **[MUST]** After `make room 0 taller`, is room 0's ceiling higher, and is the tunnel still
      open from outside into it?
- [ ] **[MUST]** Is the hill still whole over room 0?
- [ ] **[MUST]** Does `make room 0 bigger` say the tunnel meets its wall, and make no new
      version?

## 99.3 Depths match the halls

What it's for: the depth numbers on the **Map** count the halls you walk from the way in. On
this kind of zone they used to be off by one for a room or two.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=classic&room_count=8&locks=1&seed=3&generate=1)

- [ ] **[MUST]** On the **Map**, for each room, is its depth number the fewest halls you walk
      from the way in to reach it?
- [ ] **[SHOULD]** Type `add a room` and **Apply**. Is the new room's depth one more than the
      room it hangs off?

## Known, not this step

- `more loops` on a 5-room hill still says no more loops fit on 4 of 6 seeds. Those hills put
  their rooms on two floors; on the top floor the rooms hang off one middle room, so a new loop
  there would run its hall straight through that room, and a loop between the floors would need
  a second stair, which `more loops` doesn't add
  ([P-6-18](../pillars/P-6-iterative-feedback/OPEN.md#p-6-18)).
- A resize clamps to the size that fits, as in
  [step 18](../pillars/P-6-iterative-feedback/slices/S-18-edits/tasks.md); a room already against
  the hill's rock may not grow at all.

<details>
<summary>Reference</summary>

- Depth: `generators/layout.py` `corridor_depths`, called right after `_build_corridors`
  (breadth first from the entrance over the corridors as built, a drop one way). 30 unedited
  zones: 8 disagreed on master `ab92e803`, 0 after; after `add_room`, 8 then 0.
- Resize under a hill: `generators/resize.py` `resize_room(..., check, dress)`;
  `generators/edits.py` `_hill_check` (the room and its corridors inside the Envelope, nothing
  newly meeting the Tunnel or Apron capsules, the entrance room no lower than the Tunnel) and
  `_redress` (the Tunnel's door). 5- and 8-room hills, seeds 1-6, every room by each op at
  0.25: 0 of 312 applied before, 283 after; 24 resized builds through the edit route, 24 pass
  the gate.
- More loops on small hills: see the step 99 commits (`Task: S-99-hill-edits/2`).
  Tests: `tests/test_edits_outdoor.py`, `tests/test_resize.py`.

</details>
