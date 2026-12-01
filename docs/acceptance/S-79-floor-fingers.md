# Step 79: Floor fingers

[Step 79](../pillars/P-2-traversable/slices/S-79-floor-fingers/tasks.md) is part of [P-2, Traversable](../pillars/P-2-traversable/PLAN.md).

## What changed

Rough rooms (caves and other rooms with lumpy walls) could still keep a thin point of floor running into the wall,
too narrow for a player to walk into. [Step 39](S-39-walk-surface.md) took out most of them, but a few were left:
where the wall bent just before the point, or where the point ended in three short walls. Now the generator cuts
those points off too, with one straight cut each, so the wall meets the floor where a player can reach it.

The cut only takes floor no player could stand on. The rest of the room is the same as before.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test below has its own link.

## 79.1 A long thin point in a dungeon room

A dungeon of 16 rooms. Its room_4 had a thin point of floor about 12 u long at its south side, below a doorway
strip, narrowing to a sliver. Now it ends in a short flat wall where the floor is wide enough to walk.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=16&verticality=moderate&seed=5&generate=1)

- [ ] **[MUST]** Use **Map** to find room_4. Walk along its south wall. Is there no thin crack of floor running
      into the wall?
- [ ] **[MUST]** Can you walk right up to the wall everywhere along that side?
- [ ] **[SHOULD]** Does the wall still look like rough rock, not a neat straight cut?

## 79.2 A short point in a cave room

A cave-themed dungeon of 16 rooms. Its room_4, near its north-west corner, had a short dead end a little narrower
than a player, with a flat end. Now its corners are cut, so a player standing in it touches the walls.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=cave&room_count=16&verticality=moderate&seed=12&generate=1)

- [ ] **[MUST]** Use **Map** to find room_4. Walk into the little dead end near its north-west corner. Can you
      reach its end, with no thin crack of floor past you?
- [ ] **[MUST]** Can you still walk through every doorway of room_4?

## 79.3 A sharp tip by a bend in the wall

The same cave-themed dungeon at seed 18. Its room_12 had a sharp tip of floor on its east wall, near its south
end, where the wall bent just before the tip, so the old cut stopped short. Now the tip is cut off.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=cave&room_count=16&verticality=moderate&seed=18&generate=1)

- [ ] **[MUST]** Use **Map** to find room_12. Walk along its east wall near the south end. Is there no sharp
      sliver of floor poking into the wall?
- [ ] **[SHOULD]** Does the floor there look like it was never cut, with no odd flat face in the rock?

## Known, not this step

- **Only the room outline changed.** The doorway strips and the middle of each room are never cut.
- **Nothing here has been looked at in the 3D viewer yet.**

## Reference

<details>
<summary>Measurements and build details</summary>

Measured on rough (voronoi) rooms only, plan only, seeds 1 to 20: dungeon 16 rooms (159 rough rooms), cave theme
16 rooms (276), outdoor dungeon 8 rooms (143), all moderate. A finger is floor outside the floor's opening by a
2 u disc (a body, `LINK_MIN` across), touching the opening in one place (a dead end), at least 4 u long
(its longest span), on a 0.25 u grid.

| Case | Room | Finger before (long, u²) | After |
|---|---|---|---|
| 79.1 dungeon seed 5 | room_4 at (280, 48) | 7.8 u, 17.6 u² | none |
| 79.2 cave seed 12 | room_4 at (-150, -163) | 4.3 u, 4.8 u² | none |
| 79.3 cave seed 18 | room_12 at (44, 68) | 5.8 u, 6.2 u² | none |
| cave seed 4 | room_5 at (307, -30) | 4.0 u, 3.3 u² | none |
| cave seed 11 | room_11 at (-645, 183) | 4.3 u, 6.9 u² | none |

Fingers over the three zone kinds: 5 before, 0 after. 15 of 578 rough rooms change; the most walkable floor any
room loses is 4.1 u² (0.05%). The cut is `generators/outline.py` `_shave_fingers` (step 79 task 1).

</details>
