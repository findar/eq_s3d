# Design — S-468 Shapes

How [phase 5's step 2](../../../../REARCHITECTURE.md#phase-5-split-meshbuilder) fits today's code. Read with [`requirements.md`](requirements.md).

## Where the plan and the code differ

Read from master `4991c748` (2026-12-22, the commit that closed [step 467](../S-467-mesh-families/tasks.md)). The cards are written to the code.

| The plan says | The code today | So the cards |
|---|---|---|
| The helpers the walk gate imports by private name, `_bridge_slots` and `_door_openings` | [`analyzer/traverse.py`](../../../../../analyzer/traverse.py) imports ten names from `geometry`: three private (`_bridge_slots`, `_door_openings`, `_solid_ring`), `MeshBuilder` (only for `_waypoint_zs`), and six public (`bridge_layout`, `drop_end`, `feature_top_faces`, `is_auto_stair`, `mouth_strips`, `stair_layout`) | move all of them but `mouth_strips`; the gate imports them from `shapes` |
| The planners other parts call as a library: `stair_layout`, `bridge_layout`, `_waypoint_zs`, `_leg_ends` | `stair_layout` calls `_layout_stair`, which reaches over a hundred more names (spirals, pit ramps, dug ramps, wells, flights, towers): 1,642 lines. Step 467 left seven static planners on `MeshBuilder` for this step: `_waypoint_zs`, `_leg_ends`, `_bend_square`, `_seam_leg`, `_wall_point`, `_seg_len`, `_door_planes` | move the closure of what the gate, the layout and the exporters call, as eight modules, and the seven statics with it |
| `shapes` may import `model` and `scene` only | The closure reaches six modules outside: `semantics` (`DEFAULT_RACE_HEIGHT`, `CORRIDOR_HEIGHT_H`, at load), `analyzer.traverse` (`BODY_RADIUS`), `shafts` (`SHAFT_LANES`; `stair_shape` reads `shaft_fits`), `topology.embed` (`SLAB`), `geometry` itself (`well_gaps` builds a Switchback's lanes with `MeshBuilder` to measure an open well, step 193), and, for the mouths, `semantics`' race rules and `layout.corner_margin` | move the three plain constants (`BODY_RADIUS`, `SLAB`, `SHAFT_LANES`) and `shaft_fits` into `shapes`, their old modules importing them back; record two knots by name ([the part map](#the-part-map)); leave the mouths in `geometry.py` |
| One classifier, made from `builder.stair_shape` and `builder.connector_record` | `stair_shape` gives a stair's shape, risers, flights and landings; `connector_record` adds the kind (`bridge`, `stair`, `ramp`, `flat`) and the rise. Both maps read `stair_shape` through `eqmap.stair_marks` | `passage_shape` returns both; `connector_record` and `stair_marks` read it ([the classifier](#the-classifier)) |
| "The sidecar, maps, edits and the gate take the label from there as each is next touched; corridor flags are read at 227 sites" | Reads of `steps`, `bridge`, `shaft`, `pit`, `ladder`, `drop` and `drop_return` on a corridor: 181 in 22 files outside the tests (316 with them), 42 of them in `geometry.py`. Most decide how to build or judge a passage, not what to call it. Only the Sidecar and the maps name a shape | switch those two now; list the rest with whether the label answers their question ([what reads the label](#what-reads-the-label)) |
| [Rule 6](../../../../REARCHITECTURE.md#rules-for-the-whole-plan): callers keep the old names until the phase's end | The gate (`validate`), `routing` (`shapes`), `sqlexport` and `eqmap` (`exporters.eq`) may not import `generators`; each has a recorded line for `geometry` (or `builder`) that exists only for names this step moves | re-wire those four modules' imports to `shapes`, so their lines go; every other caller, test and script keeps the names on `geometry`, `MeshBuilder` and `builder` |
| — | Tests patch `geo.well_pick` (five times) and `geo.SAFE_FALL`; [`scripts/well_drop_survey.py`](../../../../../scripts/well_drop_survey.py) patches `SAFE_FALL` and `FLIGHT_RISE_H` on `geo`. Once moved, a `shapes` module reads its own binding, and `geometry`'s `_emit_route` still reads geometry's | set each patch on every module that binds and reads the name ([the patches](#the-patches)) |
| — | `_vertical_block` and `_well_share` find `styles/dungeon.json` from `Path(__file__).resolve().parent.parent`. One folder deeper, they read nothing and fall back to defaults without a word | the flights task adds one `.parent`; the corpus catches a miss (`LANDING_H`, `SPIRAL_SHARE` and `WELL_SHARE` change every stair) |

## What moves where

Ten modules in the new package `generators/shapes/`, each in the `shapes` part: eight for the planners, `measures` for three plain numbers, `passages` for the classifier. Lines are `geometry.py`'s at `4991c748`, bodies with their docstrings and decorators; a comment block standing over a moved name moves with it. Callers are the files outside `geometry.py` that name any of the module's names (through `geometry`, `MeshBuilder` or directly), counted by an AST read of every `.py` file at that commit; `mesh` is `generators/mesh/`.

| Task | Module | What it holds | Names | Lines | Callers |
|---|---|---|---|---|---|
| 2 | `routes.py` | the seven static planners but `_door_planes`: `_seg_len`, `_waypoint_zs`, `_leg_ends`, `_seam_leg`, `_bend_square`, `_wall_point` (3434 to 3458, 3627 to 3685), and `SEAM_END` (2508) | 7 | 69 | 17: `layout`, `transitions`, `routing`, `ladders`, `room_context`, `semantics`, `sqlexport`, `edit_tint`, the gate; mesh `corridors`, `openings`; 6 tests |
| 3 | `tops.py` | a Feature's solid ring and shown top, as the gate and room context read them: `_solid_ring`, `_shows_top`, `feature_tops`, `feature_top_faces` (4385 to 4434), `WALL_ROW` (2817) | 5 | 45 | 8: the gate, `room_context`, `room_layouts`; mesh `features`, `rooms`; 3 tests |
| 4 | `measures.py` | the plain numbers the planners share with the gate, the layout and the water column: `BODY_RADIUS` (from [`analyzer/traverse.py`](../../../../../analyzer/traverse.py)), `SLAB` (from [`generators/topology/embed.py`](../../../../../generators/topology/embed.py)), `SHAFT_LANES` (from [`generators/shafts.py`](../../../../../generators/shafts.py)) | 3 | 3 | through their old modules (7, 17 and 2 files) |
| 5 | `flights.py` | a stair's plan and lanes: `StairPlan`, `stair_plan`, `StairLayout`, `lane_edges`, the well picks and measures (`well_pick`, `closed_well_pick`, `well_gaps`, `well_opening`, `well_drop`, `_part_open`, `_well_spans`), towers' clearances, `flight_levels`, `_fold_walk`, the lane and flight constants (`MAX_SEG_RISE`, `RISER_CAP`, `FLIGHT_RISE_H`, `SAFE_FALL` and the rest), stock's blocks (`_vertical_block`, `_well_share`) | 45 | 548 | 21: `layout`, `ladders`, `shafts`, `outdoor_dungeon`, `room_layouts`, `topology.embed`; mesh `stairs`, `pits`, `bridges`, `corridors`, `features`; 9 tests; `well_drop_survey` |
| 6 | `doors.py` | where a corridor cuts a room's wall: `_corridor_openings`, `_door_openings`, `_strip_crossing`, `_unit_xy`, `_door_planes` (the seventh static), `drop_end`, the hidden wall's doorway (`hidden_ends`, `hidden_door`, `hidden_line`, `HIDDEN_BACK_DOORS`), `DOOR_TRIM_REACH`, `DOOR_FIT_TOL` | 12 | 202 | 28: `layout`, `edits`, `covered`, `resize`, `room_context`, `semantics`, `transitions`, `mapview`, `sqlexport`, `eqmap`, the gate; mesh `floors`, `openings`, `rooms`; 14 tests |
| 7 | `spirals.py` | a spiral's plan: `spiral_pick`, `_layout_spiral`, `spiral_clears`, `spiral_point`, `spiral_steps`, the lid knots, `SPIRAL_SHARE` and the rest (1159 to 1385, 1426 to 1494) | 18 | 266 | 4: mesh `stairs`, `pits`; 2 tests |
| 8 | `bridges.py` | a Bridge's deck and the slot it cuts: `BridgeLayout`, `bridge_layout`, `_bridge_slots`, `RAIL_SHARE`, `RAIL_MIN`, `LEDGE`, `MIN_MARGIN` (2270 to 2470) | 7 | 191 | 15: `layout`, `resize`, `room_context`, `room_layouts`, `semantics`, `transitions`, `wall_styles`, the gate; mesh `bridges`, `rooms`; 5 tests |
| 9 | `pits.py` | a pit ramp's and a dug ramp's plan: `_PitDraw`, `_layout_pit`, `_pit_fit`, `_pit_screen`, `_layout_dug_ramp`, `pit_point`, `pit_drop`, the `PIT_*` constants, `DUG_RAMP_GRADE` (1522 to 2241) | 46 | 593 | 2: mesh `pits`; `tests/test_pit_ramps.py` |
| 10 | `stairs.py` | the planner the layout, builder and gate share: `stair_layout`, `_layout_stair`, `is_auto_stair`, `_room_rects`, `tower_stairwells`, `AUTO_STAIRS` (92, 461 to 463, 588 to 637, 821 to 1005) | 6 | 235 | 25: `layout`, `builder`, `edits`, `eqmap`, `ladders`, `mapgeom`, `outdoor_dungeon`, `resize`, `transitions`, the gate; 13 tests; 2 scripts |
| 11 | `passages.py` | [the classifier](#the-classifier): `STAIR_SHAPES` and `stair_shape` from [`generators/builder.py`](../../../../../generators/builder.py) (165 to 207), `shaft_fits` from `shafts.py` (242 to 246), `PassageShape`, `passage_shape` | 3 + 2 | 48 + new | `builder`, `eqmap` (and through them `mapview`), `shafts`; 4 tests |

In all, 146 names and 2,149 lines leave `geometry.py`, which drops to about 3,000 lines. A name the table doesn't place stays, with the mesh code that reads it: the room-wall and surround constants (lines 64 to 90), the rail and deck constants, `tower_pieces`, `spiral_outer`, `spiral_lid`, `_rail_line_at` (only mesh modules read them), `digs` and `_digging_races` (race rules), `spans_walls` and the dais steps (steps 5 to 7), and the mouths and raced doors ([`requirements.md`](requirements.md#not-in-this-step)).

### Why these modules

- The modules follow the planner's own seams, and import each other in one direction, at load: `measures` and `routes` import nothing of ours; `flights` imports `measures`; `spirals` imports `flights`; `pits` imports `flights` and `spirals`; `stairs` imports `flights`, `spirals`, `pits`, `routes` and `measures`; `doors` imports `routes`; `bridges` imports `routes`, `flights`, `doors` and `measures`; `passages` imports `stairs`. An AST read of the moved bodies finds no other edge.
- `tops.py`, not `features.py`: [`tests/test_hygiene.py`](../../../../../tests/test_hygiene.py) guards the deleted cave module stem `features`, and a name that reads like it invites a false positive (step 467's `mesh` import was one).
- `BODY_RADIUS`, `SLAB` and `SHAFT_LANES` are numbers the gate, the layout and the water column set; `measures` holds them so no planner imports the gate, the layout or the water column's mesh. `shaft_fits` (can this stair be a water column?) goes with the classifier, its only reader outside `shafts.py`.

## The module style

As [`generators/routing.py`](../../../../../generators/routing.py) and [`generators/outline.py`](../../../../../generators/outline.py), already in `shapes`, are written:

- **A moved name keeps its name**, its leading underscore included, and its body, unchanged but for two re-wirings: a call through `MeshBuilder` or `cls` to a moved static (`MeshBuilder._waypoint_zs(...)`, `cls._leg_ends(...)`) becomes a call of the `routes` function (`_waypoint_zs(...)`), and a `classmethod` or `staticmethod` becomes a plain function.
- **A `shapes` module imports at its top**: the standard library, `numpy` where the body did, `..zone_spec`, `..routing`, `..outline`, and the `shapes` modules above it. An import a body made inside itself stays inside it, re-pointed where its name moved (`from .shafts import SHAFT_LANES` becomes `from .measures import SHAFT_LANES`; `from analyzer.traverse import BODY_RADIUS` becomes `from .measures import BODY_RADIUS`).
- **The two knots stand only where they must**: `well_gaps`' `from ..geometry import MeshBuilder` inside its body (geometry imports `flights` at load, so a top-level import would be a cycle), and `flights`' `from ..semantics import CORRIDOR_HEIGHT_H, DEFAULT_RACE_HEIGHT` at the module's top, since `LANDING_H` and the rest are computed from it at load, as in geometry today.
- **`generators/shapes/__init__.py` holds a docstring only.**

## How the old names keep working

- **`geometry.py` imports every moved name back**, one block per module at its top (task 1 puts one placeholder line per module there, blank lines between, so two tasks' hunks never touch): `from .shapes.flights import (MAX_SEG_RISE, ..., well_pick)  # noqa: F401`. Every name moves on: the mesh modules' in-body `from ..geometry import X`, the tests' `from generators.geometry import X` and `geo.X`, and the scripts all reach the same object.
- **`MeshBuilder` keeps each static as an alias line** where its `def` stood: `_waypoint_zs = staticmethod(_routes._waypoint_zs)`, so `self._waypoint_zs(...)`, `MeshBuilder._leg_ends(...)` and `mb._bend_square(...)` work unchanged. Nothing subclasses `MeshBuilder` or patches these seven.
- **The relocated names are imported back by their old modules**: `traverse`, `topology.embed` and `shafts` from `shapes.measures` (`BODY_RADIUS`, `SLAB`, `SHAFT_LANES`), `shafts` and `builder` from `shapes.passages` (`shaft_fits`; `STAIR_SHAPES`, `stair_shape`), each where the definition stood, with its comment moved to the new home.
- **An import geometry no longer uses but someone reads through it stays**, with `# noqa: F401` (step 467's decision for `FLAG_PASSABLE`): `replace` (read as `geo.replace` by the survey) and the `semantics` constants the staying rail and surround constants still need.
- The re-exports and aliases go in phase 5's last re-export commit, with the callers rewritten there.

## The patches

A patch set on one module changes only the code that reads that module's binding. Today one patch on `geo` reaches every reader; after the move, the readers sit in up to three modules. Each task that moves a reader adds the patch on the reader's module, in the same `Move:` commit, and keeps the patch on `geo` while a reader there remains.

| Name | Read by | Patched in | Patch on, from the task that moves the reader |
|---|---|---|---|
| `well_pick` | `stair_layout` (stairs, task 10); `_emit_route` (geometry, stays) | [`tests/test_stair_geometry.py`](../../../../../tests/test_stair_geometry.py) (4 tests), [`tests/test_well_drop_survey.py`](../../../../../tests/test_well_drop_survey.py) | `geo` and `generators.shapes.stairs` |
| `SAFE_FALL` | `_part_open` (flights, task 5); `_layout_stair` (stairs, task 10); mesh `pits` through `geo` | `tests/test_stair_geometry.py`; the survey's `_patched` | `geo`, `generators.shapes.flights` and `generators.shapes.stairs` |
| `FLIGHT_RISE_H` | `_layout_stair` (stairs, task 10) | the survey's `_patched` | `geo` and `generators.shapes.stairs` |
| `_shows_top` | mesh `features` through `geo` (at call time); `feature_tops` (tops, task 3) | `tests/test_geometry_feature_tops.py`, which compares builds only | `geo` still reaches the mesh: no change |

The survey's `_patched` sets a value on every module in a list it holds (`geo` and the two `shapes` modules), not only `geo`. The fast corpus cannot see a patch that stopped reaching its reader: the card's named tests are the proof, run alone (`-n 0`).

## The classifier

`generators/shapes/passages.py`, made in task 11:

```python
@dataclass(frozen=True)
class PassageShape:
    """How corridor ``c`` is built, worked out from its fields and its stair's plan."""
    kind: str               # "bridge", "stair", "ramp" or "flat" (connector_record's)
    rise: float             # |to_z - from_z| (u), unrounded
    stair: Optional[str]    # one of STAIR_SHAPES, or None (stair_shape's)
    risers: int = 0
    flights: int = 0
    landings: int = 0


def passage_shape(c, rooms) -> PassageShape:
```

- **Input:** a `CorridorSpec` and `rooms`, room id to `RoomSpec`, as `stair_shape` and `stair_layout` take them.
- **Output:** `kind` by `connector_record`'s rule today (a Bridge; else flat at 0.01 u of rise or less; else a ramp at `steps` 0; else a stair), and `stair`, `risers`, `flights`, `landings` from `stair_shape` (`(None, 0, 0, 0)` where it gives None). A ladder, a water column and a pit ramp are stair shapes, as now.
- **Made by moving, not writing:** `STAIR_SHAPES` and `stair_shape` move from `builder.py` unchanged (their in-body imports re-pointed: `stair_layout` from `shapes.stairs`; `shaft_fits` moves with them); `connector_record`'s four `kind` lines move into `passage_shape`. `connector_record` stays in `builder.py` (the Sidecar is `app`) and builds its record from `passage_shape`, its keys in today's order, `rise` rounded there as now; `water_feed`, `over` and `ladder` stay its own.
- **It changes no build:** the corpus hashes every case's sidecar (its `connectors` block), and the fast list's `generate_dungeon` case writes the map files.

### What reads the label

| Reader | Today | This step |
|---|---|---|
| The Sidecar's connector record (`builder.connector_record`) | `stair_shape` and its own `kind` lines | reads `passage_shape` (task 11) |
| Both maps' stair marks (`eqmap.stair_marks`; `mapview._stair_labels` reads those) | `builder.stair_shape` | reads `passage_shape` (task 11); `eqmap`'s line to `builder` goes |
| Room context (`room_context._corridor_left_out`) | `bool(cor.bridge) or (cor.steps != 0 and rise > 0.01)`, which is `kind in ("bridge", "stair")` exactly | available; switch when next touched |
| The walk gate (`traverse.is_staircase`, the ladder and shaft branches) | asks how to judge a passage, not what to call it: a Bridge with `steps` set is judged as a stair too | stays on the flags; a switch would need a `Behaviour:` proof that no verdict moves |
| Edits' summary (`edits._joined`) | "stair" when `steps < 0`, else "ramp": a hand-counted stair would read "ramp" | stays; the layout's joins never lay a hand count, so it reads right today |
| The layout, the edits' moves, the transitions, `geometry`'s funnel | decide what to build from the flags | stay: they make the shape the classifier names |

## The part map

Task 1 adds eleven lines to the `shapes` part (the package and its ten modules). The known list ([`scripts/parts.toml`](../../../../../scripts/parts.toml), 69 lines at `4991c748`) then changes by name:

| Task | Line | Why |
|---|---|---|
| 5 | goes: `generators.geometry -> analyzer.traverse` | `well_opening` and `well_drop` were its only readers, and `BODY_RADIUS` is in `measures` |
| 5 | comes: `generators.shapes.flights -> generators.semantics` | a stair's flights are kept in a race's body height (`DEFAULT_RACE_HEIGHT`, `CORRIDOR_HEIGHT_H`); settles when the race vocabulary moves to `model` |
| 5 | comes: `generators.shapes.flights -> generators.geometry` | `well_gaps` builds a Switchback's lanes with `MeshBuilder` to measure an open well (steps 193, 225); settles when the lanes' record no longer needs the stair's mesh (step 4 or later) |
| 11 | go: `generators.eqmap -> generators.geometry`, `generators.eqmap -> generators.builder` | `stair_marks` and the hidden-wall lines read `shapes` |
| 12 | go: `generators.routing -> generators.geometry`, `generators.sqlexport -> generators.geometry` | they read `routes` and `doors` |
| — | stays: `analyzer.traverse -> generators.geometry` | the gate's `mouth_strips`, now its only import from `geometry` |

So the list goes from 69 lines to 66. A new line is recorded with `python scripts/check_parts.py --record-new`, a deliberate act, and only these two; `--write` drops a line that no longer happens. The lead accepted the two new lines at opening (2026-12-22): each renames a dependency the moved code already had (the stair's body height on `semantics`, the open-well measure on `MeshBuilder`), and the list still shrinks by three.

## The check

Task 1 adds `scripts/check_shapes.py`, which holds the table above (module, the names it takes, and for each relocated name its old module):

- `python scripts/check_shapes.py <module>` exits 0 when every one of the module's names is defined at the top of `generators/shapes/<module>.py` (an AST read), has no definition left in its old module (a top-level `def`, `class` or assignment in `geometry.py`, a `def` in `MeshBuilder`'s body, or the line in `traverse`, `embed`, `shafts` or `builder`), and the old name is the same object (imported and compared; a static through `MeshBuilder`).
- `python scripts/check_shapes.py` with no module checks them all, and also that `analyzer/traverse.py` imports from `generators.geometry` only `mouth_strips` and that no `shapes` module imports `generators.geometry` at its top. It exits 0 only when all of that holds: the step's own "done".

Task 1 also moves the seven statics in [`scripts/check_mesh.py`](../../../../../scripts/check_mesh.py) from `STAYS` to a list it reports as "moved to shapes", so its count of staying methods reads 16 and no task leaves it naming a method in no family.

## Running the tasks side by side

Every move edits `geometry.py`, each only its own module's lines: its names' definitions (deleted), its alias lines (the statics), and its placeholder import line (made its re-export block). Task 1 makes everything the tasks would share: the package and its ten stub modules, the placeholder lines, the part map's module lines, and the check.

- **One step branch.** The lead makes `agent/s468` from master; task 1 runs on it; each move task runs in a worktree forked from it (`./scripts/new-worktree.ps1 -Branch agent/s468-<module> -BaseBranch agent/s468`) and the lead merges it back into `agent/s468`, never into master.
- **Six waves, in import order** (a module can't move before the modules it imports): 2, 3 and 4; then 5 and 6; then 7 and 8; then 9; then 10; then 11 and 12. A wave's tasks touch disjoint lines of every shared file (task 4 edits a line of `traverse.py` and of `shafts.py`, tasks 11 and 12 others in a later wave; tasks 11 and 12 drop part-map lines three apart). The lead merges a wave into the step branch in task order, runs `python scripts/equiv.py check --fast` after each merge, and the next wave forks from the result.
- **The batch.** When task 12 is in, the lead runs the full corpus, the gate tier and the full tier on the step branch's tip under the heavy lock, then merges it into master and pushes.

## The proof

- `python scripts/equiv.py check --fast` before every `Move:` commit, with no re-record and no warning that the list took over 15% longer than recorded. A difference is a bug in the move. If splitting the move once into smaller `Move:` commits doesn't find it, the task stops and reports ([rule 8](../../../../REARCHITECTURE.md#rules-for-the-whole-plan)). This step has no `Behaviour:` commit.
- `python scripts/check_commits.py` over the task's commits finds none bad (the hook runs it too).
- `python -c "import <module>"` in a fresh process for each module a task touched: the load order is new (`shafts` and `embed` now load `shapes`, and `flights` loads `semantics`), and only a fresh process shows a cycle.
- At the end, the full corpus under the heavy lock (`python scripts/heavy.py run -- python scripts/equiv.py check`), by the lead before the merge and again by the fresh check after it.
