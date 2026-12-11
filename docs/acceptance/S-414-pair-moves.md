# Step 414: Clashing pairs moved together

[Step 414](../pillars/P-5-look-and-feel/slices/S-414-pair-moves/tasks.md) is part of
[P-5, EverQuest look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-414-Req-1](../pillars/P-5-look-and-feel/slices/S-414-pair-moves/requirements.md#s-414-req-1)
([P-5-326](../pillars/P-5-look-and-feel/OPEN.md#p-5-326),
[P-5-327](../pillars/P-5-look-and-feel/OPEN.md#p-5-327)). Waiting on your look
([task 3](../pillars/P-5-look-and-feel/slices/S-414-pair-moves/cards/03-look.md)).

## What changed

[Step 413](S-413-hub-corridors.md) let one of two passages that would run into each other move
its doors, or go out of another wall and round, before a passage was left out. But often one
passage moving was not enough: a stair to another floor was in the way, or each passage needed
to move a little. Then a passage the plan asked for was still left out. And zones with no race
never moved a passage at all.

Now both passages can move together: a stair can take another way up or down while the other
passage moves its doors, and a stair can go round the passages in its way, moving them too. So
about half of the passages that were left out before in zones with a race are now built. Zones
with no race are not changed yet.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in
each test.

## 414.1 A goblin room keeps its way to room_0 (seed 59)

Go to **room_1**. Before this step the passage from room_1 to **room_0** was left out, because
it ran into the stair from room_1 down to **room_6**. Now the stair goes down another way, out
of room_1's west wall, and the passage to room_0 has its doors moved a little along the walls,
so both are built.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=goblin&layout=graph&verticality=moderate&room_count=12&seed=59&generate=1&focus=room_1)

- [ ] **[MUST]** Does room_1 have a passage to room_0 and a stair down to room_6?
- [ ] **[MUST]** Can you walk from room_1 to room_0 and back, and down the stair to room_6 and back?
- [ ] **[MUST]** Do the passage and the stair each have their own door, with neither running through the other or through a wall?
- [ ] **[SHOULD]** Does the passage to room_0, with its doors off the middle of the walls, look natural?

## 414.2 A kobold stair goes round two others (seed 59)

Go to **room_1**. Before this step two passages were left out: room_1 to **room_0**, and room_0
to **room_3**, because the stairs round room_1 had no clear way. Now the stair from room_1 up to
**room_4** takes another way, and the two stairs in its way (room_1 down to **room_6**, and
**room_8** to room_4) move too. Every passage the plan asked for is built.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=kobold&layout=graph&verticality=moderate&room_count=12&seed=59&generate=1&focus=room_1)

- [ ] **[MUST]** Is there a passage from room_1 to room_0, and one from room_0 to room_3?
- [ ] **[MUST]** Can you walk from room_1 to room_0 to room_3, and climb from room_1 to room_4 and down to room_6?
- [ ] **[MUST]** Do room_1's three stairs each leave by their own door, with no stair running through another?
- [ ] **[SHOULD]** Do the stairs round room_1 look like ways the kobolds dug, not stray loops?

## Known, not this step

- Some clashes in raced zones still leave a passage out (about half of the old ones): mostly a stair
  with no other clear way, or a passage that would have to cross another to reach its room.
  The zone is still walkable; the link is just not built
  ([P-5-326](../pillars/P-5-look-and-feel/OPEN.md#p-5-326)).
- Zones with no race still leave a passage out where two run into each other: the same moves
  would keep about three in four of those, but they change zones many tests are pinned on
  ([P-5-327](../pillars/P-5-look-and-feel/OPEN.md#p-5-327)).
- A stair moved this way takes only full-width lanes: a narrow stair built as a water column
  joined its floors with no swim (froglok seed 58), so that case still leaves its link out.

<details>
<summary>Reference</summary>

- The change: `LayoutGenerator._resolve_conflicts` in
  [`generators/layout.py`](../../generators/layout.py), raced zones, after a stair reroute and
  step 413's one-link move, tries `move_pair`: each link of the pair at its place or at one of
  its placements (`placements`: a link's doors along its walls or a detour; a stair's other
  routes of stock's lanes), the pairs with fewer narrow stairs and the least moved first; then
  `stair_through`: a stair on another route where at most two corridors are in its way, each
  moved (a link by step 413's move, a stair by `_reroute_stair`).
- Look zones as the probe builds them (moderate, 12 rooms, home theme): goblin 59, `corr_1`
  room_1-room_0 doors moved, `corr_4` room_1-room_6 stair on another route (side W); kobold 59,
  `corr_2` room_1-room_4 stair on route 3 (side S), `corr_4` room_1-room_6 and `corr_7`
  room_8-room_4 rerouted, `corr_1` room_1-room_0 and `corr_9` room_0-room_3 kept.
- The numbers over seeds 1-160, per race and theme, are in the slice's
  [archive](../pillars/P-5-look-and-feel/slices/S-414-pair-moves/archive.md).

</details>
