# Step 366: Hanging stalactites

[Step 366](../pillars/P-5-look-and-feel/slices/S-366-hanging-stalactites/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-366-Req-1](../pillars/P-5-look-and-feel/slices/S-366-hanging-stalactites/requirements.md#s-366-req-1) and
[S-366-Req-2](../pillars/P-5-look-and-feel/slices/S-366-hanging-stalactites/requirements.md#s-366-req-2). It comes from
your looks at [357.1](S-357-wall-spindle.md#3571-the-wall-above-the-pool),
[357.2](S-357-wall-spindle.md#3572-a-spindle-column-standing-free) and
[359.4](S-359-sunk-stalagmites.md#3594-rocks-sunk-in-the-floor): "stalactites just don't look right" and "we have too
many [rocks] for the size of the room unless this is dense decor". It undoes the floor-to-ceiling columns of
[step 348](S-348-hanging-props.md), [step 357](S-357-wall-spindle.md) and [step 359](S-359-sunk-stalagmites.md).
Waiting on your look ([task 3](../pillars/P-5-look-and-feel/slices/S-366-hanging-stalactites/cards/03-look.md)).

## What changed

**No more stone columns from floor to ceiling.** Stalactites hang from the roof, points down. Stalagmites stand on
the floor, sunk in a little, points up. Nothing is ever taller than three quarters of the room's height where it
stands, so there is always a gap between its point and the floor or roof. A stalactite or stalagmite too long for
a low room is made a bit smaller, but never smaller than the real zones make it. The thick stone pillars made to
touch the roof (with a flat top) are not used in caves at all now.

**Fewer rocks at Normal decor.** We counted the rocks and rubble in the rooms of 15 real dungeons. A room now holds
no more rocks than the busier real rooms of its size: 2 in a small room, 3 or 4 in a middle one, more in a big
cavern. Dense decor can still go past that.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map or the side panel's room list to find the rooms
named in each test.

## 366.1 The grotto with the spindle

Your cave from [357.1](S-357-wall-spindle.md#3571-the-wall-above-the-pool): cave seed 17, **room_4**. Before,
two stone columns went from the floor into the roof. Now the tall thin spindle by the wall stands on the floor and stops well short of the roof, and
a short stalagmite stands behind the boss spot.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=cave&decor=normal&seed=17&generate=1&focus=room_4)

- [ ] **[MUST]** Is there a clear gap between the roof and the top of everything standing on the floor?
- [ ] **[MUST]** Does the spindle's foot sit in the floor, with no thin point showing under it?
- [ ] **[SHOULD]** Do the spindle and the stalagmite look like natural stone growing up from the floor?

## 366.2 The crystal grotto and its neighbour

Cave seed 7. In **room_4** the column behind the boss spot is gone; the crystals still hang from the roof. Then go
to **room_3** next door: one stalactite hangs from the roof there, points down.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=cave&decor=normal&seed=7&generate=1&focus=room_4)

- [ ] **[MUST]** In room_4, does nothing go all the way from the floor to the roof?
- [ ] **[MUST]** In room_3, does the stalactite start at the roof and point down, ending well above your head?
- [ ] **[SHOULD]** Does the stalactite look like a normal stalactite, not a column?

## 366.3 A stalactite made smaller for a low roof

Cave seed 9, **room_0**. The roof is low here, so its stalactite hangs a little smaller than its usual size, still
inside the sizes the real zones use. It is under three quarters of the room's height.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=cave&decor=normal&seed=9&generate=1&focus=room_0)

- [ ] **[MUST]** Does the stalactite hang from the roof with room to walk under it?
- [ ] **[SHOULD]** Does its size look natural for the room?

## 366.4 Fewer rocks at Normal decor

Your room from [359.4](S-359-sunk-stalagmites.md#3594-rocks-sunk-in-the-floor): cave seed 9, **room_1**. At Normal
decor it held 11 rocks; now it holds 3. The second link builds the same cave at Dense decor, which still fills the
room (22 rocks).

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=cave&decor=normal&seed=9&generate=1&focus=room_1)
- Dense, for comparison: [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=cave&decor=dense&seed=9&generate=1&focus=room_1)

- [ ] **[MUST]** At Normal, does the room hold only a few rocks for its size?
- [ ] **[SHOULD]** At Dense, is the room clearly busier than at Normal?

## Known, not this step

- **Nothing here has been looked at in the 3D viewer yet.** The checks above are what the measurements say.
- **A big rock can still nearly fill a low spot.** One Dense cave over 40 seeds (TRTSTONE101, a rock 15.6 u tall where
  the roof is 16.2 u up) still reaches almost from floor to roof. It is a rock, not a stalagmite; it's a follow-up in
  the step's [archive](../pillars/P-5-look-and-feel/slices/S-366-hanging-stalactites/archive.md#follow-ups).

## Reference

<details>
<summary>Measurements</summary>

Cave and fortress, seeds 1-40, built with `main.py generate` (as the page builds). Before is master `b9d10594`. A
"column" is any Prop whose visible body comes within 1 u of both the floor and the roof over its middle. Length is
what shows between the floor and the roof, over the room's height at the Prop's middle.

| | cave Normal before | after | cave Dense before | after |
|---|---|---|---|---|
| columns | 54 (SLCSTALAG404 49) | 0 | 83 (SLCSTALAG404 74) | 1 (TRTSTONE101, a rock) |
| stalactite-kind Props (floor + roof) | 156 (60 + 96) | 153 (57 + 96) | 287 (94 + 193) | 273 (80 + 193) |
| ... over 0.75 of the room's height | 56 (max 1.00) | 0 (max 0.738) | 88 | 0 (max 0.748) |
| rocks and rubble per 1000 u^2 of room floor | 0.567 | 0.293 | 1.116 | 1.109 |
| rocks a room / Props a room | 3.69 / 8.30 | 1.91 / 6.51 | 7.26 / 15.57 | 7.22 / 15.46 |

Fortress: no stalactites; rocks 0.070 to 0.069 per 1000 u^2 at Normal. Stock (finding 1's 15 dungeons, the decor
survey's room split): 0.136 rocks and rubble per 1000 u^2 of room floor pooled (caves 0.166), 70% of rooms none.
The cap is stock's p90 count by room floor: under 4000 u^2 2, 8000 3, 16000 4, 32000 8, else 15.

</details>
