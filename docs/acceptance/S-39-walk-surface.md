# Step 39: Walk surface fixes

[Step 39](../pillars/P-2-traversable/slices/S-39-walk-surface/tasks.md) is part of [P-2, Traversable](../pillars/P-2-traversable/PLAN.md).

## What changed

Rough rooms (caves and other rooms with lumpy walls) are drawn from many small floor pieces. Sometimes a very thin
gap was left between two pieces, and its two sides stood up as a thin wall. In one outdoor dungeon that wall stood
right across a doorway. Now those gaps are filled with floor.

Rough rooms also had thin points of floor, too narrow for a player to stand on, poking into the wall. Now those are
left out, and sharp floor corners are cut off, so the wall runs smoothly where you walk.

When decor puts a Prop where it would cut off part of a room's floor, that Prop is now left out of the room.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test below has its own link.

## 39.1 No wall across a doorway

A small outdoor dungeon of 5 rooms, with dramatic height. Before, a thin wall stood across the west doorway of
room_1, the second room in. A player could not walk through it, and the build failed its walk check. Now the
doorway is open floor.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&verticality=dramatic&seed=1020&generate=1)

- [ ] **[MUST]** Use **Map** to find room_1. Can you walk from room_0 into room_1 through its west doorway without
      bumping into anything?
- [ ] **[MUST]** Is there no thin wall or sliver of rock standing in any doorway of room_1?

## 39.2 Smooth cave walls in a lower room

A small outdoor dungeon of 5 rooms. Its room_4, on the lower floor, used to have two thin points of floor poking
into the wall: one by the north wall, about 11 u long, and one by the south end. They were too thin to stand on.
Now the wall runs smoothly there.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&seed=7&generate=1)

- [ ] **[MUST]** Walk all the way around the edge of room_4. Can you reach the wall everywhere, with no thin crack
      of floor running into it?
- [ ] **[SHOULD]** Do the walls still look like a rough cave, not cut flat?

## 39.3 Smooth cave walls in the first room

A small outdoor dungeon of 5 rooms. Its first room, room_0, had a long thin point of floor at its south end
(about 9 u long) and a short one at its north end. Now both are gone.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&seed=12&generate=1)

- [ ] **[MUST]** Walk around the edge of room_0. Is there no thin crack of floor running into the wall?
- [ ] **[MUST]** Can you still walk through both of room_0's doorways?

## 39.4 A Prop that blocked floor is left out

A small outdoor dungeon of 5 rooms with Decor set to normal. In room_4, on the lower floor, one Prop used to stand
where it cut off a corner of the floor, so a player could not reach it. Now that Prop is left out, and the panel
says so.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&room_count=5&decor=normal&seed=2&generate=1)

- [ ] **[MUST]** Does the panel show a warning that 1 Prop that cut floor was left out?
- [ ] **[MUST]** Use **Map** to find room_4. Can you walk into every corner of it, past all its Props?
- [ ] **[SHOULD]** Does room_4 still look decorated, not bare?

## Known, not this step

- **A few short points of floor are left.** Four very short ones (about 4 u) are left over all the rough rooms
  measured. They are listed in the [step's archive](../pillars/P-2-traversable/slices/S-39-walk-surface/archive.md#follow-ups).
- **A Prop that cuts floor is left out, not moved.** A room can have one Prop fewer than it drew. Moving or swapping
  it is open item [P-5-38](../pillars/P-5-look-and-feel/OPEN.md#p-5-38), for the decor step.
- **Nothing here has been looked at in the 3D viewer yet.**

## Reference

<details>
<summary>Request bodies and measurements</summary>

Tests 39.1 to 39.4 are cases a, c, d and e below; case b is case a at Size large.

Every build ran through `/api/generate`, one at a time and alone (under `scripts/heavy.py`): rule planner, no API
key, `EQ_PATH` = `F:\everquest_rof2`, branch `agent/s39` at `cc27b2f`, port 8040. Each case is a Controls request
with only the fields shown; every other control is at its default (Decor none unless named). The bodies, exactly as
sent:

| Case | Request body |
|---|---|
| a | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "verticality": "dramatic"}, "seed": 1020}` |
| b | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "verticality": "dramatic", "size": "large"}, "seed": 1020}` |
| c | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon"}, "seed": 7}` |
| d | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon"}, "seed": 12}` |
| e | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "room_count": 5, "decor": "normal"}, "seed": 2}` |

Each passed the gate on its first build (`validated`, 1 attempt). Seeds are not swapped. "Base" is `700654e`, the
slice's base.

| Case | Build | Time | Vertices | Warnings | Base |
|---|---|---|---|---|---|
| a | `gen_1796023495_bb85f0` | 3.8 s | 7,424 | none | fails "room_1: wall across throat" |
| b | `gen_1796023498_d65ae9` | 2.9 s | 7,424 | none | the same zone as a |
| c | `gen_1796023502_87250f` | 2.4 s | 7,648 | none | passes |
| d | `gen_1796023504_00d166` | 2.3 s | 8,504 | none | passes |
| e | `gen_1796023506_0b3088` | 9.1 s | 8,823 | `decor_dropped:cuts_floor (...): 1` | passes; fails at `5d09f6c`, before task 7 |

Case a: room_1's box is (-69, -34) to (-10, 29), floor 16 u; the doorway (Throat) that had the wall is (-69, 1) to
(-30, 19), toward room_0 at (-186, 20). The wall was a 0.17 u wide gap between two floor Cells (task 1, `81b1730`).

Thin floor ("fingers"): floor no 2 u body covers, at least 4 u long, read off the plan's Outlines (task 2's measure,
`34597c4`). Base vs now:

| Case | Room | Box | Floor | Fingers, base | Fingers now | Wall faces with no floor beside them, base / now |
|---|---|---|---|---|---|---|
| c | room_4 | (96, -186) to (174, -54) | -71 u | 2, 31.4 u^2: (142, -61) 11 u, (152, -161) 6 u | 0 | 4 / 0 |
| d | room_0 | (-48, -220) to (14, -146) | -2.5 u | 2, 33.1 u^2: (-7, -215) 9.5 u, (-34, -148) 4.75 u | 0 | 0 / 0 |

Case e: room_4's sidecar `decor_drops` has "cuts floor: cuts 136 u^2 of floor at (161, -19, -83) in room_4 off from
the entrance"; `decor` has `props` 21, `cut` 1. The same plan at `5d09f6c` fails the gate on that Prop (task 7,
`f19892b`).

</details>
