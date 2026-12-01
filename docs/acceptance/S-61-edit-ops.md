# Step 61: More edit ops

[Step 61](../pillars/P-6-iterative-feedback/slices/S-61-edit-ops/tasks.md) is part of [P-6, Iterative feedback](../pillars/P-6-iterative-feedback/PLAN.md).

## What changed

The **Feedback** box can now flood a room with water, put lava or ice in it, and take them out
again. It can also make the whole zone flatter or steeper. Before, these edits only said "not
yet supported" ([P-6-1](../pillars/P-6-iterative-feedback/OPEN.md#p-6-1)). Each one changes
only what you asked for, and **Undo** takes you back to the zone as it was.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test then types an edit into the
**Feedback** box and presses **Apply**.

## 61.1 Flood a room

Fill room 3 with water. The water should cover room 3's floor from wall to wall and stop at its
doors. Nothing else in the zone should change.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=8&seed=61&generate=1)
- Edit to type: `flood room 3`

- [ ] **[MUST]** After **Apply**, do the notes say room 3 now has water?
- [ ] **[MUST]** In 3D, is room 3's floor under water, from wall to wall?
- [ ] **[MUST]** Are the other rooms and the halls just as they were, with no water?
- [ ] **[MUST]** Can you still walk (or swim) through room 3 and out the far side?
- [ ] **[MUST]** Press **Undo**. Is room 3 dry again, and the zone just as it was?
- [ ] **[SHOULD]** Press **Redo**. Is the water back?

## 61.2 Put lava in a room

Put a pool of lava in room 4. Lava is a pool in the middle of the room's floor, not a flood.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=8&seed=61&generate=1)
- Edit to type: `put lava in room 4`

- [ ] **[MUST]** After **Apply**, do the notes say room 4 now has lava?
- [ ] **[MUST]** Are the rooms and halls the same shape as before the edit?
- [ ] **[MUST]** Press **Undo**. Does the version you get back say nothing about lava?

## 61.3 Drain the room again

On the flooded zone from 61.1, take the water out. You should get the zone from before the
flood back.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=8&seed=61&generate=1)
- Edits to type, one after the other: `flood room 3`, then `drain room 3`

- [ ] **[MUST]** After the second **Apply**, do the notes say the water was taken out of room 3?
- [ ] **[MUST]** In 3D, is room 3 dry, and does the zone look just like the first version?
- [ ] **[MUST]** Type `drain room 3` again. Does it say room 3 has no water, and make no new
      version?

## 61.4 Reroll rooms keeps the water

A flooded room stays flooded when you press **reroll rooms**, as purposes and locks do since
[step 50](S-50-edit-followups.md).

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=8&seed=61&generate=1)
- Edit to type: `flood room 3`, then press **⟳ reroll rooms**

- [ ] **[MUST]** On the **Map** of the new version, have the rooms moved?
- [ ] **[MUST]** In 3D, is room 3 still under water?

## 61.5 Make the zone flatter, then steeper

Make room 3 a forge first. Then make the zone flatter: the same zone is laid out again with
every room on one floor, and room 3 is still a forge. Then make it steeper again.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=8&seed=61&generate=1)
- Edits to type, one after the other: `make room 3 a forge`, then `flatter`, then
  `more dramatic`

- [ ] **[MUST]** After `flatter`, do the notes say the verticality went from moderate to flat?
- [ ] **[MUST]** In 3D, are all the rooms on one floor, with no ramps or stairs between them?
- [ ] **[MUST]** On the **Map**, is room 3 still a forge?
- [ ] **[MUST]** Type `flatter` again. Does it say the zone is already flat, and make no new
      version?
- [ ] **[MUST]** Press **Undo**. Are the rooms back on their old heights?
- [ ] **[SHOULD]** After `more dramatic` (on the flat version), do some rooms sit far above or
      below the others, joined by ramps or stairs you can walk?
- [ ] **[SHOULD]** On the flat version, press **⟳ reroll rooms**. Are the new rooms all on one
      floor too?

## Known, not this step

- `more loops` and `make it linear` still answer "not yet supported": there is no setting for
  how loopy a zone is yet. Adding and removing a room answer the same
  ([P-6-1](../pillars/P-6-iterative-feedback/OPEN.md#p-6-1)).
- A flatter or steeper zone is laid out again, so the rooms can move and change size, not only
  their heights. The seed stays the same, so going back to the old level gives the old zone.

<details>
<summary>Reference</summary>

- The ops: `add_region {target, kind: water|lava|ice}` and `remove_region {target, kind?}`
  (`generators/edits.py`). Water floods the whole room to its race's water line, as the
  semantic pass floods a room (`semantics._add_room_region`), and brings the `liquid_water`
  material, so it is built in full; lava and ice are a pool volume in the room's middle, built
  from the parent's saved stages. Draining the last water takes the material out too.
- `set_verticality {level | delta}` sets the version's `request.json` `plan` (and `controls`)
  `verticality` and plans the zone again at the same seeds, replaying its kept `edits`
  (`server/app.py` `_edited_request`, `_build_edit`). Seed 61: `flatter` gives one floor
  height (from five), the forge stays, and `more dramatic` on the flat version gives three.
  Asking for the level it has, or a step past flat or dramatic, is refused.
- A room that already has that kind refuses `add_region`; a room with none refuses
  `remove_region`. Both are kept in the version's `request.json` `edits` and replayed by a
  rooms reroll (`generators.rebuild.replay`).
- Tests: `tests/test_edits_ops.py` (through the edit route: only `regions` and `materials`
  change, the parent's files are untouched, draining gives the parent's `.eqg` byte for byte,
  and a rooms reroll keeps the water; a verticality edit changes only the request's
  `verticality`, keeps the edits, and going back gives the parent's `.eqg`), `tests/test_edits.py`.

</details>
