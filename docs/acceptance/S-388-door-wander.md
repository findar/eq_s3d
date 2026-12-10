# Step 388: Door wander

[Step 388](../pillars/P-5-look-and-feel/slices/S-388-door-wander/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-388-Req-1](../pillars/P-5-look-and-feel/slices/S-388-door-wander/requirements.md#s-388-req-1) and
[S-388-Req-2](../pillars/P-5-look-and-feel/slices/S-388-door-wander/requirements.md#s-388-req-2). It
comes from [step 386](S-386-door-lips.md), whose walls by doors looked too boxy
([P-5-264](../pillars/P-5-look-and-feel/OPEN.md#p-5-264)).
Waiting on your look ([task 3](../pillars/P-5-look-and-feel/slices/S-388-door-wander/cards/03-look.md)).

## What changed

Step 386 kept a rough room's wall straight for a door's width on each side of a door. That
stopped the lips, but the walls by corridors looked like a box. Now the wall is straight only
for a short stretch by the door (the door's collar, 6 u), and then it may turn in a few units
later. If it would only slant in a little, which looks like a lip, that point goes back on the
straight line instead.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in each test.

## 388.1 room_9 (seed 2002)

Go to **room_9**, a rough room with doors on its east and south walls. Stand inside the room by
each door and look along the wall to each side of it.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2002&generate=1&focus=room_9)

- [ ] **[MUST]** Is there no lip or small step in the wall right beside each door?
- [ ] **[MUST]** Does the wall turn and wander soon after the door's edge, so the room looks
      rough, not like a box with a door cut in it?
- [ ] **[MUST]** Can you walk out of every door of room_9 and back without getting stuck?

## 388.2 room_7 (seed 2002)

Go to **room_7**, a rough room with doors in its north and east walls. Look along the wall each
side of each door.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2002&generate=1&focus=room_7)

- [ ] **[MUST]** Is there no lip beside either door?
- [ ] **[SHOULD]** Do the north and east walls read rough, not boxy, a few steps from their doors?

## Known, not this step

- A hewn room's cut corner can still slant in beside a door ([step 387](../pillars/P-5-look-and-feel/slices/S-387-hewn-door-cuts/tasks.md)).
- Some door walls still run straight past the collar: where a wall point would only slant in a
  little, it goes back on the line, so no lip forms.

<details>
<summary>Reference</summary>

Task 1: `outline.draw_outline` holds a rough (voronoi) room's wall still only to each door's
collar (`DOOR_RUN` 6 u, was 18 u). `_door_knees` adds a still knee at the collar's end and a free
step vertex 3 u past it (`DOOR_STEP`), at most 4 vertices a door. `_door_steps` reads the wall's
depth in each door's 22 u window: while it lies 0.4 to 2.6 u in along 3.5 u or more, or a floor
corner there is sharper than 75 degrees, the wall point whose return clears the most goes back on
the straight line. `_snap_core` moves a Core side within 0.05 u of a door's edge onto it (lava
seed 1 room_4's two floor corners 0.00002 u apart, S-388-Req-2).

"Lip" is measured as in [step 355](S-355-door-shape.md). "Straight share" is the share of a rough
room's door sides (doors left out) whose wall stands on the Box's side (floor 0.5 u in);
"straight run" is how far past a door's end the wall stays there. Step 355's sweep: raced graph 12
rooms (fortress:giant, warren:goblin, intrusion) seeds 2001-2010 moderate and 2009 dramatic, and
graph moderate 12 rooms seeds 1-40: 1066 doors, 1096 rough door ends.

| | Before 386 | Step 386 | Step 388 |
|---|---|---|---|
| Doors with a lip beside them | 116 | 13 (hewn) | 13 (the same hewn doors) |
| Rough door sides, straight share | 0.448 | 0.534 | 0.450 |
| Straight run past a door's end, mean | 15.9 u | 19.1 u | 14.8 u |
| Straight run past a door's end, median | 12.2 u | 14.9 u | 7.8 u |
| Door ends straight 12 u or less (the collar and 6 u) | 49% | 44% | 61% |

Tried: putting back the point nearest the door first, share 0.483; a step 2 u or 5 u past the
collar, within 0.01 of 3 u.

</details>
