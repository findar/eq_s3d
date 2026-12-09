# Step 382: Low roof decor

[Step 382](../pillars/P-5-look-and-feel/slices/S-382-low-roof-decor/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-382-Req-1](../pillars/P-5-look-and-feel/slices/S-382-low-roof-decor/requirements.md#s-382-req-1) and
[S-382-Req-2](../pillars/P-5-look-and-feel/slices/S-382-low-roof-decor/requirements.md#s-382-req-2). It finishes
[step 366](S-366-hanging-stalactites.md), which kept stalactites and stalagmites under three quarters of the room's
height but left two gaps (its [follow-ups](../pillars/P-5-look-and-feel/slices/S-366-hanging-stalactites/archive.md#follow-ups)).
Waiting on your look ([task 3](../pillars/P-5-look-and-feel/slices/S-382-low-roof-decor/cards/03-look.md)).

## What changed

**Nothing on the floor nearly touches the roof.** Before, only stalagmites kept under three quarters of the room's
height. Now every rock, barrel, shelf and statue does too. A thing too tall for a low spot is made a bit smaller,
but never smaller than the real zones make it. If it is still too tall, it goes somewhere else or not at all.

**A boss gets a shorter stalagmite.** In a cave, the boss has a stalagmite at its back. When that one is too tall
for the room, a shorter stalagmite takes its place now, where one fits. Before, a tiny chip of rubble stood in.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map or the side panel's room list to find the rooms
named in each test.

## 382.1 The boss under the low roof

Cave seed 12, **room_4**. The boss's tall stalagmite does not fit under this roof. Before, a small chip of rubble
stood behind the boss. Now a shorter stalagmite stands there.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=cave&decor=normal&seed=12&generate=1&focus=room_4)

- [ ] **[MUST]** Is there a stalagmite behind the boss spot, with a clear gap between its point and the roof?
- [ ] **[MUST]** Does it stand on its own, not as a column from floor to roof?
- [ ] **[SHOULD]** Does it look like a natural backdrop for the boss?

## 382.2 Cave seed 7's boss

Cave seed 7, **room_4**. The boss stands close to the back wall here. No stalagmite fits in the gap behind it (they
are all too wide, not too tall), so a small rubble pile stays there, as before.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=cave&decor=normal&seed=7&generate=1&focus=room_4)

- [ ] **[MUST]** Does nothing go from the floor to the roof?
- [ ] **[SHOULD]** Does the boss spot still look all right with only the rubble behind it?

## 382.3 No rock nearly touches the roof

Cave seed 6 at Dense decor, **room_1**. Before, three big rocks (TRTSTONE101) stood almost 16 u tall where the roof
is only about 17 u up, nearly floor to roof. Now they are a bit smaller, about 12 u, with a clear gap over them.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=cave&decor=dense&seed=6&generate=1&focus=room_1)

- [ ] **[MUST]** Is there a clear gap between the roof and the top of every rock?
- [ ] **[SHOULD]** Do the rocks still look like a natural size for the room?

## Known, not this step

- **Nothing here has been looked at in the 3D viewer yet.** The checks above are what the measurements say.
- **Cave seed 7's boss keeps its rubble chip.** A wider gap behind the boss would be a change to where the boss
  stands, not to the decor.

## Reference

<details>
<summary>Measurements</summary>

Every dungeon theme (fortress, war_city, warren, temple, tomb, wizard_lair, corrupted_sanctum, mine_delve,
sunken_ruin, lava_forge, ice_keep, cave), seeds 1-40, Normal and Dense, built with `main.py generate` (as the page
builds). Before is master `401c3263`, after `cf8dcb04`. A floor Prop's share is what shows between the floor and the roof over the
room's height at its middle.

| | before | after |
|---|---|---|
| floor Props in rooms and corridors (Normal / Dense) | 15 903 / 30 032 | 15 906 / 30 037 |
| floor Props over 0.75 of the room | 216 (max 0.978) | 0 (max 0.751, rounding at the middle cell) |
| cave bosses with a stalagmite / a rock behind (each decor) | 31 / 9 | 35 / 5 |
| boss backdrops dropped | 0 | 0 |

The worst before: PAROCK102 29.4 u under a 30 u roof (wizard_lair 39 Dense), TRTSTONE101 15.1 u under 15.6 u
(warren 40 Dense), MBKSHELF301 16.1 u under 16.7 u (mine_delve 15 Dense), BBROCK5 57.6 u under 60 u (fortress 32).
TRTSTONE101 in cave 6 Dense room_1: scale 3.25 at 0.93-0.94 of the room before, 2.46-2.61 at 0.73-0.75 after.
The four caves whose boss now has WARRENSTALAG202 in place of the rubble chip: seeds 12, 29, 32 and 39, room_4.

</details>
