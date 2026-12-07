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
3. **A flooded room level with its doors sinks** (task 1, `semantics.sink_floods`, run by `settle_floods`): the room
   and its corridors' ends go down by what its water needs, at most the type's own sink, only when every door is a
   plain ramp (no stair, Bridge, drop, U-route, angled line or cave throat) within grade 0.5 on its carrying leg and
   nothing below is in the way. It brings seed 2031's room_4 back to its full 3.6 u; in caves it rarely applies
   (water rooms keeping water: 53 of 167 with the cap alone, 54 with the sink), since a cave's doors are mostly
   throats and angled lines, which hold their rooms level.
4. **Owns widened** (task 1): the water level is set in `generators/semantics.py` (`flood_level`, `settle_floods`),
   edited there as the brief allowed. Three test fixtures whose flooded rooms went dry moved to builds that keep
   water: `tests/test_flooded_rooms.py` (cave dramatic 23 -> 26, sunken ruin graph 5 -> 2), `tests/test_resize.py`
   (ruin seed 1 -> 4), `tests/test_planner.py` (the double-add check on a 10-room graph, seed 4), and
   `tests/test_cave_purpose.py` now asks a flooded gallery for its water region only when it keeps water.

## Follow-ups

- **Many flooded rooms are dry.** 113 of 167 cave water rooms (graph 12 moderate), 37 of 53 cave dramatic, and about
  two in three sunken-ruin ones (seeds 1-20) can't keep water under their doors: a door goes down to a lower room, is
  a stair, a cave throat or an angled line, or the Z route's jog is too short to take the sink. The layout (`_assign_elevation`, `generators/layout.py`, step 311's while it runs) could
  keep the Room_Type's sink so a flooded room sits below its doors; or a deep pool (swum) with a ledge at the door,
  like step 246's lava pits, would keep the water where the room can't sink.
- **A flooded corridor has no water region.** Its water is drawn, but the room's region stops at the wall, so in the
  client the player is "in water" only past the door. A region per flooded corridor leg needs the corridor's final
  line (after `transitions.measure_winds`, in `ai/expand.py`).
- **A resize keeps the water line** where it was (`resize._carry`), so a resize that moves a door's floor isn't
  checked against the rule.
