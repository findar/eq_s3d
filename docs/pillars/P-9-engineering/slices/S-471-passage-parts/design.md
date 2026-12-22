# Design — S-471 Passage parts

How [phase 5's step 4](../../../../REARCHITECTURE.md#phase-5-split-meshbuilder) fits today's code. Read with [`requirements.md`](requirements.md).

## Where the plan and the code differ

Read from master `dc9b6d4c` (2026-12-22, the merge of [step 470](../S-470-build-context/tasks.md)'s branch). Line numbers below are that commit's: "geo" is [`generators/geometry.py`](../../../../../generators/geometry.py), the family modules under [`generators/mesh/`](../../../../../generators/mesh) by name. The cards are written to the code.

| The plan says | The code today | So the cards |
|---|---|---|
| A body plus modifiers; per leg the modifiers are rough, winding and a Seam | Rough and winding are not laid over a body: each is a leg of its own, chosen in place of the straight leg. `_add_leg` builds a rough leg whenever `rough > 0` (or a square leg has a mouth to splay) and then lays no steps (geo 1363 to 1369); a winding leg is chosen per leg (`winds`) or for the whole route (`path`), and returns False to fall back to the straight leg. Only a Seam (and a junction's cut) splits a leg and hands its parts back to the leg's dispatch | rough and winding are bodies, each its own module; the Seam and the junction are the per-leg modifiers. A rough stepped corridor stays a rough ramp, as today |
| Each modifier is a module with one build function | A modifier acts at more than one moment of a corridor. A mouth is worked out before the route (`_corridor_mouths`, a field of `passage`), read per leg (`_leg_mouthed`), splayed inside the rough and winding legs, closed after the route where it didn't splay, and widens the door trim (`_flared_door`). A frame or breach gives the rough leg its jamb line before the route and is built after the passes; a breach's wall is broken after every corridor (`add_breach_break`) | one module per part, with one function per moment it acts, each named in the check's table; the funnel calls them where today's code acts |
| Modifiers stack on a body | A mouth's splay and a frame's or breach's jamb line are code inside the rough leg (its knots, `_add_rough_leg` 307 to 352) and the winding leg (sections, 504 to 616); each body holds its own flat run-out to its doors (`_add_straight_leg` 241 to 252, `_add_rough_leg` 288 to 299, `_add_winding_leg` 508 to 567) | they move with their body. Taking them out needs an interface between a body and its modifiers (which knots, which sections): a rewrite, not this step |
| `_emit_route` keeps the order, the carry-leg rule, the bend squares and the door run-outs | `_emit_route` itself reads a door only for a Seam's slope share (geo 1316); the run-outs are the bodies'. It also holds a planned stair's layout call (1285 to 1299), a Seam's two splits (1255 to 1269, 1309 to 1323) and the bend squares' loop (1333 to 1339) | the Seam's and the stair's code leave it for their modules; it keeps the order, the carry leg (`_waypoint_zs`), the looks (`look`) and the bend squares' loop, whose mesh goes to `bends.py` |
| A drop's sill is a per-end modifier | The wall under a drop's door is built by the room (`rooms._add_room_shell` 1286, `rooms.add_outline_room` 1411); no passage code makes it | it stays with the room |
| Each part "takes the context", as `ladders.py` and `shafts.py` do | `ladders.build_leg`, `ladders.build_well` and `shafts.build_shaft` take the builder and a plan; the builder carries `mb.ctx` (`build_shaft` reads `mb.ctx.fall_of`). A part that reads a corridor's values takes `passage` (step 470) | each part takes the builder first, as `mb`, and `passage` where it reads one; no new context object, no new field on `PassageContext` |
| Hooks per kind | The dispatch is an ordered chain of conditions on the carry leg, the bridge's leg, the Seam's leg and the leg's look; its order is the bytes | no registry and no shared signature: adding a body is a module and one branch in `_emit_route` or `_add_leg` |
| The water column and the ladder are bodies like the rest | They are modules already: `shafts.build_shaft` and `ladders.build_well` are called by `_add_planned_stair` (stairs 151 to 159), `ladders.build_leg` by `_emit_route` (geo 1280 to 1284). The planned stair's own pieces (flights, lanes, spiral in `mesh/stairs.py`, the pit ramp in `mesh/pits.py`) are called the same way | they stay. `stair.py` holds the planned stair's entry and what picks its shape; `ladder.py` the ladder's site, worked out for the funnel |
| [Step 470](../S-470-build-context/design.md#the-context) left to this step whether the funnel's arguments (route, Seam, bridge plan, shaft, ladder, winds, path) join `PassageContext` | Three of them register materials as they are worked out (`_seam`, `_shaft_water`, and the bridge's via `_bridged_wall`, already a field), in the argument order of the `_emit_route(...)` call | they stay arguments: the call keeps its order and `PassageContext` keeps its six fields |

## The trace

### The call order

What one corridor runs, in order (`add_corridor`, geo 1009 to 1103). A step marked "materials" registers a material (`material_id`); "rewrites" changes polygons the corridor added (from `start`); "appends" adds faces.

1. Its floor, wall and ceiling materials (materials). Its route (`corridor_route`).
2. `start = len(self.polygons)`. The frame's or breach's jamb line, `opening` (1051 to 1056).
3. The doors' planes, `doors` (`_door_planes`, `shapes.doors`).
4. The `PassageContext`: `opening`, `doors`, `_corridor_mouths` (materials: each room's wall), a new set, `_bridged_wall` (materials), `_junction_cuts`.
5. `_emit_route(...)`'s arguments, left to right: `_room_rects`, `bridge_layout`, `_seam` (materials), `winding_legs`, `built_line`, `angled`, `_shaft_water` (materials), `pit`, `_ladder_leg`.
6. `_emit_route` (appends):
   1. a whole route built as one winding strip (`path`, 1251 to 1254), returning if built;
   2. a route with a Seam on its `path` (1255 to 1269): cut there and each part built as a winding strip, returning if built;
   3. the heights and the carry leg (`_waypoint_zs`), the Seam's leg (`_seam_leg`), the looks (`look`);
   4. each leg `k` in order: a ladder on the carry leg (`ladders.build_leg`); a planned stair on the carry leg (`_layout_stair`, then `_add_planned_stair`; a stair that doesn't fit falls through); the leg's ends (`_leg_ends`, None skips a short leg); a Bridge's leg (`_add_bridge_leg`); the Seam's leg, split in two `_add_leg`s; a winding leg (`winds`, falling through if it won't fold); else `_add_leg`;
   5. each bend square, in waypoint order: its floor and roof (`_add_corner_fill`), then its walls (`_add_corner_walls`).
7. `_add_leg` (1341 to 1372): a leg crossing a junction's square is built either side of it (two `_add_leg`s); else a rough leg (`rough > 0`, or a square leg with a mouth, `_leg_mouthed`); else a straight leg.
8. After the route: each mouth that didn't splay is closed (`_close_mouth`, appends); the splayed raced doors (`_flared_door`); `_trim_door_ends` (rewrites); `_wrap_reveals` (rewrites, appends vertices); `_lay_corridor_grid` (rewrites UVs); `_lay_door_sills` (materials, rewrites); `_add_corridor_flood` (materials, appends); `_cover_hall` (rewrites); for a Transition with a material, `_trim_breach_head` (rewrites) and `_add_opening` (materials, appends; a `Random` it draws from and hands to `_add_breach_rim`, which draws more and stores a second one in `mb.ctx.breach_rims`); each junction whose later passage this is, `add_junction` (materials, appends).

`build_mesh` (geo 1989) then runs, after every room and corridor: `add_breach_break` per corridor (draws the stored `Random`), `add_hidden_wall` per hidden corridor (materials), `add_end_wall` per entryway (materials). The closed mouths' faces are added before the trims, so they are trimmed and wrapped with the rest.

### The parts

Where each part lives, what it reads and who calls it. `passage.<f>` is a field of the corridor's `PassageContext`; `mb.ctx.<f>` the build's.

| Part | Role in the code | Lives now | Reads | Called from |
|---|---|---|---|---|
| Straight leg, ramped or stepped | body | `corridors._add_straight_leg` 211, `_add_ramp_corridor` 736, `_add_stepped_corridor` 759, `_seg_quad` 694 | `passage.doors` (through `_door_runout`) | `_add_leg`, `_add_planned_stair` (dug ramp, cramped), `_add_bridge_leg`, the outdoor dungeon's throat |
| Rough leg | body | `corridors._add_rough_leg` 264, `_two_anchor_runs` 25 | `passage.doors`, `.opening`, `.mouths`, adds to `.mouths_done`; a `Random` per leg | `_add_leg`; two tests on a fresh builder |
| Winding leg or route | body | `corridors._add_winding_leg` 433 | `passage.doors` (through `_door_at`, and directly), `.mouths`, adds to `.mouths_done`; a `Random` per line | `_emit_route` (5 calls); two tests |
| Planned stair | body | `stairs._add_planned_stair` 144; its layout call inline in `_emit_route` 1285 to 1299; `_shaft_water` geo 1133 | `mb.ctx.well_rec`, `.well_last`, `.well_measure`; `mb.ctx.fall_of` (written); `geometry.well_pick` (patched by tests) | `_emit_route`; `shapes.flights.well_gaps` and `scripts/well_drop_survey.py` on a builder of their own |
| Its pieces: flights, lanes, spiral; pit ramp; water column; ladder well | the stair's | `mesh/stairs.py`, `mesh/pits.py`, `shafts.py`, `ladders.py` | `mb.ctx` | `_add_planned_stair` |
| Ladder leg | body | `ladders.build_leg`; its site `_ladder_leg` geo 1153 | — | `_emit_route` 1280 to 1284 |
| Bridge leg | body | `bridges._add_bridge_leg` 36, `_add_bridge_span` 63, `_facing_quad` 14; `_bridged_wall` geo 1166 | `passage.shaft_wall` | `_emit_route` |
| Bend squares | the route's | `corridors._add_corner_fill` 678, `_add_corner_walls` 135, `_add_bend_wall` 194 | — | `_emit_route`; `_add_bend_wall` also by `stairs._stair_riser` |
| Seam | modifier per leg | `_seam` geo 1176; its two splits inline in `_emit_route` | `passage.doors` (the slope share) | `add_corridor` (an argument), `_emit_route` |
| Junction | modifier between passages | `corridors._junctions` 79, `_junction_cuts` 88, `add_junction` 106; the leg's split inline in `_add_leg` 1348 to 1362 | `mb.ctx.mouth_cache`; `passage.cuts` | `add_corridor`, `_add_leg` |
| Mouth | modifier per end | `openings._corridor_mouths` 427, `_room_mouths` 396, `_room_flares` 418, `_flared_door` 405, `_close_mouth` 355; `_leg_mouthed` geo 1374; the close loop and the flared doors inline in `add_corridor` 1082 to 1090 | `mb.ctx.mouth_cache`, `mb.ctx.plane_runs`; `passage.mouths`, `.mouths_done` | `add_corridor`, `_add_leg`; the rooms read `_room_mouths` and `_room_flares` too |
| Door ends | modifier per end | `openings._door_runout` 451, `_door_at` 460, `_trim_door_ends` 468, `_trim_at_door` 502 | `passage.doors`; the local `doors` | the three legs, `_leg_mouthed`, `add_corridor`, `_trim_breach_head` |
| Reveal | modifier per end | `openings._wrap_reveals` 219 | `mb.ctx.reveals` | `add_corridor` |
| Frame or breach | modifier per end | `openings._add_opening` 538, `_trim_breach_head` 316, `_add_breach_rim` 587, `add_breach_break` 635, `_wall_beside` 679, `_break_wall` 705, `_put_tri` 778, `_add_broken_piece` 801, `_add_breach_spill` 840 and their helpers 26 to 157; the jamb line inline in `add_corridor` 1051 to 1056 | `mb.ctx.breach_rims` | `add_corridor`, `build_mesh` |
| Hidden wall | modifier per end | `openings.add_hidden_wall` 160 | — | `build_mesh` |
| End wall | modifier per end | `corridors.add_end_wall` 53 | — | `build_mesh` |
| Floor grid, sills, cover; flood | other families' passes | `floors._lay_corridor_grid`, `_lay_door_sills`, `_cover_hall`; `liquids._add_corridor_flood` | `mb.ctx` memos | `add_corridor` |

Nothing outside `geometry.py`, `generators/mesh/` and the two check scripts imports a name from `mesh/corridors.py` or `mesh/openings.py`; everything else reaches these parts through the builder (`mb.<name>`).

## The layout

A new package, `generators/mesh/passage/`, one module per part:

| Module | Part (role) | Moves in (from) | Made from the funnel's inline code | What the funnel calls | Task |
|---|---|---|---|---|---|
| `route.py` | the funnel | `add_corridor`, `_emit_route`, `_add_leg` (geo) | — | — | 13 |
| `straight.py` | straight leg, ramped or stepped (body) | `_add_straight_leg`, `_seg_quad`, `_add_ramp_corridor`, `_add_stepped_corridor` (corridors 211 to 261, 694 to 822) | — | `_add_straight_leg` | 3 |
| `rough.py` | rough leg (body) | `_add_rough_leg`, `_two_anchor_runs` (corridors 25 to 50, 264 to 430) | — | `_add_rough_leg` | 6 |
| `winding.py` | winding leg or route (body) | `_add_winding_leg` (corridors 433 to 675) | — | `_add_winding_leg` | 9 |
| `stair.py` | planned stair (body) | `_add_planned_stair` (stairs 144 to 296), `_shaft_water` (geo 1133 to 1151) | `build_stair` (geo 1285 to 1299) | `_shaft_water` (an argument), `build_stair` | 8 |
| `ladder.py` | ladder leg (body; its mesh stays in `ladders.py`) | `_ladder_leg` (geo 1153 to 1164) | — | `_ladder_leg` (an argument) | 8 |
| `bridge.py` | Bridge leg (body) | `_add_bridge_leg`, `_add_bridge_span`, `_facing_quad` (bridges 14 to 125), `_bridged_wall` (geo 1166 to 1174) | — | `_bridged_wall` (a field), `_add_bridge_leg` | 11 |
| `bends.py` | bend squares (the route's) | `_add_corner_fill`, `_add_corner_walls`, `_add_bend_wall` (corridors 678 to 691, 135 to 208) | — | `_add_corner_fill`, `_add_corner_walls` | 12 |
| `seam.py` | Seam (per leg) | `_seam` (geo 1176 to 1185) | `seam_route` (geo 1255 to 1269), `split_at_seam` (geo 1309 to 1323) | `_seam` (an argument), both | 4 |
| `junction.py` | junction (between passages) | `_junctions`, `_junction_cuts`, `add_junction` (corridors 79 to 132) | `split_at_junction` (geo 1348 to 1362) | `_junction_cuts` (a field), `split_at_junction`, `_junctions`, `add_junction` | 4 |
| `mouth.py` | mouth (per end) | `_corridor_mouths`, `_room_mouths`, `_room_flares`, `_flared_door`, `_close_mouth` (openings 355 to 448), `_leg_mouthed` (geo 1374 to 1387) | `close_mouths` (geo 1082 to 1086), `flared_mouths` (geo 1087 to 1090) | `_corridor_mouths` (a field), `_leg_mouthed`, both | 5 |
| `door_ends.py` | the doors' planes (per end) | `_door_runout`, `_door_at`, `_trim_door_ends`, `_trim_at_door` (openings 451 to 535) | — | `_trim_door_ends` | 7 |
| `reveal.py` | a framed door's reveal (per end) | `_wrap_reveals` (openings 219 to 313) | — | `_wrap_reveals` | 7 |
| `opening.py` | frame or breach (per end) | `_add_opening`, `_trim_breach_head`, `_add_breach_rim`, `add_breach_break`, `_wall_beside`, `_break_wall`, `_put_tri`, `_add_broken_piece`, `_add_breach_spill`, and the helpers `_ring_triangles`, `_det3`, `_clip_half`, `_tri_normal`, `_RimStrip`, `_unit`, `_cross`, `_dot` (openings 26 to 157, 316 to 352, 538 to 899) | `opening_jambs` (geo 1051 to 1056) | `opening_jambs`, `_trim_breach_head`, `_add_opening`; `build_mesh` calls `add_breach_break` | 10 |
| `hidden.py` | hidden wall (per end) | `add_hidden_wall` (openings 160 to 216) | — | `build_mesh` calls it | 10 |
| `end_wall.py` | the entryway's dead end (per end) | `add_end_wall` (corridors 53 to 76) | — | `build_mesh` calls it | 12 |

`mesh/corridors.py` and `mesh/openings.py` are then empty and go (task 14). `mesh/bridges.py` keeps the rails (`_well_rail`, which `pits._well_walls` calls, and its three helpers), `mesh/stairs.py` the stair's pieces.

**Why there.** The part map ([`scripts/parts.toml`](../../../../../scripts/parts.toml)) puts the builder's mesh code in the `generators` part (`generators.mesh*`), and the planners that layout and the gate share in `shapes`. These parts read the builder, `mb.ctx` and `passage` and nothing outside the builder calls them, so they are `generators`, beside the families [step 467](../S-467-mesh-families/tasks.md) made and the context [step 470](../S-470-build-context/tasks.md) made (`generators/mesh/context.py`). Each new module is one line in the `generators` part; none is a new edge in the known list. Not `generators/passages/`: [`generators/shapes/passages.py`](../../../../../generators/shapes/passages.py) already names the passage classifier, and two `passages` would read as one thing (`shapes.passages` says what a passage is, `mesh.passage` builds it). One flat package, no `bodies/` and `modifiers/` folders: the plan's modifiers rough and winding are bodies in the code, so a folder would misfile them; the role is a column of the check's table and the first line of each module's docstring. One level deeper than the families, its in-body imports take three dots (`from ...geometry import X`).

**The module style** is step 467's ([its module style](../S-467-mesh-families/design.md#the-module-style)), with step 470's one exception: each function takes the builder first as `mb`; a module imports at load only the standard library, `typing` and `..context` (`NO_PASSAGE`; `route.py` also `PassageContext` and its siblings in the package); it reads `generators.geometry`'s names inside its bodies, when they run, so a test's patch on `geometry` still reaches it; and it calls the builder's other methods through `mb.`, so a test's patch on the class still reaches it. Every moved line is otherwise as it was: `self.` becomes `mb.`, a relative import gains a dot, continuation lines are re-aligned to their brackets. The two over-long lines in the funnel (geo 1056, the jamb line's `if`, and 1316, the Seam's slope share) move as they stand.

### The new functions

Seven functions are made from code that sits inline in the funnel today, each a move of those lines with their inputs as parameters, returning what the funnel needs to keep its control flow:

```python
# seam.py
def seam_route(mb, path, seam, from_z, to_z, hw, height, rough, floor_mat, wall_mat,
               ceiling_mat, angled, passage=None) -> bool:
    """geo 1256 to 1269: True when built (the funnel returns), False to build the legs."""
def split_at_seam(mb, seam, ends, z0, z1, along_x, hw, height, steps, rough,
                  floor_mat, wall_mat, ceiling_mat, passage=None) -> None:
    """geo 1310 to 1322: the Seam's leg as two _add_legs, the first in the route's own look."""
# junction.py
def split_at_junction(mb, x0, y0, z0, x1, y1, z1, along_x, hw, height, steps, rough,
                      floor_mat, wall_mat, ceiling_mat, passage=None) -> bool:
    """geo 1348 to 1362: True when the leg crossed a junction's square and was built
    either side of it (the funnel returns)."""
# stair.py
def build_stair(mb, waypoints, axes, carry, from_z, to_z, hw, height, avoid, shaft, pit,
                floor_mat, wall_mat, ceiling_mat, passage=None) -> bool:
    """geo 1288 to 1299: True when the stair fits and was built (the funnel goes to the next
    leg); False builds the carry leg as a plain leg, as today when _layout_stair gives None."""
# mouth.py
def close_mouths(mb, passage=None) -> None:
    """geo 1084 to 1086: each mouth that didn't splay, closed on the room's wall plane."""
def flared_mouths(mb, cor, spec, passage=None) -> dict:
    """geo 1089 to 1090: the splayed raced doors, for _trim_door_ends."""
# opening.py
def opening_jambs(cor):
    """geo 1053 and 1055 to 1056: the frame's or breach's jamb line, passage.opening, or None."""
```

They get no alias on `MeshBuilder`: nothing outside the funnel calls them. The readers of a `passage` field (`split_at_seam`, `split_at_junction`, `close_mouths`, `flared_mouths`) start `if passage is None: passage = NO_PASSAGE`; the pass-through ones (`seam_route`, `build_stair`) hand it on as given ([step 470 decision](../S-470-build-context/archive.md#decisions), task 5). `build_stair` reads `_layout_stair` and `well_pick` from `generators.geometry` inside its body (`geometry.well_pick` is what the tests patch).

### The funnel after the step

`generators/mesh/passage/route.py`, in outline (`...` is today's code unchanged):

```python
def add_corridor(mb, cor, spec):
    floor_mat = mb.material_id(...); wall_mat = ...; ceiling_mat = ...
    ...route...
    start = len(mb.polygons)
    opening = opening_jambs(cor)
    doors = mb._door_planes(cor, spec)
    passage = PassageContext(opening=opening, doors=doors, mouths=mb._corridor_mouths(cor, spec),
                             mouths_done=set(), shaft_wall=mb._bridged_wall(cor, spec),
                             cuts=mb._junction_cuts(cor, spec))
    mb._emit_route(...the same arguments, in the same order...)
    close_mouths(mb, passage=passage)
    flared = flared_mouths(mb, cor, spec, passage=passage)
    mb._trim_door_ends(doors, start, flared)
    ...the passes, then the junctions, as today...

def _emit_route(mb, waypoints, axes, carry, ..., passage=None):
    if passage is None:
        passage = NO_PASSAGE
    if path and steps == 0 and ... and mb._add_winding_leg(path, ..., flat_ends=True, passage=passage):
        return
    if path and steps == 0 and bridge is None and seam is not None and \
            seam_route(mb, path, seam, from_z, to_z, hw, height, rough, floor_mat, wall_mat,
                       ceiling_mat, angled, passage=passage):
        return
    zs, carry = mb._waypoint_zs(...); seam_leg = ...; def look(k): ...
    for k in range(len(waypoints) - 1):
        if ladder is not None and k == carry: ...ladders.build_leg..., continue
        if (steps < 0 and k == carry and abs(zs[k + 1] - zs[k]) > 0.01
                and build_stair(mb, waypoints, axes, carry, from_z, to_z, hw, height, avoid,
                                shaft, pit, floor_mat, wall_mat, ceiling_mat, passage=passage)):
            continue
        ends = mb._leg_ends(...); ...
        if bridge is not None and k == bridge.leg: mb._add_bridge_leg(...), continue
        leg_steps = ...
        if k == seam_leg:
            split_at_seam(mb, seam, ends, zs[k], zs[k + 1], axes[k], hw, height, leg_steps, rough,
                          floor_mat, wall_mat, ceiling_mat, passage=passage)
            continue
        ...the winding leg, then mb._add_leg, as today...
    ...the bend squares' loop, as today...

def _add_leg(mb, x0, ..., passage=None):
    if passage is None:
        passage = NO_PASSAGE
    if split_at_junction(mb, x0, y0, z0, x1, y1, z1, along_x, hw, height, steps, rough,
                         floor_mat, wall_mat, ceiling_mat, passage=passage):
        return
    ...the rough or straight leg, as today...
```

## How the old names keep working

- **Every `MeshBuilder` member keeps its name** for the whole step and after it, now an alias of its module's function, as step 467 left the families: `_add_straight_leg = _part_straight._add_straight_leg`, `_ladder_leg = staticmethod(_part_ladder._ladder_leg)`. A move task re-points its own alias lines; none goes. So `well_gaps`, the survey, the outdoor dungeon's throat, `measure_corridors.py` and the tests that call a leg or `add_corridor` on a builder see no change ([rule 6](../../../../REARCHITECTURE.md#rules-for-the-whole-plan)).
- **`geometry.py` imports each new module on its own line** (task 1), `from .mesh.passage import <module> as _part_<module>  # noqa: F401`, after the `from .mesh.context import ...` line. The `_part_` prefix: `_seam` is a method, and `_doors`, `_stairs`, `_bridges`, `_pits` and `_routes` already name modules there.
- **`geometry.py` keeps every top-level import.** The moved code reads `geometry`'s names in its bodies (`corridor_route`, `split_path`, `strip_corners`, `_layout_stair`, `well_pick`, `NO_PASSAGE`, `PassageContext` and the rest), so a name only the funnel used is now read through `geometry`: its import stays, with `# noqa: F401` if ruff asks ([step 467 decision](../S-467-mesh-families/archive.md#decisions), task 8). No top-level function of `geometry.py` moves in this step.
- **The names inside `mesh/corridors.py` and `mesh/openings.py`** move with their code. Nothing outside `geometry.py` and the check scripts imports them, so neither module re-exports what left; both go, empty, in task 14.
- **The tests' patches** keep reaching the code ([`LESSONS.md`](../../../../LESSONS.md), "A move out of `geometry` stops a test's patch reaching the moved code"): the patches on the class (`add_corridor`, `add_room`, `_add_breach_rim`, `_add_breach_spill`, `_lay_door_sills`, `_covers_of`) because the moved code calls them as `mb.<name>`; the patches on `geometry.well_pick` (five in `tests/test_stair_geometry.py` and `tests/test_well_drop_survey.py`, and the survey's `_PATCHED`) because `build_stair` reads `well_pick` from `generators.geometry` inside its body, as `_emit_route` reads geometry's global today. No test or script patches another name the moved code reads.

## What can change the bytes

Each way a move could change a build, and what guards it:

1. **Material order.** Materials are numbered as they are registered. `add_corridor` registers its own three, then the mouths' walls and the Bridge's room's wall while the `PassageContext` is made, then the Seam's three and the water column's two in the `_emit_route(...)` call's arguments, then each part and pass as it runs (the list in [the call order](#the-call-order)). Guard: `add_corridor` keeps every call it makes, in the same order, with the context's fields and the call's keyword arguments in today's order; `opening_jambs` registers nothing and sits where the jamb line was. A moved call renumbers every material after it.
2. **Emission order and the fall-throughs.** The polygon list is the build. The legs go in waypoint order; in each, the branches go in today's order; the bend squares follow all legs. Three branches fall through when their part can't be built: a winding leg that would fold (`_add_winding_leg` returns False), a planned stair that doesn't fit (`_layout_stair` gives None), and a Seam on a path that can't be cut (`seam_route`'s False). Guard: each made function returns exactly when today's code returns or continues, and the funnel tests it where today's code tested it. `build_stair` returning None (falsy) for a built stair, or True for a stair that didn't fit, changes every build with a stair.
3. **Random draws.** The rough and winding legs each seed a `Random` from their own ends; a breach's `Random` is made in `_add_opening`, drawn from there and handed to `_add_breach_rim`, which stores a second for `add_breach_break`. Guard: no draw moves between functions; `_add_opening`, `_add_breach_rim` and `add_breach_break` move together, in task 10. No part uses the module-level `random` functions.
4. **The passes after the route rewrite what it added.** `_trim_door_ends`, `_wrap_reveals`, `_lay_corridor_grid`, `_lay_door_sills`, `_cover_hall` and `_trim_breach_head` change the polygons from `start` on, so the faces each part adds before them are cut, re-textured or wrapped with the rest: the closed mouths most of all. Guard: `start` is taken where it is; `close_mouths` sits where the loop was, before `flared_mouths` and the trims; the passes keep their order; `add_junction` stays after them, and `build_mesh`'s three after-all loops stay after every corridor.
5. **Dictionary order.** `close_mouths` and `flared_mouths` walk `passage.mouths` in the order `_corridor_mouths` filled it (the from end, then the to end). Guard: they iterate the same mapping, unchanged.
6. **A missed hop.** A made function that reads a corridor's values, or calls one that does, and isn't passed `passage`, sees `NO_PASSAGE`: a Seam's slope share on no doors, a leg crossing a junction left whole, a mouth left open. Only the builds that reach it change. Guard: the four readers and two pass-throughs are in `scripts/check_context.py`'s table from task 2, so its call rule names any call that drops `passage`.
7. **Patches that stop reaching.** A moved function that imports a `geometry` name at its module's top, or calls a sibling directly instead of through `mb.`, changes no build but leaves a test testing the default ([`LESSONS.md`](../../../../LESSONS.md)). Guard: the module style; the fresh check proves each patch still reaches (a spy, or the test failing without it).
8. **Statics and defaults.** `_ladder_leg` and `_door_planes` are static on the class; a moved function's defaults (`runout=True`, `flat_runout=True`, `flat_ends=False`, `zs=None`, `passage=None`) are read when its `def` runs. Guard: the alias keeps `staticmethod` where it had it; defaults move as they are.
9. **Code no build in the corpus reaches.** The corpus proves only what its builds run. Guard: task 2 counts, over the fast list, the builds that reach each part's entry (with a live value where it has one); a part no build reaches is proven by its card's tests on a fresh builder and the fresh check's AST comparison, and the archive names it.
10. **Floating point.** A moved expression gives the same bits only if its operations are the same and in the same order. Guard: the lines move as they are; a made function takes the values the inline code used (`zs[k]`, `zs[k + 1]`, `axes[k]`), not values worked out again.

## The check

Task 2 adds `scripts/check_passage.py`, which holds [the layout](#the-layout)'s table: each part, its module, its role, the functions that move into it, the functions made from the funnel's code, and the funnel's three functions.

- `python scripts/check_passage.py <part>` exits 0 when each of the part's functions has one top-level `def`, in `generators/mesh/passage/<module>.py`, and none of that name is left in `geometry.py` (at module level or in `MeshBuilder`'s body) or in another module under `generators/mesh/`; and when every `MeshBuilder` attribute of that name is that module's function (a `staticmethod` unwrapped; imported and compared, as `check_mesh.py` does).
- `python scripts/check_passage.py route` checks also **the funnel rule**, on `add_corridor`, `_emit_route` and `_add_leg` wherever they are defined (on `MeshBuilder` before task 13): every call names a function in the check's list of what the funnel may call (the parts' functions in the table's last column, the planners `corridor_route`, `_room_rects`, `bridge_layout`, `winding_legs`, `tunnel_for`, `built_line`, `angled`, `_door_planes`, `_waypoint_zs`, `_seam_leg`, `_leg_ends`, `_bend_square`, `ladders.build_leg`, the floors' and liquids' passes, `material_id`, `PassageContext`, the built-ins `len`, `list`, `set`, `range`, `abs`, `bool`, `getattr`, or a function defined inside it, such as `look`); no attribute `vertices`, `add_quad`, `_add_face` or `_uv_scale` is read, nor `polygons` but as `len(mb.polygons)`; and no field of `passage` is read. Today it names the inline code the step moves.
- `python scripts/check_passage.py` with no part checks every part, the funnel rule, and also: `mesh/corridors.py` and `mesh/openings.py` are gone; each module in the package imports at load only the standard library, `typing`, `..context` and (`route.py`) its siblings; `MeshBuilder`'s body defines only the store's eight methods (`__init__`, `material_id`, `add_quad`, `_add_face`, `_faces_up`, `_edge_cut`, `_close_cuts`, `to_ter`). Exit 0 is the step's own "done".
- Exits 1 and names what fails; 2 for a part it doesn't know, as `check_mesh.py` and `check_context.py` do. The AST reads come first; the repo is imported only for the alias comparison, so a broken import shows as one line.

Task 2 also changes the two checks the step's moves would otherwise break, so no later task edits them:

- [`scripts/check_mesh.py`](../../../../../scripts/check_mesh.py): the names this step moves leave its `FAMILIES` (the `corridors` and `openings` families whole, three of `bridges`, `_add_planned_stair` from `stairs`) and the funnel leaves `STAYS`, for a `TO_PASSAGE` tuple like `TO_SHAPES`; it prints "moved to passage: n of N (python scripts/check_passage.py)". `STAYS` is then the store's eight.
- [`scripts/check_context.py`](../../../../../scripts/check_context.py): it finds a funnel function on `MeshBuilder` or, failing that, as the one top-level `def` of that name under `generators/mesh/` (any depth), so the module column of `PASSAGE_FUNCS` stops binding where a function lives. It gains the six made functions (`seam_route`, `split_at_seam`, `split_at_junction`, `build_stair`, `close_mouths`, `flared_mouths`) as planned rows: one not made yet is listed as such and fails nothing; once made, it must take `passage=None`, and every call to it from the funnel must pass `passage=`. `check_passage.py` with no part fails while any is unmade.

## The move order

Each line is one `Move:` commit, with `python scripts/equiv.py check --fast` before it:

- **Task 1**: the package (`__init__.py` and its 16 modules, each a docstring and its top imports), its 17 lines in the part map, and `geometry.py`'s 16 import lines.
- **Task 2**: `scripts/check_passage.py`; the `check_mesh.py` and `check_context.py` changes. (No code moves; still a `Move:`, as it changes no build.) The reach count goes in its commit message.
- **Task 3** (straight): the four functions to `straight.py`, their four aliases re-pointed.
- **Task 4** (splits): (a) `_seam` to `seam.py`, `_junctions`, `_junction_cuts`, `add_junction` to `junction.py`, aliases re-pointed; (b) `seam_route`, `split_at_seam` and `split_at_junction` made, the funnel calling them.
- **Task 5** (mouth): (a) the five `openings` functions and `_leg_mouthed` to `mouth.py`; (b) `close_mouths` and `flared_mouths` made, `add_corridor` calling them.
- **Task 6** (rough): `_add_rough_leg` and `_two_anchor_runs` to `rough.py`.
- **Task 7** (door ends, reveal): the four door-end functions to `door_ends.py`; `_wrap_reveals` to `reveal.py`. One commit or two.
- **Task 8** (stair, ladder): (a) `_add_planned_stair` and `_shaft_water` to `stair.py`, `_ladder_leg` to `ladder.py`; (b) `build_stair` made, `_emit_route` calling it.
- **Task 9** (winding): `_add_winding_leg` to `winding.py`.
- **Task 10** (frame or breach, hidden): (a) the breach and frame code with its helpers to `opening.py`; (b) `add_hidden_wall` to `hidden.py`; (c) `opening_jambs` made, `add_corridor` calling it.
- **Task 11** (Bridge): the three `bridges` functions and `_bridged_wall` to `bridge.py`.
- **Task 12** (bends, end wall): the three bend functions to `bends.py`; `add_end_wall` to `end_wall.py`.
- **Task 13** (the funnel): `add_corridor`, `_emit_route` and `_add_leg` to `route.py`, their aliases on `MeshBuilder`; the made functions now called as siblings.
- **Task 14** (rule 4): `mesh/corridors.py` and `mesh/openings.py` deleted, with their import lines in `geometry.py` and their lines in the part map.

A move that can't keep the bytes is split once into smaller `Move:` commits (one function each) to find the line; if that doesn't find it, the task stops and reports ([rule 8](../../../../REARCHITECTURE.md#rules-for-the-whole-plan)). This step has no `Behaviour:` commit.

## Running the tasks side by side

Tasks 1 and 2 make everything the moves would share: the modules, the part map's lines, `geometry.py`'s import lines and the checks. Tasks 3 to 12 each fill their own modules and touch only their own lines of the shared files:

| File | Wave 1: 3, 4, 5 | Wave 2: 6, 7, 8 | Wave 3: 9, 10, 11 | Wave 4: 12 |
|---|---|---|---|---|
| `geometry.py` | 3: aliases 1399, 1417 to 1421. 4: aliases 1105 to 1109, `_seam` 1176 to 1186, `_emit_route` 1255 to 1269 and 1309 to 1323, `_add_leg` 1348 to 1362. 5: aliases 1113, 1117 to 1123, `add_corridor` 1082 to 1090, `_leg_mouthed` 1374 to 1388 | 6: alias 1401. 7: aliases 978, 1125 to 1131. 8: `_shaft_water` and `_ladder_leg` 1133 to 1165, `_emit_route` 1285 to 1299, alias 1444 | 9: alias 1403. 10: aliases 786, 1111, 1187 to 1203 (not 1197), `add_corridor` 1051 to 1056. 11: `_bridged_wall` 1166 to 1174 with the blank line above it (not the one below, which parts it from task 10's `_add_opening` alias once task 4 took `_seam`), aliases 1411 to 1415 | 12: aliases 788, 1395, 1397, 1405 |
| `mesh/corridors.py` | 3: 211 to 262, 694 to 822. 4: 79 to 133 | 6: 25 to 51, 264 to 431 | 9: 433 to 676 | 12: 53 to 77, 135 to 209, 678 to 692 |
| `mesh/openings.py` | 5: 355 to 449 | 7: 219 to 314, 451 to 536 | 10: 26 to 217, 316 to 353, 538 to 899 | — |
| others | — | 8: `mesh/stairs.py` 144 to 297 | 11: `mesh/bridges.py` 14 to 126 | — |

- **The waves.** A task deletes a function with the blank lines below it unless its card says otherwise. The bend squares and the end wall (task 12) sit between every other `corridors.py` part, so they go last, alone. In `openings.py` every part's lines touch the next one's, so its three tasks are in three waves. Within a wave no two tasks change lines of one file closer than an unchanged line apart.
- **One step branch.** The lead makes `agent/s471` from master; tasks 1 and 2 run on it. Each wave's tasks run in worktrees forked from the step branch once the wave before is merged into it (`./scripts/new-worktree.ps1 -Branch agent/s471-<part> -BaseBranch agent/s471`), at most three quick tiers at once (about 6.7 GB each). The lead merges them into the step branch in task order, running `python scripts/equiv.py check --fast` and `python scripts/check_passage.py <part>` after each merge. A conflict between two tasks' own lines (a deletion meeting another task's alias line) is resolved by keeping both sides. Tasks 13 and 14 run on the step branch after wave 4.
- **The batch.** When task 14 is in, the lead runs the full corpus, the gate tier and the full tier on the step branch's tip under the heavy lock, then merges it into master and pushes.

## The proof

- `python scripts/equiv.py check --fast` before every `Move:` commit, with no re-record and no warning that the list took over 15% longer than recorded.
- `python scripts/check_passage.py <part>` exits 0 after the part's task; `python scripts/check_context.py` exits 0 after every task (its planned rows unmade until then); `python scripts/check_mesh.py` exits 0 throughout.
- `python scripts/check_commits.py` over the task's commits finds none bad; `python scripts/check_parts.py` is clean, the known list unchanged.
- `python -c "import generators.geometry"` and `python -c "import generators.outdoor_dungeon"` in a fresh process after each task.
- Each card names the tests that build its part on a fresh builder; they run alone (`-n 0`) at the task's end, and the quick tier runs everything else.
- At the end, the full corpus under the heavy lock (`python scripts/heavy.py run -- python scripts/equiv.py check`), by the lead before the merge and again by the fresh check after it, with the fresh check's AST comparison of every moved and made function against the step's start.
