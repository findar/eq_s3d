# Step 318: Water below doors

[Step 318](../pillars/P-2-traversable/slices/S-318-water-below-doors/tasks.md) is part of
[P-2, Traversable](../pillars/P-2-traversable/PLAN.md), for
[S-318-Req-1](../pillars/P-2-traversable/slices/S-318-water-below-doors/requirements.md#s-318-req-1).
Waiting on your look ([task 3](../pillars/P-2-traversable/slices/S-318-water-below-doors/cards/03-look.md)).

## What changed

A flooded room's water used to stand higher than the floor of the doorway you came in by, so it stopped in a flat
wall of water across the door. Now the water never stands over a dry floor it touches. If the corridor slopes down
into the room, the water runs up the corridor too, and you walk down into it from a dry floor (you come in by water).
A flooded room now sits lower than its doors, so its corridors slope down into it, where they can. Where a door
can't slope (a stair, a cave throat, a bend), the room keeps its water as a deep pool sunk in the floor, with a dry
ledge at every door, like the lava pits of step 246.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Open the **Map** to find the room named in each test, then
fly there in 3D.

## 318.1 The sump in room 4

This is the room you looked at for [step 281](S-281-covered-floors.md). Its water used to end in a wall at the door
from `room_2`. The room now sits a little lower, so the corridor slopes down into it a bit more.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=sequential&district_plan=mine_delve,temple&seed=2031&generate=1)

- [ ] **[MUST]** Walking from `room_2` to `room_4`, does the corridor floor slope down into water before you reach the
      room?
- [ ] **[MUST]** Is the water in the corridor one flat sheet with the room's water, at the same height?
- [ ] **[MUST]** Is there no wall of water standing across the doorway?
- [ ] **[MUST]** Where the corridor's floor comes out of the water, is that floor dry, and is `room_2`'s doorway dry?
- [ ] **[SHOULD]** Does the water's edge in the corridor look like a shore (the floor rising out of it), not a hard
      line?

## 318.2 A cave gallery you walk down into

Seed 2012's `room_1` is a flooded gallery with two ways in, `corr_0` and `corr_1`. Both slope down into it.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=cave&layout=graph&verticality=moderate&room_count=12&seed=2012&generate=1)

- [ ] **[MUST]** Down each of the two corridors, does the water start partway down the slope and fill the rest of the
      corridor and the room?
- [ ] **[MUST]** Is there no wall of water at either doorway?
- [ ] **[MUST]** Are both corridors' top ends dry, with the water well below the next room's floor?
- [ ] **[SHOULD]** Does the room still read as a flooded gallery (water over the whole floor, knee to waist deep)?

## 318.3 A gallery with a pool

Seed 7's `room_9` is a flooded gallery whose two doors come in level with its floor. Water over the whole floor would
stand over both doorways, so its water is a deep pool sunk in the floor instead, with a dry ledge at each door.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=cave&layout=graph&verticality=moderate&room_count=12&seed=7&generate=1)

- [ ] **[MUST]** Is there a pool of water in `room_9`, sunk below the floor?
- [ ] **[MUST]** Is each doorway dry, with floor (a ledge) between it and the pool?
- [ ] **[MUST]** Can you walk from one door to the other around the pool without swimming?
- [ ] **[SHOULD]** Does it read as a flooded gallery (a big pool), not a small puddle?

## Known, not this step

- Most cave water rooms (97 of 167 measured) hold a pool, not a whole-room flood: their doors are throats, angled
  lines or stairs, which keep the room level. That is a follow-up in the
  [slice's archive](../pillars/P-2-traversable/slices/S-318-water-below-doors/archive.md).
- The water in a corridor is drawn but has no water region of its own yet: in the game you are "in water" only once
  you pass the room's doorway. That is a follow-up in the same archive.

## Reference

<details>
<summary>How it works and what was measured</summary>

- The level: [`generators/semantics.py`](../../generators/semantics.py) `flood_levels` (used by `flood_level` and
  `settle_floods`). Each door is a ledge (its floor at least `FLOOD_FREEBOARD`, 1 u, over the water), or under the
  water with the corridor's far end at least 1 u over it (entered by water), or under the water with the corridor
  running into another pool at the same line. A room left under `FLOOD_MIN_DEPTH` (1 u) of water is dry and its
  water region is dropped, and the room takes a pool (`place_lava` kind "water": a `pool_<n>` region, a 2 u ledge at
  each door, 1.5 H deep) where it can't keep a whole-room flood. Before that, the layout keeps the room's sink
  ([`generators/layout.py`](../../generators/layout.py) `_keep_flood_sinks`) and `sink_floods` lowers a flooded room level with its doors (and its corridors'
  ends) by what its water needs, when every door is a plain ramp (not a stair, cave throat or angled line) within
  grade 0.5 on its carrying leg, the sink is at most the room type's own, and nothing below is in the way.
- The corridor's water: [`generators/geometry.py`](../../generators/geometry.py) `corridor_water_line` and
  `MeshBuilder._add_corridor_flood`, which cuts the corridor's floor faces at the water line and lays a flat,
  non-collidable water sheet over the part under it.
- Measured over graph builds, 12 rooms, moderate, seeds 1-10 and 2001-2040 (dungeon, cave, raced giant fortress with
  goblin warren, and mine_delve then temple): rooms with water over a floor they touch, before 178 of 178 water
  rooms (cave 167, mine/temple 11), after 0. Every water room keeps water: cave 70 flooded and 97 pools, mine/temple
  10 flooded and 1 pool. A pool lies toward the room's far end from its doors, and a flooded room's corridors run
  straight where its walls allow, so it can sink. The plain dungeon and the raced builds make no water rooms.
- 318.1: `room_4` (sump) sank from -7.5 to -8.35, its water at -4.75 (3.6 deep; was -3.9); `corr_2` rises to -3.75 at
  `room_2`.
- Tests: [`tests/test_water_below_doors.py`](../../tests/test_water_below_doors.py).

</details>
