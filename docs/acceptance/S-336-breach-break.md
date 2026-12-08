# Step 336: Breach break

[Step 336](../pillars/P-5-look-and-feel/slices/S-336-breach-break/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-336-Req-1](../pillars/P-5-look-and-feel/slices/S-336-breach-break/requirements.md#s-336-req-1) and
[S-336-Req-2](../pillars/P-5-look-and-feel/slices/S-336-breach-break/requirements.md#s-336-req-2). It
comes from your look at [step 314](S-314-breach-entry.md): "314: still having issues". The goblins'
hole into the giants' room was still a clean square cut, with flat stone slabs either side of it and
a thin brick post at its edge. Waiting on your look
([task 3](../pillars/P-5-look-and-feel/slices/S-336-breach-break/cards/03-look.md)).

## What changed

The giants' wall around the goblins' hole is broken now, not cut. Goblin rock sticks into the hole
on a lumpy, ragged line up both sides and across the top, so no edge of the hole is straight. Over
the top of the hole the giants' brick is broken back on a ragged line too, with goblin rock showing
behind it. Brick only sticks into the hole where rock sticks in farther behind it, so no thin piece
of brick stands at the edge on its own.

A few lumps of loose rock lie at the foot of the hole, on the tunnel side. You can walk over them.
The narrow spot inside the tunnel is broken the same way.

The goblins' dirt is no longer laid on the giants' floor at the hole. Their big tiles start right at
the wall, with no half tile of dirt in front of the hole.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in each test.

## 336.1 The hole into room_2

Stand in the fortress room **room_2** and look at the hole the goblins broke through into its wall
(the end of a narrow arm of the room). Then walk through it to **room_7**.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2002&generate=1)

- [ ] **[MUST]** Does the top of the hole end on a ragged, broken line, not a straight square
      edge?
- [ ] **[MUST]** Are the sides and top of the hole lumpy goblin rock, not flat slabs?
- [ ] **[MUST]** Is there no thin brick post standing alone at the edge of the hole?
- [ ] **[MUST]** Can you walk through the hole, over the loose rock, without getting stuck or
      ducking?
- [ ] **[SHOULD]** Does it look like the goblins smashed through the wall, not like a door someone
      built?

## 336.2 Where the brick meets the goblin rock

Walk into the tunnel and turn around to look back at the hole from the goblins' side.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2002&generate=1)

- [ ] **[MUST]** Is the tunnel goblin rock right up to the hole, with the giants' brick and floor
      starting only at the wall?
- [ ] **[MUST]** Do a few lumps of loose rock lie on the tunnel floor at the foot of the hole?
- [ ] **[MUST]** Does the giants' floor start at the wall with whole big tiles, with no half tile of
      goblin dirt in front of the hole?
- [ ] **[SHOULD]** Does the narrow spot inside the tunnel look broken, not like two neat slabs?

## Known, not this step

- In room_2 the hole is still at the end of a narrow arm of the room, as wide as the hole and as tall
  as the giants' room. You asked for the tunnel to break straight into the room's wall instead (your
  look at [step 331](S-331-giant-bands.md), and at step 217's
  [seed 2009](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=dramatic&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2009&generate=1)).
  That arm comes from how the room's shape is drawn, so it is a step of its own.
- Because of that arm, the brick only breaks back over the top of the hole in room_2: its sides are
  the arm's own walls.
- The loose rock lies only on the tunnel side, not on the room's floor.

<details>
<summary>Reference</summary>

Seed 2002 (fortress:giant, warren:goblin intrusion, graph moderate 12): corr_0 runs from room_2 (the
host, an Outline room whose arm ends in the door, W wall at x 67.35, door y 96.1-114.1, head 15) to
room_7.

Task 1: `geometry.add_breach_break` (a pass after every corridor), `_break_wall`, `_wall_beside`,
`_add_broken_piece`, `_add_breach_spill`, `breach_outline`, `breach_slant`, `breach_backed`;
`BREACH_RIM_OVER` 3 to 6 u; `covered._bands` lays no breach band on tiles wider than a band.

Measured per breach from 3 u inside the host room, on rays every 0.1 u over the door (and 2.5 u
past each end, 7 u over its head), raced graph moderate 12 rooms, seeds 2001-2010 (2006 and 2009
have no breach), plus step 217's seed 2009 at dramatic. "Square" counts the hole's top corners
whose head runs level and side plumb for 1.5 u (the brick's outline, then the open hole's); "thin"
counts brick pieces under 1 u wide standing 1 u or more; "heads" counts the heights the hole's
top stands at over the door; "strip" is how far the room's floor runs no wider than the door from
the wall (the Outline's door strip). Before is d2feff77, after is the branch head.

| Seed | Breach (host) | Brick square | Open square | Thin | Heads | Strip (u) |
|---|---|---|---|---|---|---|
| 2001 | corr_11 (room_3 N) | 2 to 0 | 0 to 0 | 0 to 0 | 7 to 22 | 0 |
| 2002 | corr_0 (room_2 W) | 2 to 2 | 2 to 2 | 0 to 0 | 4 to 29 | 87 |
| 2002 | corr_1 (room_11 E) | 0 to 0 | 2 to 1 | 0 to 0 | 3 to 17 | 0 |
| 2003 | corr_11 (room_7 S) | 2 to 0 | 1 to 0 | 0 to 0 | 4 to 26 | 0 |
| 2003 | corr_12 (room_3 N) | 1 to 1 | 1 to 1 | 0 to 0 | 4 to 15 | 0 |
| 2004 | corr_11 (room_0 E) | 2 to 0 | 0 to 0 | 0 to 0 | 4 to 20 | 0 |
| 2004 | corr_12 (room_1 W) | 2 to 0 | 1 to 0 | 0 to 0 | 4 to 38 | 0 |
| 2005 | corr_11 (room_1 S) | 2 to 2 | 0 to 0 | 0 to 1 | 5 to 31 | 3 |
| 2007 | corr_11 (room_5 W) | 2 to 2 | 2 to 2 | 0 to 0 | 4 to 36 | 69 |
| 2008 | corr_1 (room_3 N) | 2 to 2 | 2 to 2 | 0 to 0 | 4 to 26 | 24 |
| 2010 | corr_12 (room_1 N) | 2 to 1 | 1 to 1 | 0 to 1 | 4 to 26 | 0 |
| 2009 dramatic | corr_11 (room_1 E) | 2 to 2 | 2 to 2 | 0 to 1 | 4 to 22 | 54 |

Every breach passes the walk gate before and after, and every build reaches 12 of 12 rooms. The
square corners left are where the room's door strip (or its wall turning off the door plane) is
the hole's side; the thin pieces left are brick wedges over the head at such a corner.

</details>
