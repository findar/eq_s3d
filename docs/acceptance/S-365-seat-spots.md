# Step 365: Seat spots

[Step 365](../pillars/P-5-look-and-feel/slices/S-365-seat-spots/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-365-Req-1](../pillars/P-5-look-and-feel/slices/S-365-seat-spots/requirements.md#s-365-req-1),
[S-365-Req-2](../pillars/P-5-look-and-feel/slices/S-365-seat-spots/requirements.md#s-365-req-2) and
[S-365-Req-3](../pillars/P-5-look-and-feel/slices/S-365-seat-spots/requirements.md#s-365-req-3). It comes from your
look at [349.3](S-349-prop-facing.md#3493-the-fortresss-guard-stool-and-throne): "stool is better but now it's under a
light source ... throne isn't on the platform anymore ... we have too many braziers in room4".
Waiting on your look ([task 3](../pillars/P-5-look-and-feel/slices/S-365-seat-spots/cards/03-look.md)).

## What changed

**No seat under a light.** A guard's torch went on the wall nearest the guard, which was right over the guard's
stool. Now a stool, chair, bench or throne never stands under or touching a torch, a brazier or a hanging lamp. The
light moves along the wall, or the seat finds another spot. A candle on a table doesn't count: it belongs to the
table.

**The throne stays by its boss.** When the boss stood against the back wall, there was no floor behind it, and the
throne ended up out on the floor in front of the boss, between the boss and the door. Now it stands behind the boss,
or beside the boss along that back wall. On a raised platform it stays on the platform.

**No row of braziers by the boss's braziers.** A throne room got two braziers either side of the boss, and then a
row of two or more braziers from the throne room's own list. Now, when the boss's two braziers stand, they are the
room's braziers: the row isn't added. No other room's lights change.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map or the side panel's room list to find the rooms
named in each test.

## 365.1 The guard's stool

The fortress of [349.3](S-349-prop-facing.md#3493-the-fortresss-guard-stool-and-throne). Its gatehouse,
**room_0**, has a stone block near its west end with a guard's stool beside it. The guard's torch used to hang right
over the stool. Now it hangs about 7 steps further along the same wall.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=fortress&decor=normal&seed=2&generate=1)

- [ ] **[MUST]** In room_0, is the stool by the west block out from under the torch?
- [ ] **[MUST]** Is the other stool, by the east block, also clear of its torch?
- [ ] **[SHOULD]** Does the torch still look like it lights the guard's spot?

## 365.2 The fortress throne room

The same fortress. Its throne room, **room_4**, has a raised platform with a stone block on it and the boss's spot
by the block. The throne stands on the platform, beside the block, facing the west door. The room had four braziers:
two by the boss and two in a row by the east wall. Now it has only the boss's two.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=fortress&decor=normal&seed=2&generate=1)

- [ ] **[MUST]** In room_4, is the throne up on the platform, not on the floor in front of it?
- [ ] **[MUST]** Is the throne clear of the braziers, not touching one?
- [ ] **[MUST]** Are there just two braziers in room_4, the pair by the boss, and no row of them by the east wall?
- [ ] **[SHOULD]** Is room_4 still lit well enough to see the throne and the boss's spot?

## 365.3 A throne at the back wall

A tomb. In its vault, **room_4**, the boss stands in a corner by the east wall. The throne used to stand out on the
floor in front of the boss. Now it stands beside the boss, along the east wall, facing the door.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=tomb&decor=normal&seed=17&generate=1)

- [ ] **[MUST]** In room_4, is the throne beside the boss's spot, along the back wall?
- [ ] **[MUST]** Is the floor between the boss and the door clear of the throne?
- [ ] **[SHOULD]** Does the throne face into the room, toward the door?

## Known, not this step

- **Nothing here has been looked at in the 3D viewer or the client yet.** The spots come from the placement, read
  back without looking.
- **Room_4 has no torch.** Step 377 left it two braziers and one torch; it now has the two braziers. The torch's line
  doesn't come up on this seed's dice (step 355 gave each line its own).
- **Moving a Prop by hand.** The room tools' "move" can still put a stool under a torch. Only the placement keeps them
  apart.

## Reference

<details>
<summary>Measurements</summary>

Fortress, temple and tomb, seeds 1-40, Decor normal (600 rooms, 120 boss rooms, 37 of them with a platform), placed on
the contexts the build reads (before = master `f2b3783b`, after = this step):

| | before | after |
|---|---|---|
| Seats (161) whose plan comes within 1.5 u of a light on the floor, a wall or the ceiling | 43 (38 thrones by a brazier, candelabra or candle, 4 stools and a bench by a torch) | 0 |
| Thrones on their boss's platform, where it has one | 37 of 37 | 37 of 37 |
| Thrones out in front of the boss (more than 100° from straight behind it, and not along the wall the boss stands at) | 59 of 120 | 0 of 120 |
| Boss seats that had to be a smaller seat | 0 | 0 |
| Braziers per room (0 / 1 / 2 / 3 / 4 / 5) | 450 / 38 / 92 / 5 / 14 / 1 | 451 / 36 / 104 / 3 / 6 / 0 |
| Floor lights per room, mean | 1.145 | 1.040 |

Fortress seed 2: room_0's torch moved from 0.8 u to 7.1 u along the wall from its stool; room_4's throne didn't move
(on the platform); room_4's braziers 4 before, 2 after (its row's line drops as `flanked`).

Dungeon Normal, seeds 0-80, `tests/test_decor_bands.py`'s measures at the committed dice and three re-draws (salts a,
b, c), master `f2b3783b` then this step: light 0.250 / 0.257 / 0.250 / 0.250 then 0.244 / 0.256 / 0.250 / 0.250 (band
0.21-0.45); furniture 0.132 / 0.125 / 0.116 / 0.122 then 0.132 / 0.125 / 0.116 / 0.119 (0.09-0.15); raised 0.055 /
0.061 / 0.048 / 0.040 then 0.050 / 0.059 / 0.048 / 0.040 (0.03-0.07); Props per room 4.4 / 4.6 / 4.6 / 4.6 unchanged.
Every band in at every salt.

</details>
