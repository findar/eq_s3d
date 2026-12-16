# Step 413: Corridors round a hub hall

[Step 413](../pillars/P-5-look-and-feel/slices/S-413-hub-corridors/tasks.md) is part of
[P-5, EverQuest look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-413-Req-1](../pillars/P-5-look-and-feel/slices/S-413-hub-corridors/requirements.md#s-413-req-1)
([P-5-325](../pillars/P-5-look-and-feel/OPEN.md#p-5-325)). Waiting on your look
([task 3](../pillars/P-5-look-and-feel/slices/S-413-hub-corridors/cards/03-look.md)).

## What changed

[Step 411](S-411-hub-hall.md) put a race's great hall in the middle of its zone, with rooms all
round it. But the rooms round it often wanted two passages out of the same wall, or round the
same corner, and the two would have run into each other. The generator then left one of the
passages out, so a way the plan asked for was never built.

Now, when two passages would run into each other, one of them moves its doors along the walls,
or goes out of another wall and round, before any passage is left out. So the rooms round the
great hall keep their ways in and out. Zones with no race are not changed.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in
each test.

## 413.1 A froglok great hall gets its third way out (seed 56)

Go to **room_5**, the great hall (the zone's deep end). Its passage to **room_2** would come in
at room_2's east wall right where the stair up from **room_3** comes in, so without this step
it is left out. Now its doors move along the walls: the passage comes into the middle of
room_2's east wall, and the stair's door sits to the north of it. So the great hall has three
ways out.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=froglok&layout=graph&verticality=moderate&room_count=12&seed=56&generate=1&focus=room_5)

- [ ] **[MUST]** Does room_5 have three doors: to room_2, room_8 and room_9?
- [ ] **[MUST]** Can you walk from room_5 to room_2 along that passage, and back?
- [ ] **[MUST]** At room_2, do the passage from room_5 and the stair from room_3 each come in through their own door, with no passage running through another or through a wall?
- [ ] **[SHOULD]** Does the passage from the great hall to room_2 look like a way someone dug on purpose?

## 413.2 Two rooms next to a froglok great hall stay joined (seed 11)

Go to **room_8**, next to the great hall **room_6**. Without this step the passage from room_8
to **room_9** is left out. Now its door into room_9 sits off the middle of room_9's west wall
(to the south), so it misses the other passages, and room_8 and room_9 are joined as the plan
asked.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=froglok&layout=graph&verticality=moderate&room_count=12&seed=11&generate=1&focus=room_8)

- [ ] **[MUST]** Is there a passage from room_8 to room_9?
- [ ] **[MUST]** Can you walk from the great hall room_6 to room_8, then on to room_9?
- [ ] **[MUST]** Do room_8's passages (to room_6, room_9 and room_10) each have their own door, with none running into another?
- [ ] **[SHOULD]** Does a door off the middle of its wall look natural?

## 413.3 A goblin great hall keeps all its doors (seed 12)

Go to **room_4**, the great hall. Before this step its passage to **room_2** was left out. Now
every passage the plan asked for is built.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=goblin&layout=graph&verticality=moderate&room_count=12&seed=12&generate=1&focus=room_4)

- [ ] **[MUST]** Is there a passage from room_4 to room_2?
- [ ] **[MUST]** Can you walk out of room_4 through each of its doors?
- [ ] **[SHOULD]** Do the warren's passages round the great hall look like they belong together?

## Known, not this step

- Some clashes still drop a link (about two in five of the old ones): mostly where a stair to
  another floor is in the way, or where one passage would have to cross another to get there.
  The zone is still walkable; the link is just not built
  ([P-5-325](../pillars/P-5-look-and-feel/OPEN.md#p-5-325)).
- In about one zone in ten the great hall still has one or two links
  ([P-5-324](../pillars/P-5-look-and-feel/OPEN.md#p-5-324)).

<details>
<summary>Reference</summary>

- The change: `LayoutGenerator._resolve_conflicts` in
  [`generators/layout.py`](../../generators/layout.py) tries, for each link of a clashing pair
  inside one floor, its doors moved along the facing walls (`_shift_ways`), then the U-route
  detours of step 150 (`_detour_ways`); the first that crosses no room, keeps the ramp's grade,
  runs no longer than the zone's longest link and clashes with nothing is kept. Raced zones only.
- Look zones as the probe builds them (moderate, 12 rooms, home theme): froglok 33, room_3 to
  room_7 on an east U-route (`corr_3`, side E), hall links 2 to 3; froglok 40, room_8 to room_9
  with its doors moved (`corr_9`); goblin 12, room_2 to room_4 (a hall link) kept, nothing lost.
- 413.1 and 413.2 re-picked on master 44c60df (2026-12-14). Seed 33's great hall is now room_5
  and none of its links moves; no froglok seed in 1-160 keeps a link on a U-route detour now
  (goblin 16 still has one, room_10 to room_11, away from its hall), so 413.1 now shows a
  great-hall link kept by moving its doors. Froglok 56: great hall room_5 (inner sanctum), links to room_2,
  room_8 and room_9; room_5 to room_2 (`corr_6`) with both doors moved to the middle of the
  facing walls (y 12). Straight, it met room_2's east wall at y 28, where `corr_9`, the spiral
  stair up from room_3, comes in (y 29). Seed 40's moved link is room_2 to room_4, its doors
  moved 3 u, too little to see; froglok 11 instead: room_8 (next to the great hall room_6)
  to room_9 with its doors moved (`corr_7`), room_8's door in the middle of its east wall,
  room_9's 11 u south of the middle of its 42 u west wall. Both builds validate.
- The numbers over seeds 1-160, per race, are in the slice's
  [archive](../pillars/P-5-look-and-feel/slices/S-413-hub-corridors/archive.md).

</details>
