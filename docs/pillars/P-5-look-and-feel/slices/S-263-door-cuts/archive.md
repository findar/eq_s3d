# Archive — S-263 Door cuts

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `_corridor_openings` cuts a plain corridor's door where its built line crosses the wall plane; `wall_styles._draw_rooms` draws transitions and route lines before the outlines, so throats sit on the doors as built: doors off their corridor's edges 4 to 0, unfitted ends 2 to 0, faces past a door's plane 12 to 0 (cave and warren graph seeds 1-10, warren dragon 139951793) | `8edd646d`, `190dc74f` |
| 1 (fix) | A resize judges its affected rooms after the walls are redrawn, so a door slid by a resize is compared where it will be built (graph16_s2's room_4 now named) | `6a1b40f3` |

## Decisions

1. **Door cuts is step 263** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A plain corridor's door is cut where its built line's strip crosses the wall plane** (task 1, `_corridor_openings`: a route line or an angled corridor's entry line, `_strip_crossing`), not from the route leg's line and planned heading; the leg's cut stays for every other corridor. To keep each outline room's Throats on those doors, `wall_styles._draw_rooms` now draws the transitions and route lines (`draw_transitions`) before the rooms' Outlines (neither reads an Outline; each room keeps its own stream). This widened task 1's Owns to `generators/wall_styles.py` (`_draw_rooms`, the throat side). Cave and warren graph seeds 1-10 and warren dragon 139951793: doors off their strip 3 (0.92 u) and 2 (up to 7.5 u) to 0, `fits` false 2 to 0, corridor faces past a door's plane 12 to 0, all 21 gate on their pinned seed.
3. **A resize judges its Affected_Set after the dressing** (task 1 fix, `generators/resize.py`, a further Owns widening): since doors follow the route lines, which the dressing measures again, `_affected` (and the lava hosts, now `_hosts`) runs after `redress`; `_fit`'s door checks (`_doors`) read the route's own door, without lines measured for the old rooms. Found by the batch full run: test_resize graph16_s2, narrowing room_2 slid corr_2's far door on room_4, which the stale line hid.

## Follow-ups

- **The SQL door rows (`sqlexport.corridor_openings`) still centre a doorway on the route leg's line**, not on the built line's crossing step 263 cuts: a route line or angled corridor's door row can stand off its cut (up to 7.5 u at warren dragon 139951793 corr_1). Not measured further.
