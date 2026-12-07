# Archive — S-318 Water below doors

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Water below doors is step 318** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The water's rule** (task 1, `generators/semantics.py` `flood_levels`). At each door a flooded room's water is
   1 u (`FLOOD_FREEBOARD`) under the door's floor (a ledge), or over it with the corridor's far end 1 u over the water
   (entered by water: `geometry.corridor_water_line` and `MeshBuilder._add_corridor_flood` lay the water up the
   corridor to its shore), or over it with the corridor running into another pool at the same line. The highest line
   that fits; under 1 u deep (`FLOOD_MIN_DEPTH`) the room is dry and its region dropped. Before: 178 of 178 water
   rooms stood over a door's floor (graph 12 moderate, seeds 1-10, 2001-2040); after: 0.
3. **A flooded room sinks under its doors** (task 1, after the lead's review: drying rooms lost the feature). The
   layout keeps the Room_Type's sink once the floors stand (`generators/layout.py` `_keep_flood_sinks`, after the
   elevation passes): the room goes under its dry neighbours' floors by its water and 1 u, no lower than each edge's
   cap and its Level's band. The semantic pass (`semantics.sink_floods`) sinks it further, with its corridors' ends,
   where every door is a plain ramp within grade 0.5 on its carrying leg. Seed 2031's room_4 keeps its full 3.6 u.
4. **Where a door can't slope down, the water is a pool** (task 1): stairs, cave throats, angled lines and short
   bends hold a room level, so its water is a sunk pool with a ledge at every door, as in step 246's lava pits
   (`semantics.place_lava` kind "water", `pool_<n>` regions, `POOL_LEDGE` 2 u, 1.5 H deep; built by
   `geometry._add_lava` with a water sheet and no vent; swum by the walk gate). A pool keeps every Outline throat
   joined to the Core as the bare room had it (`_wide_ways`). Over graph 12 moderate, seeds 1-10 and 2001-2040:
   water rooms keeping water 178 of 178 (cave 70 flooded and 97 pools, mine/temple 9 and 2); rooms with water over a
   floor they touch, before 178, after 0.
5. **Owns widened** (task 1): `generators/semantics.py` (the water level, pools), `generators/layout.py` (the sink;
   free once step 311 merged), `analyzer/traverse.py` and `generators/resize.py` (read pools as lava pits are read),
   with their tests. Fixtures whose rooms lost a whole-room flood (they keep a pool) moved to builds that keep one:
   `tests/test_flooded_rooms.py` (cave dramatic 23 -> 26, sunken ruin graph 5 -> 2, sunken ruin classic flat 7 -> 8),
   `tests/test_resize.py` (ruin seed 1 -> 4), `tests/test_planner.py` (the double-add check on a 10-room graph, seed
   4); `tests/test_cave_purpose.py` asks a flooded gallery for its water region only when it floods;
   `tests/test_wind_route_mesh.py` skips a flooded corridor's non-collidable water when it counts floor faces.

## Follow-ups

- **A water pool is a ledge, not a flood.** 97 of 167 cave water rooms (graph 12 moderate) hold a pool rather than
  a whole-room flood: their doors are throats, angled lines or stairs, which the layout keeps level. A cave layout
  that let a throat drop into a flooded gallery would flood more of them whole.
- **A flooded corridor has no water region.** Its water is drawn, but the room's region stops at the wall, so in the
  client the player is "in water" only past the door. A region per flooded corridor leg needs the corridor's final
  line (after `transitions.measure_winds`, in `ai/expand.py`).
- **A resize keeps the water line** where it was (`resize._carry`), so a resize that moves a door's floor isn't
  checked against the rule.
