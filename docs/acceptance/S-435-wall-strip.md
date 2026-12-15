# Step 435: Wall texture strip

[Step 435](../pillars/P-5-look-and-feel/slices/S-435-wall-strip/tasks.md) is part of
[P-5, EverQuest look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-435-Req-1](../pillars/P-5-look-and-feel/slices/S-435-wall-strip/requirements.md#s-435-req-1). It
comes from your look at [step 393](S-393-hall-lengths.md): in seed 2009, "there is a strip of
texture improperly aligned" ([P-5-376](../pillars/P-5-look-and-feel/OPEN.md#p-5-376)).
Waiting on your look ([task 3](../pillars/P-5-look-and-feel/slices/S-435-wall-strip/cards/03-look.md)).

## What changed

A hall is built in short pieces. On one side of every rough hall, each piece started its
bricks in the wrong place, so the wall broke into narrow strips, floor to roof, each one
shifted from the next. The big halls next to room_1 had this. Now every piece carries on from
the one before it, and a straight hall's bricks line up with the rooms' walls.

The same fix went into a few other walls built in pieces: pillars and other solid shapes in
a room, winding tunnels, the round walls of a spiral stair and of a pit ramp, and the one spot
where a room's wall texture closed its loop (now always in a corner).

A test checks every wall in 40 zones for this.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in each test.

## 435.1 The halls by room_1 (seed 2009)

Go to **room_1**. Walk into the big halls on its east and west sides and look along each wall.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=dramatic&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2009&generate=1&focus=room_1)

- [ ] **[MUST]** Do the brick walls read even, with no narrow strip of bricks that sits off from the bricks beside it?

## 435.2 A spiral stair (seed 2009)

Go to the spiral stair in the hall **corr_2** (from room_5 up to room_9). Walk up it and look at
its round walls.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=dramatic&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2009&generate=1&focus=corr_2)

- [ ] **[MUST]** Does the rock on the stair's walls run on round the curve, with no strips?

## 435.3 A pit ramp (seed 2009)

The link opens on a pit ramp, a hall that winds down round a pit (by room_8, a goblin part).
Walk down the ramp and look at the wall beside you and the ledge's edge.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=dramatic&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2009&generate=1&focus=22,-68,-120)

- [ ] **[MUST]** Does the rock on the pit's walls run on round the curve, with no strips?

<details>
<summary>Reference</summary>

- The cause: `_add_rough_leg` in [`generators/geometry.py`](../../generators/geometry.py) laid
  one wall's pieces from each piece's far end back while counting its texture run forward,
  so each piece's `u` started a piece and a half off its neighbour's (0.48 of a repeat at
  15 u pieces). `_add_winding_leg` and `_add_solid` did the same.
- The fix: each wall piece carries the run on from the one before, and a hall's walls start
  world-aligned; a rough leg counts each side from both ends toward its sharpest bend, so its
  ends meet the room walls in step. Curved walls (spiral stair, pit ramp) take `u` from the
  distance along them, not each facet's own projection; an Outline room's wall loop closes
  its run at its sharpest corner; a broken opening's rim is laid flat triangle by triangle,
  each at true scale.
- Measure (`tests/test_wall_texel.py`, seeds 1-40 over ten races and themes, 400 builds):
  wall faces off their material's scale by more than 5%, and broken seams between two
  coplanar faces of one wall. Before: 88 off-scale faces, 12794 seams, 36 seeds with any.
  After: 0, 0, 0.

</details>
