# Step 402: New shapes

[Step 402](../pillars/P-5-look-and-feel/slices/S-402-new-shapes/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-402-Req-1](../pillars/P-5-look-and-feel/slices/S-402-new-shapes/requirements.md#s-402-req-1),
[S-402-Req-2](../pillars/P-5-look-and-feel/slices/S-402-new-shapes/requirements.md#s-402-req-2) and
[S-402-Req-3](../pillars/P-5-look-and-feel/slices/S-402-new-shapes/requirements.md#s-402-req-3).
Waiting on your look ([task 4](../pillars/P-5-look-and-feel/slices/S-402-new-shapes/cards/04-look.md)).

## What changed

Rooms can now take three new shapes:

- A **dog bone** is two wide ends joined by a narrower middle. It is drawn for halls, and one
  end can be bigger than the other.
- A **T** is a long bar with a stem off its middle. It is drawn for hubs and lairs.
- A **clover** is three round lobes that meet in the middle. It is drawn for hubs and lairs.

Each room draws its own sizes, so no two of these rooms come out the same. The old five shapes
are still the most common. Rough rooms have wandering walls, hewn rooms have a few long flat
walls, and built rooms have straight walls on a grid.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in
each test.

## 402.1 A rough dog bone and clover (seed 66)

Go to **room_3**, a rough hall, then to **room_4** next to it, a rough hub.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&verticality=moderate&room_count=12&seed=66&generate=1&focus=room_3)

- [ ] **[MUST]** Does room_3 read as a dog bone: two wide ends with a narrower middle between them?
- [ ] **[MUST]** Does room_4 read as a clover: three round lobes that meet in the middle?
- [ ] **[MUST]** Can you walk through every door of both rooms, and across every part of their
      floors, without getting stuck?
- [ ] **[SHOULD]** Do their walls still wander like the other rough rooms?

## 402.2 A hewn dog bone (seed 73)

Go to **room_7**, a hewn hall.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&verticality=moderate&room_count=12&seed=73&generate=1&focus=room_7)

- [ ] **[MUST]** Does room_7 read as a dog bone: two wide ends with a narrower middle?
- [ ] **[MUST]** Is there no lip or small step in the wall beside any of its doors?
- [ ] **[MUST]** Can you walk through every door and across the whole floor without getting stuck?
- [ ] **[SHOULD]** Is it made of a few long flat walls, like the other hewn rooms?

## 402.3 A hewn T (seed 35)

Go to **room_1**, a hewn hub. **room_7** in the same zone is a hewn T too.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&verticality=moderate&room_count=12&seed=35&generate=1&focus=room_1)

- [ ] **[MUST]** Does room_1 read as a T: a long bar with a stem off its middle?
- [ ] **[MUST]** Is there no lip or small step in the wall beside any of its doors?
- [ ] **[MUST]** Can you walk through every door and into the end of the stem without getting stuck?
- [ ] **[SHOULD]** Does room_7 look like a different T from room_1 (a longer or shorter stem, say)?

## 402.4 A built dog bone (seed 20)

Go to **room_9**, a built hall.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&verticality=moderate&room_count=12&seed=20&generate=1&focus=room_9)

- [ ] **[MUST]** Does room_9 read as a dog bone, with straight walls on the grid?
- [ ] **[MUST]** Can you walk through every door and across the whole floor without getting stuck?

## 402.5 A built clover (seed 7)

Go to **room_5**, a built hub.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&verticality=moderate&room_count=12&seed=7&generate=1&focus=room_5)

- [ ] **[MUST]** Does room_5 read as a clover: three lobes that meet in the middle, built from
      straight walls?
- [ ] **[MUST]** Can you walk through every door and into every lobe without getting stuck?

## Known, not this step

- A rough room can still show a lip by a door, a narrow neck or a thin sliver of floor, about as
  often in the new shapes as in the old five
  ([P-5-261](../pillars/P-5-look-and-feel/OPEN.md#p-5-261),
  [P-5-292](../pillars/P-5-look-and-feel/OPEN.md#p-5-292),
  [P-5-293](../pillars/P-5-look-and-feel/OPEN.md#p-5-293)).
- A part's smallest width isn't checked against the race's height when a room is drawn
  ([P-5-297](../pillars/P-5-look-and-feel/OPEN.md#p-5-297)); the new parts are sized so they hold
  at the smallest room.

<details>
<summary>Reference</summary>

Each test's link was built the way the server builds it (`ZonePlan.from_controls`, then
`generate_validated` at the pinned seed). Each one validates first try and draws the rooms named:

| Test | Seed | Rooms |
|---|---|---|
| 402.1 | 66 | room_3 rough hall bone, room_4 rough hub clover |
| 402.2 | 73 | room_7 hewn hall bone (the only hewn hall bone in seeds 1-100) |
| 402.3 | 35 | room_1 and room_7 hewn hub tee |
| 402.4 | 20 | room_9 built hall bone |
| 402.5 | 7 | room_5 built hub clover |

Other seeds with the new shapes: 13 (room_9 rough hall bone), 5 (room_1 rough hub clover),
25 (room_3 hewn hub tee), 69 and 92 (built hall bone), 15 (room_8 built lair clover).

The weights (`rules/walls/*.toml`): rough and hewn hall `long 6, blob 2, bone 1`; hub
`cross 4, blob 2, tee 1, clover 1`; lair `blob 4, ell 2, tee 1, clover 1`. Built hall
`rect 6, long 2, bone 1`; hub `cross 4, cut 4, rect 2, tee 1, clover 1`; lair
`rect 8, cut 6, ell 2, tee 1, clover 1`.

The shape contract's 2000-draw sweep per template and finish, draws breaching a rule outside the
known slot families. Hewn after the fix to `generators/outline.py` (a filled piece joins its whole
Cell; a shallow first point by a door is read past; a shallow dip in several pieces fills as one):

| Template | Rough | Hewn | Built |
|---|---|---|---|
| bone | 6 (sliver 3, lip 3) | 0 (was lip 1) | 0 |
| tee | 2 (lip 1, narrow 1) | 0 | 0 |
| clover | 6 (sliver 2, lip 3, narrow 1) | 0 (was lip 4) | 0 |

Today's five in the same rough sweep: blob 4, long 3, cut 1, ell 2, cross 6; hewn and built 0.

</details>
