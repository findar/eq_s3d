# Step 217: Near districts

[Step 217](../pillars/P-7-engaging/slices/S-217-near-districts/tasks.md) is part of [P-7, Engaging](../pillars/P-7-engaging/PLAN.md).
It covers [S-217-Req-1](../pillars/P-7-engaging/slices/S-217-near-districts/requirements.md#s-217-req-1).

## What changed

When goblins break into a giant fortress on a deep build, the goblin floors used to be stacked as far apart as the
giant floors. A goblin room one floor down sat about 260 u under the giant hall it broke into, and the stair between
them was a tall tower. Now a goblin floor below the giants' is only a goblin floor deeper. (A goblin floor above
the giants' still clears the giant rooms under it, then each floor more is a goblin floor.) The goblin rooms sit close to the giant rooms they break into, and the stairs between the two parts are short. A goblin
floor that the giants also have stays at the giants' height, so the halls that join them there stay flat.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test below has its own link.

## 217.1 The goblin warren next to the giant hall

The zone the user looked at: a giant fortress with a goblin warren breaking in. Three goblin rooms (room_2, room_6,
room_11) are on the giants' floor. The other three (room_5, room_7, room_10) are one goblin floor lower. The stair
from the giant hall room_1 down to room_10 used to climb about 240 u. Now it climbs about 60 u.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&room_count=12&verticality=dramatic&seed=2033&generate=1)

- [ ] **[MUST]** Walk the stair from room_1 down to room_10. Is it a short goblin stair, not a tall tower?
- [ ] **[MUST]** Do the halls from room_1 to room_11 and to room_6 still walk in on a gentle ramp?
- [ ] **[MUST]** Can you walk every goblin room and get back to the giant rooms with no gap or wall in the way?
- [ ] **[SHOULD]** Does the warren feel dug in right beside the giant hall, not far off under it?
- [ ] **[SHOULD]** Does the warren still have two floors of its own, one over the other?

## 217.2 Two warrens deep under a fortress

A big zone: a giant fortress, a goblin warren breaking in, and a mine dug from the warren. The goblins and the miners
are deeper than the giants. Before this step the deepest goblin rooms (room_14 and room_18) and the whole mine sat
about 430 u down. Now they sit about 300 to 320 u down, one goblin floor under the rest of the warren, and the two stairs
between the parts (room_6 to room_18 and room_15 to room_16) are about 85 u, down from about 215 u.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&room_count=24&verticality=dramatic&seed=2010&generate=1)

- [ ] **[MUST]** Walk the stair from room_6 down to room_18. Is it short, a goblin floor and not a giant one?
- [ ] **[MUST]** Walk the stair from room_15 down to room_16 in the mine. Is it short too?
- [ ] **[MUST]** Can you walk from the way in to the far end of the mine and back with no gap or wall in the way?
- [ ] **[SHOULD]** Do the warren and the mine feel close together, like one dig?

## 217.3 A small warren under a fortress

A giant fortress with a goblin warren under it. The warren has two floors, both below the giants. Before this step
they sat a whole giant floor and two giant floors down (about 260 u and 520 u), so its two stairs from the giant
room room_1 were towers. Now they sit about 75 u and 150 u down.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&room_count=12&verticality=dramatic&seed=2009&generate=1)

- [ ] **[MUST]** Walk the stair from room_1 down to room_4. Is it short, about a goblin floor?
- [ ] **[MUST]** Walk the stair from room_1 down to room_11. Is it about two goblin floors, not a tall tower?
- [ ] **[MUST]** Can you walk every room and get back with no gap or wall in the way?
- [ ] **[SHOULD]** Does the warren feel close under the fortress?

## Known, not this step

- A goblin floor the giants also have keeps the giants' height, so a warren that spans two giant floors still has a
  giant-sized climb inside it (raced graph dramatic 16 seed 2027).
- A breach can still join rooms several floors apart, when the breach pass finds no nearer pair. Which rooms a
  breach joins is [step 208](../pillars/P-7-engaging/slices/S-208-judge-hall-cap/tasks.md)'s and
  [step 214](../pillars/P-7-engaging/slices/S-214-unstacked-cap/tasks.md)'s.
- How a goblin climb is built (a dug ramp) is [step 218](../pillars/P-2-traversable/slices/S-218-pit-ramps/tasks.md).

<details>
<summary>Reference</summary>

Measured with `plan_to_spec` (no build) over [step 120](../pillars/P-7-engaging/slices/S-120-breach-marks/tasks.md)'s
sweep: the fortress/giant + warren/goblin intrusion plan and the same plan with no races, classic and graph, flat,
moderate and dramatic, 12, 16 and 24 rooms, seeds 2000-2039 (1440 zones). A link's rise is the height between its two
rooms; a District gap is the height between two linked Districts' median floors.

| | before | after |
|---|---|---|
| links / breaches / pairs with no breach | 6490 / 4136 / 25 | 6500 / 4146 / 22 |
| link rise, median / p90 / max | 3.7 / 48.6 / 794.1 | 3.7 / 49.1 / 610.1 |
| links rising over 120 u / over 250 u | 266 / 145 | 170 / 70 |
| District gap, median / p90 / max | 5.4 / 112.5 / 789.8 | 5.4 / 101.3 / 520.7 |
| zones changed | | 224, all graph moderate or dramatic, every one through the gate |

| Test | Seed | Goblin rooms below the giants, before | after | Links between the parts, before | after |
|---|---|---|---|---|---|
| 217.1 | graph dramatic 12, 2033 | room_5, room_7, room_10 at -248, -254, -248 | -73, -79, -73 | 21.8, 21.8, 238.3 | 21.8, 21.8, 63.3 |
| 217.2 | graph dramatic 24, 2010 | room_14, room_18 and the mine at -431 to -449 | -300 to -318 | 22.1, 0, 16.5, 16.9, 213.9, 216.0 | 22.1, 0, 16.5, 16.9, 82.9, 85.0 |
| 217.3 | graph dramatic 12, 2009 | room_4, room_7, room_10 at about -258; room_8, room_11 at about -522 | about -72; about -150 | 262.0, 524.0 | 75.9, 151.9 |

An intruder's storey is its tallest room plus the Slab (14 u) and the floor variation (28 u): 87 u for seed 2033's
warren, against the zone's 262 u. A storey up from the host's top Level is the host's tallest room on that Level plus
the same 42 u, so an intruder room can still stand over a host room.


</details>
