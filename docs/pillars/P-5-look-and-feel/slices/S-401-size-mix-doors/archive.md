# Archive — S-401 Size mix and door places

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Size mix and door places by race: A race's size mix and its doors off their walls' middles; Stair rooms that hold their flight, halls capped under a hill, no wall slivers | `0f6db971`, `668cc299` |
| 2 | Acceptance section: Acceptance file for size mix and door places | `e08818f2` |
| 5 | A warren's size mix under the great hall: A raced zone draws a second hall under its great hall; Its check and walk lines done; A room's reached floor follows a drop down from its door; Room_context takes the drop limit from layout, not the walk gate | `4d790616`, `09d47476`, `e219cc29`, `f34b0f0b` |
| 6 | A warren's second hall stands clear: dropped 2026-12-23: no longer wanted as a fix | — |
| 3 | The look: passed 2026-12-23 | — |

## Decisions

1. **Size mix and door places is step 401**. Opened from open items whose files no step in flight owns.
2. **A raced zone's size classes run from the band's floor to a great hall at its top**
   (task 1): `semantics.class_side`. The huge class is the footprint band's top (26 H) for
   every race with a `SIZE_MIX` row, drawn at full size (`room_footprint`: long side 26 H,
   short 26 H over the root of its aspect). Tiny is the floor (8 H); the classes between climb
   a curve whose depth puts a medium room the race's mix under the hall in area, capped at
   `SIZE_MIX_DEPTH` 0.875 (medium at least about 9.2 H); `class_spread` drops the upward tail.
   No row (dragon, human, un-raced) keeps `room_side` and `SPREAD` unchanged. Only the graph
   layout (the default) draws it; the classic engine's own size draw is unchanged.
3. **A raced door leaves its wall's middle by `DOOR_MIDDLE`** (task 1):
   `LayoutGenerator._race_door_across`, after `_straight_across` and `_bearing_across`, for
   two rooms of one body height facing across one axis. It keeps the middle with the race's
   chance, else draws one place for both ends (the hall runs straight) on the shared span,
   `corner_margin` plus half a corridor from each wall's end, clear of each middle by
   `DOOR_OFF_MIDDLE` (0.25 of the half wall). The chances are calibrated on the mesh measure,
   whose floor reads about 0.3 (openings that are no door of ours): goblin, gnoll, kobold and
   froglok 0.2, troll, ogre and lizardman 0.7, sarnak 1.0, giant 0. Un-raced and dragon: 1.0.
4. **The door draw is keyed on the two rooms, not the seed** (task 1): a blake2b hash of their
   ids and footprints, so a layout run by another generator (or a test's fresh one) draws the
   same doors for the same rooms.
5. **Task 1 also owns `generators/topology/embed.py` (`room_size`) and the tests it re-pinned
   or re-recorded** (task 1): the graph layout draws sizes there, not in `rule_planner.py`.
   Re-pinned, each old seed shown to lose its case: `test_rough_corridors` (2002 to 2001),
   `test_mapview_layers` (2958 to 2980, 2091 to 2105), `test_intrusion` (2001 to 2002; 2000's
   want and 2004's corridor ids), `test_edits_outdoor` (goblin 7 to 36, 3 to 5),
   `test_transition_rules` (2002's ids). Re-recorded: `test_layout_engine` temple_locks,
   `test_topology_levels` ogre, `test_material_names` gnoll temple and kobold tomb, and the ten
   raced room fixtures. New: `tests/test_size_mix_doors.py`.

6. **A raced zone's stair lands in a room that holds it** (task 1, the lead's item 1):
   `embed.stair_floor`, run by `GraphEngine.generate` after the Levels are known, lifts the
   upper room of every edge that changes Level to at least the race's medium side
   (`room_side` at the medium band). The mix's small rooms, packed round great halls, put the
   upper end of a stair link in a room too small to hold its run, so Job B's crossing pass
   split or swapped the link: ogre's mean Edge_Fidelity went 0.968 to 0.933 with the mix and
   is 0.960 with the floor (giant 0.967). Only stair rooms grow; the rest of the mix stands.
7. **A raced room under an envelope stops at the envelope's side cap** (task 1, the lead's
   item 2): `embed.cap_halls` caps every side at `ENVELOPE_SIDE_TOP` (22 H) when the engine
   lays out under an envelope, before it places. Job B capped the 26 H halls after placing, so
   outdoor giant 30 laid 10 layouts (8 allowed); capped first it lays 7, as before the step.
8. **A wall's diagonal cuts closer than `WALL_BAND_MIN` (0.25 u) fold into one vertex**
   (task 1, the lead's item 4): `MeshBuilder._edge_cut` gives a diagonal's cut on a wall's
   vertical line the vertex of another diagonal's cut there, and `_fan_cut` drops the folded
   triangle, so no 0.07 u sliver band reaches the UVs (`test_wall_uvs[dungeon_themed]` passes,
   its tolerance unchanged). A level edge's cut (a wall's foot or top) never folds: folding it
   lifted the wall off its floor (seed 1516796975's ledges).
9. **`test_a_refused_drop_leaves_no_return_mark` builds its case** (task 1, the lead's item 3):
   no seed from 3611 to 9011 lays a refused return under the mix (`_add_return` is asked as
   often as before; the drop pairs it is asked about all have fewer links than
   `INTRUSION_LINKS`), so the test raises the zone's `_drop_links` by one at seed 2001, which
   lays the return `[28]` on `corr_28`, and checks that no return mark is drawn.
10. **Task 1 widens its Owns** (the lead, 2026-12-10): `generators/geometry.py` (named by the
    lead) and `generators/layout_engine.py` (not named by the lead: `stair_floor` and
    `cap_halls` run there, where the engine knows the Levels and the envelope).
    `generators/transitions.py` was named but not needed. Re-recorded for these:
    `test_walls_mixed` built and `test_material_names` gnoll temple (the fold, at corr_1's and
    corr_4's sills), and the nine raced room fixtures (`stair_floor`'s larger stair rooms; the
    corpus 4.97 MB against `test_room_context`'s 5.0). Un-raced fixtures don't move.
11. **A raced zone has a second hall at `HALL_LEAD` of its great hall's floor** (task 5):
    `embed.second_hall`, run at the end of `crown_hall`. With no other room at the cap, a huge
    room, else a large one, else the biggest drawn, is drawn there, its long side the band's top
    (about Oggok's p90 room, 20.7 H). The rooms under the hall bunched at the large class's side,
    where stair and dais rooms are drawn too. Every raced zone, not only warrens: over seeds 0-19
    at each race's home theme no race's edge fidelity fell more than 0.008 and the two biggest
    rooms kept their kinds; sarnak and giant fortresses already had one and don't change. Owns
    widened to `generators/topology/embed.py` (the lead, 2026-12-23).
12. **A room's reached floor follows a drop down from its door** (task 5). `room_context._reached` goes down by any drop up to `layout.MAX_DROP` (the gate's `max_drop`) and up only by `STEP_UP`: with the second hall, war_city_troll's throne room is entered by a one-way drop and read as reached only on its ledge, so decor placed nothing there. A generator may not import the gate, so `test_room_context` holds both limits equal to its agent's. Owns widened to `generators/room_context.py` (the lead, 2026-12-23).

## Follow-ups

- [P-5-299](../../OPEN.md#p-5-299): Stock's great halls run past the room band: Oggok's is about 50 H, ours stop at 26 H
  (`ROOM_SIDE_LIMIT`), so troll, ogre and lizardman sit near a mix of 3 to 5 against stock's
  15 to 19. Widening the band pushes the layout (step 393's hall lengths).
- [P-5-301](../../OPEN.md#p-5-301): Whole-tile floors round a small race's smallest rooms up (kobold at least 11.2 H), which
  flattens its mix.
- [P-5-302](../../OPEN.md#p-5-302): "A great hall placed first" (S-401-Req-1) is not done: the hall is drawn at the band's top
  wherever the topology puts its huge node.
- [P-5-303](../../OPEN.md#p-5-303): District rooms take their own race's mix; a mixed zone's districts aren't weighed against
  each other.
- [P-5-304](../../OPEN.md#p-5-304): The mesh door measure reads about 0.3 centred at its floor (openings that are no door of
  ours), so the giant's 0.17 can't be read even with every door off the middle.
- [P-5-305](../../OPEN.md#p-5-305): Humans have no `SIZE_MIX` or `DOOR_MIDDLE` row: they wait for a human builder race (step
  397 decision 3).
- [P-2-129](../../../P-2-traversable/OPEN.md#p-2-129): "No floor through the frame" gate rejects (one attempt; the pipeline retries): a room's
  outline vertices are rounded to `PLACES` and a Transition's to 3 decimals while the
  corridor's end floor is cut at the exact wall plane, so a gap of about 3e-4 u opens where
  the gate samples (ogre 9 corr_8: room floor edge -274.87399, corridor -274.87433). Seen on
  seven of 200 home-theme draws at seeds 1-20 (four before this step). The cause is the
  outline's rounding: rounding the corridor's cut plane to match broke the exact-plane floor
  joins (about 50 tests), so the fix belongs in `generators/outline.py` (step 402's), handed to
  the lead.
- [P-5-306](../../OPEN.md#p-5-306): A rough mouth's head can leave its wall steeper than S-392-Req-1's 60 degrees, before this
  step and after (seed 2002 room_7 corr_11 68 degrees before; 2000 room_4 corr_6 67 and 2008
  room_8 corr_10 83 after).
- [P-9-88](../../../P-9-engineering/OPEN.md#p-9-88): The room corpus is 4.97 MB against `test_room_context`'s 5.0 (4.76 before this step): the
  mix's great halls hold more contexts. The next step that grows a raced fixture will cross it.
- [P-5-406](../../OPEN.md#p-5-406): A raced zone's second hall is only a little bigger than the rooms after it (ogre warren seed 1: 1.24 times the next room), where the great hall's own rule would ask for 1.56 (1 / `HALL_LEAD`). The 401.1 look passed with it on 2026-12-23; parked (low value). The approach is in the dropped [task 6](cards/06-second-hall.md).
- [P-5-300](../../OPEN.md#p-5-300): after the stair-room fix (the upper room of a Level change drawn medium, `embed.stair_floor`), lizardman's built-mesh mix is 2.14 against 3.76 on master and giant's 2.44 against 3.26 (lead, at merge).

## Notes

- Task 5's second hall builds the equiv corpus's `dungeon_junction` case (goblin cave, seed 963)
  without its crossing: the walk gate now passes it, so the case no longer records a refusal. Its
  plan or seed in `scripts/equiv.py` is the corpus's owner's to re-pin.
  Built with the second hall switched off, the same code reproduces the old refusal (`corr_1: gap`); the gate's code (`analyzer/`, `generators/pipeline.py`) is unchanged on the branch.
