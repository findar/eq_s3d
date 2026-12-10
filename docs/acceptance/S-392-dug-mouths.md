# Step 392: Dug mouths

[Step 392](../pillars/P-5-look-and-feel/slices/S-392-dug-mouths/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-392-Req-1](../pillars/P-5-look-and-feel/slices/S-392-dug-mouths/requirements.md#s-392-req-1) and
[S-392-Req-2](../pillars/P-5-look-and-feel/slices/S-392-dug-mouths/requirements.md#s-392-req-2). It
comes from your look at [step 387](S-387-hewn-door-cuts.md): the passage from room_11 to room_10
looked like an incursion, not a wall that was dug out, with sharp breaks and a thin black gap at
its top ([P-5-272](../pillars/P-5-look-and-feel/OPEN.md#p-5-272)).
Waiting on your look ([task 3](../pillars/P-5-look-and-feel/slices/S-392-dug-mouths/cards/03-look.md)).

## What changed

A rough passage used to leave a room through a plain square hole: the room's wall, then a sharp
corner, then the passage's wall. Now the hole is dug out. Its sides and top lean back into the
passage, each at its own slant, and come back to the passage's width a few steps in. Where the
room's floor rises beside a door, or the room is too low, that side or the top stays square.

The thin black gap was a strip of the passage's ceiling. At a broken-through door (a breach), the
rock stands a hair behind the wall, and the ceiling ran on in front of it. Now the ceiling stops
at the rock.

Since step 391 moved the doors, seed 2002's link from room_11 to room_10 is a plain rough
passage, not the breach you saw. Test 392.2 looks at a breach for the gap.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in each test.

## 392.1 room_11 to room_10 (seed 2002)

Go to **room_11**, a hewn room. Stand inside it and look at the passage on its east wall, the
one to room_10. Then walk through to room_10 and look back at the passage from there.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2002&generate=1&focus=room_11)

- [ ] **[MUST]** Does the passage look dug out of room_11's wall, with its sides and top leaning
      back into it, not a square hole cut through?
- [ ] **[MUST]** Are there no sharp steps, like a frame, between the room's wall and the passage's?
- [ ] **[MUST]** Is there no gap or black line round the opening, top or sides?
- [ ] **[MUST]** Can you walk through the passage both ways without getting stuck?

## 392.2 A breach (seed 2002)

Go to **room_11** again and find its door on the south wall, a broken-through hole (a breach)
where room_9's passage comes in. Look up at the top of the hole from inside the room.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2002&generate=1&focus=room_11)

- [ ] **[MUST]** Is there no thin black line across the top of the hole?
- [ ] **[SHOULD]** Does the hole still look broken through, with rough rock round it?

<details>
<summary>Reference</summary>

- Mouth sizes (`MOUTH_SPLAY`, `MOUTH_DEPTH`, `MOUTH_HEAD` in
  [`generators/geometry.py`](../../generators/geometry.py)): each side 2.5 to 4 u out along the
  wall, the top 1.5 to 3 u higher, back to the passage's width 2.5 to 4 u in.
- Step 355's sweep (51 zones): door ends with a sharp turn (over 60 degrees) beside them 1323
  before, 1242 after; plain rough door ends 528 with one before, 447 after; breach tops with the
  ceiling strip 38 of 38 before, 0 after.
- Lips beside doors: 0 of 1062 before and after (step 391 left 1062 doors in the sweep, from
  step 387's 1066). Walk gate: 0 of 51 zones failing before and after.
- Seed 2002 room_11 to room_10 is corr_2: width 18, height 15, rough 0.18, no transition.

</details>
