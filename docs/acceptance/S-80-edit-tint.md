# Step 80: Edit tint

[Step 80](../pillars/P-6-iterative-feedback/slices/S-80-edit-tint/tasks.md) is part of [P-6, Iterative feedback](../pillars/P-6-iterative-feedback/PLAN.md).

## What changed

When you change a room with the **Feedback** box, the new version colors what the edit changed.
In a classic dungeon or a city, that color should be the room's own floor, a rectangle out to its
walls, and every hall the edit moved, door to door. It used to be a round spot, with no hall
color ([P-6-3](../pillars/P-6-iterative-feedback/OPEN.md#p-6-3)); [step 50](S-50-edit-followups.md)
made the shapes, and this step checks them again. And a dungeon split into Districts keeps each
District's list of rooms right after an edit
([P-6-5](../pillars/P-6-iterative-feedback/OPEN.md#p-6-5)).

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test then types an edit into the
**Feedback** box and presses **Apply**.

## 80.1 A classic dungeon's room and halls are colored by their real shape

Make a room with four halls bigger. The color should fill that room's floor edge to edge, and
all four halls it moved should be colored, up and down their ramps.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=classic&room_count=8&verticality=dramatic&seed=80&generate=1)
- Edit to type: `make room 3 bigger`

- [ ] **[MUST]** After **Apply**, do the notes say room 3 was widened?
- [ ] **[MUST]** Is room 3's whole floor colored, out to its walls, as a rectangle and not a round
      spot?
- [ ] **[MUST]** Are the four halls at room 3 colored from door to door?
- [ ] **[MUST]** Do no other rooms or halls have color?
- [ ] **[SHOULD]** Where a hall slopes, does its color follow the floor up the slope?

## 80.2 A city's room and hall are colored by their real shape

The same in a city: a bigger room 1 is colored as its own rectangle, and the hall it moved is
colored too.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=city&seed=80&generate=1)
- Edit to type: `make room 1 bigger`

- [ ] **[MUST]** Is room 1's whole floor colored, out to its walls, as a rectangle?
- [ ] **[MUST]** Is the hall at room 1 that the edit moved colored from door to door?
- [ ] **[MUST]** Do no other rooms or halls have color?
- [ ] **[SHOULD]** Does the color go away when you press **Undo** or open another version?

## 80.3 A dungeon with Districts keeps its Districts after an edit

Change a room in a dungeon split in two Districts. The Districts on the map should be the same
before and after.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=12&districts=1&seed=80&generate=1)
- Edit to type: `make room 3 a forge and make room 3 bigger`

- [ ] **[MUST]** Before the edit, open the **Map**. Does it show two Districts?
- [ ] **[MUST]** After **Apply**, does the **Map** of the new version show the same two Districts,
      with the same rooms in each?
- [ ] **[MUST]** Is room 3 colored as its rectangle, with its two halls colored?
- [ ] **[SHOULD]** Is room 3 now a forge on the **Map**?

## Known, not this step

- A version built before [step 50](S-50-edit-followups.md) still shows the old round spot when an
  edit opens it, and no hall color: its file has no shapes to draw.
- No edit adds or takes out a room yet: `add room` and `remove room` answer "not yet supported"
  ([P-6-1](../pillars/P-6-iterative-feedback/OPEN.md#p-6-1)). The District fix in 80.3 is for when they
  land; today it should change nothing you can see.

<details>
<summary>Reference</summary>

- Checked through the edit route on the build machine (2026-12-01, the rule interpreter, the
  controls of each link):
  - 80.1: `widen_room room_3` widened 24% of the 25% asked; affected `corr_0`, `corr_2`,
    `corr_5`, `corr_6`; tint: room_3 a 4-corner box, each corridor 3 leg strips.
  - 80.2: `widen_room room_1` widened 24%; affected `corr_2` (3 strips). Rooms 3 and 4 can't
    widen at seed 80 (a ramp would get too steep).
  - 80.3: Districts `[room_0, room_1, room_3, room_7]` and the other eight rooms, the same
    before and after; affected `corr_4`, `corr_6`.
- The shapes are the sidecar's `edit.tint` (`generators/edit_tint.py`), drawn by
  `web/src/scene.ts` `drawTint`, from step 50 (`b0f4dab9`).
- Districts: `generators/edits.py` `_sync_districts` rebuilds each District's `room_ids` from
  the rooms after every applied op ([S-80-Req-2](../pillars/P-6-iterative-feedback/slices/S-80-edit-tint/requirements.md#s-80-req-2)).
- Tests: `tests/test_edit_tint.py`, `tests/test_edits.py::test_an_edit_keeps_every_districts_room_ids_true`.

</details>
