# Step 356: Dirt sources

[Step 356](../pillars/P-5-look-and-feel/slices/S-356-dirt-sources/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-356-Req-1](../pillars/P-5-look-and-feel/slices/S-356-dirt-sources/requirements.md#s-356-req-1). It
comes from your look at [343.1](S-343-dirt-drifts.md#3431-the-abandoned-temples-drifts-and-stair-towers): "we need to
blend so that the highest intensity is near sources of dirt, which would be unfinished caves, and then
rapidly fade to significantly lower levels like a logarithmic curve". Waiting on your look
([task 3](../pillars/P-5-look-and-feel/slices/S-356-dirt-sources/cards/03-look.md)).

## What changed

Before, the abandoned temple's dirt was about as heavy in every room. A room far from the mine, like
room_9, was dark all over. Now the dirt comes from where the temple meets the mine's raw cave floor.
Right at that door it is thick. It thins out fast as you walk away from it, and a few steps in it is
light. Past that, every room and hall keeps only a light dusting: along the paths, the walls and the
corners, as before, but much fainter. The dirt counts how far you walk, through doors and down
stairs, so a stair tower's top flight by the cave is dirtier than its lower ones.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in the test.

## 356.1 The abandoned temple's dirt by its cave door

The zone of [343.1](S-343-dirt-drifts.md#3431-the-abandoned-temples-drifts-and-stair-towers). The temple meets the mine
at **room_5**'s door to the mine passage. Stand there first, then walk on: the stair tower from
**room_5 to room_8**, then **room_8**, the tower from **room_8 to room_9**, **room_9** and **room_11**.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=sequential&district_plan=mine_delve,temple&seed=2031&generate=1)

- [ ] **[MUST]** Is the dirt thickest at room_5's door to the mine?
- [ ] **[MUST]** Does it thin out fast, so a few steps into room_5 the tiles mostly show?
- [ ] **[MUST]** Are room_8, room_9 and room_11 lightly dusted, not dark all over?
- [ ] **[MUST]** Does every level of both stair towers still have a little dirt?
- [ ] **[SHOULD]** Is the light dust still along the paths, the walls and the corners?
- [ ] **[SHOULD]** Is the edge of the thick dirt by the door uneven, not a neat half circle?
- [ ] **[SHOULD]** Does the dirt carry on from a room into its halls with no line at the door?

## Known, not this step

- The only source is a door to natural ground. A crack, a collapse or a breach inside the temple
  is no source of its own yet.
- The walk down a stair is counted as twice its drop, an estimate, not the stair's real path.
- Not looked at in the game itself (the client).

<details>
<summary>Reference</summary>

Code: `generators/covered.py` `source_doors` (the walked distance from the nearest source to every
door, through the rooms and halls), `source_distance`, `source_share` (whole at the source, falling
as `spill_fall` at `SOURCE_FALL`, 0.12 of a ruin's reach), `fade_amount` (the source's share, then
the drifts at `SOURCE_LOW`, 0.3);
`generators/geometry.py` `MeshBuilder._fade_faces` (each point's height read in a hall).

Seed 2031, the dirt weight on a 1 u grid, mean and peak, before and after. Room_5 (the source room):
0 to 4 u from the source 0.45 / 0.48 before, 0.83 / 0.96 after; 4 to 8 u 0.46 / 0.59, 0.60 / 0.70;
8 to 16 u 0.54 / 0.81, 0.39 / 0.52; 16 to 32 u 0.61 / 0.96, 0.24 / 0.38; 32 to 64 u 0.49 / 0.97,
0.15 / 0.30; the room 0.54 / 0.97, 0.26 / 0.96. Room_8 (236 u or more from the source) 0.34 / 0.97,
0.10 / 0.29. Room_9 (166 u) 0.54 / 1.00, 0.16 / 0.30. Room_11 (315 u) 0.20 / 1.00, 0.06 / 0.30. The
stair towers, mean weight per level (4 u of height): room_5 to room_8 0.40 to 0.52 before, 0.12 to
0.17 after (the top level the heaviest); room_8 to room_9 0.49 to 0.72, 0.15 to 0.22.

</details>
