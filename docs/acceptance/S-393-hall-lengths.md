# Step 393: Hall lengths

[Step 393](../pillars/P-7-engaging/slices/S-393-hall-lengths/tasks.md) is part of
[P-7, Engaging every time](../pillars/P-7-engaging/PLAN.md), for
[S-393-Req-1](../pillars/P-7-engaging/slices/S-393-hall-lengths/requirements.md#s-393-req-1). It
comes from your look at [step 389](S-389-intruder-links.md): in seed 2009, "strip is there between
between room 1 and 0, 1 and 3, and 1 and 2"
([P-7-174](../pillars/P-7-engaging/OPEN.md#p-7-174)).
Waiting on your look ([task 3](../pillars/P-7-engaging/slices/S-393-hall-lengths/cards/03-look.md)).

## What changed

A giant's part of a dungeon (a giant District) used to make its halls three times as long as
anyone else's. That number came from one stock zone, Kael, and it made the long straight strips
you saw. Now a giant's halls are as long as everyone else's, counted in the giant's own size.
In seed 2009, the hall from room_0 to room_1 went from 409 to 145 units, and the one from room_2
to room_1 from 383 to 119.

Halls that climb a long way (a change of Level) still run long, because a slope needs room.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in each test.

## 393.1 room_1's halls (seed 2009)

Go to **room_1**, a giant's room. Walk the halls from it to room_0 and to room_2, and look down
each one from the room.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=dramatic&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2009&generate=1&focus=room_1)

- [ ] **[MUST]** Do the halls to room_0 and room_2 no longer read as long, thin strips?
- [ ] **[MUST]** Can you walk each hall both ways without getting stuck?
- [ ] **[SHOULD]** Does a hall that climbs to another Level still read as a climb, not a strip?

<details>
<summary>Reference</summary>

- The cause: `RACE_HALL_LENGTH` in [`generators/semantics.py`](../../generators/semantics.py)
  gave a giant District 3x the plan's hall length (step 31, from Kael alone). It now gives no
  race a default; a District can still carry one.
- Hall length door to door, in the race's body height (H), median / 90th percentile / longest,
  before then after: giant District classic 19.8 / 44.1 / 120.7 then 7.4 / 15.7 / 55.3; giant
  District graph 22.0 / 33.1 / 75.1 then 7.5 / 17.0 / 48.2.
- Stock's halls (step 390's eight zones, 359 links): median 7.0 H, but a third are bare
  doorways; halls over 3 H run a median of 15.2 H.
- Seed 2009 dramatic: room_0 to room_1 409 u (18.6 H) then 145 u (6.6 H); room_2 to room_1 383 u
  (17.4 H) then 119 u (5.4 H).

</details>
