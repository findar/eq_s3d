# Step 387: Hewn door cuts

[Step 387](../pillars/P-5-look-and-feel/slices/S-387-hewn-door-cuts/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-387-Req-1](../pillars/P-5-look-and-feel/slices/S-387-hewn-door-cuts/requirements.md#s-387-req-1). It
comes from [step 386](S-386-door-lips.md), which still left a lip beside some doors of hewn rooms
([P-5-262](../pillars/P-5-look-and-feel/OPEN.md#p-5-262)).
Waiting on your look ([task 3](../pillars/P-5-look-and-feel/slices/S-387-hewn-door-cuts/cards/03-look.md)).

## What changed

A hewn room is a box with its corners cut off at slants. When a door sat near a corner, the cut
could leave the door's wall at a low, flat angle, so the wall slid in slowly beside the door and
made a lip. Now a corner cut next to a door leaves the door's wall at 45 degrees, like the cut
corners of square-cell and rough rooms. Corners away from doors keep their own slants.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in each test.

## 387.1 room_11 (seed 2002)

Go to **room_11**, a hewn room with doors on its east and north walls. Stand inside the room by
each door and look along the wall to each side of it.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2002&generate=1&focus=room_11)

- [ ] **[MUST]** Does the wall run on straight from each door's edge, then turn away at a corner,
      with no lip or slow slide inward beside the door?
- [ ] **[MUST]** Does the room still look hewn, with its corners cut off at slants?
- [ ] **[MUST]** Can you walk out of every door of room_11 and back without getting stuck?

## 387.2 room_11 (seed 2006)

Go to **room_11**, a hewn room with doors on its east, north and south walls. Look along the wall
each side of every door, most of all the north one.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2006&generate=1&focus=room_11)

- [ ] **[MUST]** Is there no lip beside any door: no strip of wall standing a little in from the
      door's wall?
- [ ] **[SHOULD]** Do the corners away from the doors still have their own long slants?
- [ ] **[MUST]** Can you walk through every door of room_11 and back without getting stuck?

<details>
<summary>Reference</summary>

Task 1: `outline._facet_cells` takes each door's run (`_door_runs`, `DOOR_RUN` = 18 u past each
end of the door). A corner cut whose leg along a door's wall reaches into that run, and is the
longer of its two legs, is cut back to the shorter, so it turns off the door's wall at 45
degrees; then it stops short of the door's floor by `FACET_CLEAR` as before. No vertex is added,
and the random draws are the same, so only hewn (facet) rooms move.

"Strip" and "lip" are measured as in [step 355](S-355-door-shape.md). Before is `b9270438` (the
branch's base), after is task 1's commit. Step 355's sweep: raced graph 12 rooms (fortress:giant,
warren:goblin, intrusion) seeds 2001-2010 moderate and 2009 dramatic, and graph moderate 12
rooms seeds 1-40: 1066 doors in 490 shaped rooms.

| | Before | After |
|---|---|---|
| Doors with a lip beside them | 13 (hewn) | 0 |
| Doors with a strip | 0 | 0 |
| Shaped rooms filled whole (a plain box) | 0 | 0 |
| Hewn W11 axis median (band 0.52-0.69) | 0.662 | 0.673 |
| Hewn F9 raised median | 0.098 | 0.098 |

The 13 before: 2002 room_11 E, 2006 room_11 N, and graph seeds 4 room_11 S, 15 room_6 W, 16
room_8 E, 17 room_9 S, 19 room_4 E, 23 room_4 W, 26 room_0 W, 30 room_6 E, 33 room_2 E, 36 room_7
S, 40 room_11 S. A cut that slanted off a door's wall at under about 27 degrees (its leg along
the wall over twice its leg across) stood a lip.

</details>
