# Step 50: Edit follow-ups

[Step 50](../pillars/P-6-iterative-feedback/slices/S-50-edit-followups/tasks.md) is part of [P-6, Iterative feedback](../pillars/P-6-iterative-feedback/PLAN.md).

## What changed

Two fixes to [step 18](S-18-edits.md)'s Feedback box. When you change a room's purpose or lock
a room and then press **reroll rooms**, the new rooms keep your changes. Before, the reroll
quietly threw them away ([P-6-2](../pillars/P-6-iterative-feedback/OPEN.md#p-6-2)). And the
color that shows what an edit changed now covers each room's real floor, in every kind of zone,
and the halls the edit changed too. Before, rooms in a classic dungeon or a city got a round
spot, and halls got nothing ([P-6-3](../pillars/P-6-iterative-feedback/OPEN.md#p-6-3)).

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test then types an edit into the
**Feedback** box and presses **Apply**.

## 50.1 Reroll rooms keeps your edits

Make one room a forge and lock another, then reroll the rooms. The rooms move, but room 3 is
still a forge and the way into room 5 is still locked.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=8&seed=50&generate=1)
- Edit to type: `make room 3 a forge and lock the way into room 5`

- [ ] **[MUST]** After **Apply**, do the notes say room 3 is now a forge and the way into room 5
      is locked?
- [ ] **[MUST]** Press **⟳ reroll rooms**. On the **Map** of the new version, have the rooms
      moved?
- [ ] **[MUST]** On that **Map**, is room 3 still a forge?
- [ ] **[MUST]** Is there still a lock on the way into room 5, with its key in a room you can
      reach before it?
- [ ] **[SHOULD]** Press **⟳ reroll rooms** again on the new version. Are both still there?

## 50.2 A classic dungeon's room and hall are colored by their real shape

Make a room bigger in a classic dungeon. The color should fill the room's floor edge to edge, a
rectangle, not a round spot in its middle. The hall the change moved should be colored too,
along its whole length, up and down any ramp.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=classic&room_count=8&verticality=dramatic&seed=50&generate=1)
- Edit to type: `make room 2 bigger`

- [ ] **[MUST]** Is room 2's whole floor colored, out to its walls, and nothing past them?
- [ ] **[MUST]** Is the hall that leads out of room 2 colored from door to door?
- [ ] **[MUST]** Do no other rooms or halls have color?
- [ ] **[SHOULD]** Where the hall slopes, does its color follow the floor up the slope?

## 50.3 A city's room and halls are colored by their real shape

The same in a city: a bigger room 4 is colored as its own rectangle, and both halls it moved
are colored.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=city&seed=50&generate=1)
- Edit to type: `make room 4 bigger`

- [ ] **[MUST]** Is room 4's whole floor colored, out to its walls, and nothing past them?
- [ ] **[MUST]** Are both halls at room 4 colored from door to door?
- [ ] **[SHOULD]** Does the color go away when you press **Undo** or open another version?

## Known, not this step

- A version built before step 50 still shows the old round spot when an edit opens it, and no
  hall color: its file has no shapes to draw.
- **Regenerate** makes a new zone, so it keeps none of your edits.

<details>
<summary>Reference</summary>

- 50.1: the edit is `[{set_purpose room_3 forge}, {add_lock room_5}]`; its version's
  `request.json` keeps them as `edits`, and a rebuild that plans again replays them
  (`generators.rebuild.replay`). On the build machine, six random rooms seeds of that zone kept
  both (2026-11-30); one that can't take an edit warns `edit_not_replayed:<why>`.
- 50.2: `widen_room room_2 by 0.25` moves `corr_1` (seed 50); rooms 1, 3 and 4 can't widen there
  (a ramp would get too steep).
- 50.3: `widen_room room_4 by 0.25` moves `corr_0` and `corr_2` (seed 50).
- The shapes are the sidecar's `edit.tint` (`generators/edit_tint.py`): a room's wall rings or
  box, a corridor's floor strips with heights; drawn by `web/src/scene.ts` `drawTint`.
- Tests: `tests/test_edits_rebuild.py`, `tests/test_edit_tint.py`.

</details>
