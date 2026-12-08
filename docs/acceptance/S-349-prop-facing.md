# Step 349: Prop facing

[Step 349](../pillars/P-5-look-and-feel/slices/S-349-prop-facing/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-349-Req-1](../pillars/P-5-look-and-feel/slices/S-349-prop-facing/requirements.md#s-349-req-1) and
[S-349-Req-2](../pillars/P-5-look-and-feel/slices/S-349-prop-facing/requirements.md#s-349-req-2). It comes from your
looks at [109.1](S-109-props-kept.md#1091-a-throne-kept): "throne is backwards to the entryway, otherwise looks good",
and at [106.2](S-106-decor-data.md#1062-a-crate-the-right-size): "chests are front facing a wall, probably better to
flip them 180 degrees. this acceptance would need to specify rooms. also notice that chairs in room 0 and 4 clip into
the center spot". Waiting on your look ([task 3](../pillars/P-5-look-and-feel/slices/S-349-prop-facing/cards/03-look.md)).

## What changed

**Which side is the front.** We turned every chair, throne and chest as if its front was the same side of the model.
It isn't: some EverQuest models are made facing another way. The stone throne with the two fire posts is made facing
sideways, and so is the grey stone chest. So a throne we turned toward the door sat sideways or with its back to it.
Now each model knows its own front. We learned it two ways. For chairs and thrones, the tall back is the back. For
chests, crates and shelves, the side the real zones put against a wall is the back.

**Thrones face the way in.** The throne behind a boss now faces the door you come in by, even when there was no room
right behind the boss and it had to stand off to one side.

**Chests back to the wall.** A chest, crate, box, shelf or rack near a wall now stands with its back to that wall and
its front to the room. A treasure chest out in the open faces the way in.

**Nothing in the middle spot.** A room's middle thing (a plinth, a pillar, the stone a guard stands by) was checked
only roughly, so a stool or a throne could stick into it a little. Now the whole stool or throne keeps a small gap
from it.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map or the side panel's room list to find the rooms
named in each test.

## 349.1 The throne in the outdoor dungeon

The outdoor dungeon of [109.1](S-109-props-kept.md#1091-a-throne-kept). Its boss room is **room_4**. The throne (stone,
with two fire posts) stands on the floor beside the raised platform, a little to the south of the boss's spot. The way
in is the door on the room's west side.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&decor=normal&seed=2&generate=1)

- [ ] **[MUST]** In room_4, does the throne's seat face the west door you came in by, not away from it or sideways?
- [ ] **[MUST]** Is the throne clear of the two stone pillars at the room's south end?
- [ ] **[SHOULD]** Can you still walk all round the throne and reach every part of the room?

## 349.2 The fortress's chests

The fortress of [106.2](S-106-decor-data.md#1062-a-crate-the-right-size). Its armory, **room_3**, has a treasure spot in
its north-west corner with two grey stone chests by it, and two crates and a weapon rack along its walls.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=fortress&decor=normal&seed=2&generate=1)

- [ ] **[MUST]** In room_3, does the chest by the west wall have its back to the wall and its front (the side with the
      latch) to the room?
- [ ] **[MUST]** Does the other chest, out on the floor, face toward the room's door (the south one)?
- [ ] **[SHOULD]** Do the crates and the weapon rack along the walls stand with their backs to the wall?

## 349.3 The fortress's guard stool and throne

The same fortress. Its gatehouse, **room_0**, has a stone block (a plinth) near its west end with a guard's stool
beside it. Its throne room, **room_4**, has a raised platform with a stone block on it, the boss's spot by the block,
and the stone throne with two fire posts.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=fortress&decor=normal&seed=2&generate=1)

- [ ] **[MUST]** In room_0, is the stool clear of the stone block, not sticking into it?
- [ ] **[MUST]** In room_4, is the throne clear of the stone block on the platform?
- [ ] **[MUST]** In room_4, does the throne's seat face the west door you came in by?
- [ ] **[SHOULD]** Walk the other rooms. Does any chair, stool, bench or chest stick into a pillar or a block?

## Known, not this step

- **Nothing here has been looked at in the 3D viewer or the client yet.** The fronts were checked by drawing four
  models from each side (the grey stone chest's latch and the fire-post throne's seat are on the side we now call
  the front), not in the viewer.
- **The fortress's throne moved.** In room_4 the old throne stuck into the stone block. Kept off it, that throne no
  longer fits behind the boss, so the room now draws the fire-post throne, which stands on the floor in front of the
  platform, between the door and the boss, facing the door.
- **Chairs that face a wall.** The real zones often set a chair at a table against a wall, so the chair faces the
  wall. For chairs and thrones we trust the model's tall back, not the walls.

## Reference

<details>
<summary>Measurements</summary>

Dungeon, fortress and outdoor dungeon, seeds 1-40, Decor normal (built with `main.py generate`, as the page builds),
every floor Prop judged with the catalogue's new `front` (before = master `9a10fbb9`, after = this step):

| | before | after |
|---|---|---|
| thrones facing their room's way in (within 45°) | 65 of 120 | 120 of 120 |
| chests, crates, boxes, shelves, racks by a wall, back to it | 164 of 350 | 363 of 363 |
| floor Props whose plan meets a plinth, pillar or boulder, or covers a POI | 23 (14 furniture) | 0 |

The models' fronts (`scripts/prop_catalogue.py front`): 211 floor models settled, 91 by a seat's back, 120 by stock's
walls; by side -y 76, +x 69, -x 48, +y 18. SLTHRONE101 -y, SCHEST301 -y (28 of 28 stock placements by a wall), NTHRONE
+x.

Outdoor dungeon seed 2 room_4: SLTHRONE101 at (169.3, -53.0), facing the west door (before, at (164.1, -54.0), it faced east,
its back to the door: 160° off). Fortress seed 2: room_0's BOTSTOOLS501 moved from (-20.8, 0.0), 1 u into the plinth, to
(-24.6, 0.1); room_3's SCHEST301s at (200.0, 190.4) facing east (back to the west wall) and (204.3, 184.4) facing the
south door; room_4's NTHRONE (2 u into the plinth) is now SLTHRONE101 at (368.9, 6.3), facing the west door.

</details>
