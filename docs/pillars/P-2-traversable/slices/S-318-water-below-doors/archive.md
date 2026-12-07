# Archive — S-318 Water below doors

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Water never above a floor it touches (178 of 178 water rooms keep water, 0 over a door): the layout keeps a flooded room's sink, its corridors straightened to slope into the water; a deep pool with dry ledges, toward the far end, where a door can't slope | `0aaec98c` .. `ff0d1533` |
| 2 | Acceptance: [step 318](../../../../acceptance/S-318-water-below-doors.md) | `f0155c72` |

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
6. **A pit's weld keys round the float32** (task 1, `generators/geometry.py` `_weld`): `_add_lava` welded on
   `round(x, 4)`, and a live spec's Outline vertex (188.36825000000002) rounds the other way from its saved copy
   (188.36825), so a water pool's room rebuilt from its saved spec made another TER and the partial rebuild fell back
   to full (`test_partial_rebuild` districted). Keyed on the float32 the TER stores, the two agree; lava rooms had
   the same latent flaw. Recorded rooms re-recorded: `cave_graph` (a flooded gallery's pool replaces its dais),
   `mine_delve_ogre_rough` (two floor cells 0.01 u).
7. **A water pool lies toward the room's far end** (task 1, the coordinator's call after the f9 failure):
   `place_lava` tries a water pool's 40 middles farthest from the doors first, then lava's spread-out draw, so a dry
   floor stays at the doors. Seed 4's hewn mine_delve sump (flat, so it can't sink) reads as a room in the survey
   again (191 floor cells, where a centred pool left none). Sweep unchanged: 178 of 178 water rooms keep water, 0 with
   water over a floor they touch; walk gate passes on the 22 seeds above.
8. **A flooded room's links run straight** (task 1, the coordinator's option 2): `layout._straight_across` gives
   a flooded Room_Type's corridors the shared-span door line where two facing walls share enough span for a straight
   corridor at full width (`embed.STRAIGHT_NEED`), as jittered placements and mixed-race pairs already had. A short
   Z jog had a slope run of 0, so `_edge_cap` held the room level. Seed 4 hewn mine_delve flat: the sump sinks to
   -7.5 under room_6 (-1.65), floods whole and keeps its raised floor (f9 median 0 -> 0.056). Sweep: 178 of 178 keep
   water (mine/temple now 10 flooded and 1 pool), 0 over a floor they touch; hash goldens of builds without water
   unchanged. Fixtures: `test_planner` double-add counts a pool's strips once; `test_edits_rooms` District records
   move from seed 4 to seed 9 (seed 4's floors moved and its Threshold's far room became the only way back past a
   drop, so the removal is refused); `sunken_ruin_lizardman` re-recorded.

## Follow-ups

- **A water pool is a ledge, not a flood.** 97 of 167 cave water rooms (graph 12 moderate) hold a pool rather than
  a whole-room flood: their doors are throats, angled lines or stairs, which the layout keeps level. A cave layout
  that let a throat drop into a flooded gallery would flood more of them whole.
- **A flooded corridor has no water region.** Its water is drawn, but the room's region stops at the wall, so in the
  client the player is "in water" only past the door. A region per flooded corridor leg needs the corridor's final
  line (after `transitions.measure_winds`, in `ai/expand.py`).
- **A resize keeps the water line** where it was (`resize._carry`), so a resize that moves a door's floor isn't
  checked against the rule.
