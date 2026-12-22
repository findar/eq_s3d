# Design — S-470 An explicit build context

How [phase 5's step 3](../../../../REARCHITECTURE.md#phase-5-split-meshbuilder) fits today's code. Read with [`requirements.md`](requirements.md).

## Where the plan and the code differ

Read from master `b9c1ccfe` (2026-12-22, after [step 468](../S-468-shapes/tasks.md) closed and step 469 merged). Line numbers below are that commit's. The cards are written to the code.

| The plan says | The code today | So the cards |
|---|---|---|
| Nine values: six `add_corridor` stashes and clears, three a room leaves for its corridors | 20 attributes on the builder besides its mesh store. The nine, plus a memo of mouths, flares and junctions (`_mouth_cache`), three memos keyed by spec (`_grids`, `_covers`, `_halls`, each with its `_key`), a water column's falling-water materials (`_fall_of`) and the open-well gauge (`_well_rec`, `_well_last`, `_well_measure`) | take all 20 ([the trace](#the-trace)); afterwards the builder holds its store and `ctx`, and the check says so |
| The six are "stashed and cleared afterwards" | Four are reset right after `_emit_route`; `_mouths` is reset later, after the loops that close and trim its mouths; `_mouths_done` is never reset. Before a builder's first corridor none of the six exists, and readers fall back on `getattr` defaults | the passage's values live in a local of `add_corridor` for exactly its call; the empty passage equals the defaults ([what can change the bytes](#what-can-change-the-bytes)) |
| "Become one context object passed to what reads them" | The corridor's values are read by 11 functions in one call tree under `add_corridor`, which can take an argument. The build's values cross separate public calls (`add_room`, `add_corridor`, `add_breach_break`, made one by one by `build_mesh`, the outdoor dungeon's mouth, the outline contract, a script and about a dozen test files) | two objects with two lifetimes: a `BuildContext` on the builder (`mb.ctx`), and a `PassageContext` passed as `passage` down the funnel ([the context](#the-context)) |
| "The ones a room leaves for its corridors (`_reveals`, `_plane_runs`, `_breach_rims`)" | `_breach_rims` is written by a corridor (`_add_breach_rim`, from `_add_opening`) and read once all corridors stand (`add_breach_break`); only the other two are a room's | all three are the build's hand-offs, on `mb.ctx` |
| A corridor's readers are what `add_corridor` calls | `_add_straight_leg` is also called by the outdoor dungeon's throat (after its corridors), and `_add_planned_stair` by the open-well gauge (`shapes.flights.well_gaps`) and `scripts/well_drop_survey.py` on a fresh builder; two tests call `_add_rough_leg` and `_add_winding_leg` on a fresh builder | `passage` is optional, `None` meaning the empty passage, so those callers stay as they are and see what they saw |
| [Rule 6](../../../../REARCHITECTURE.md#rules-for-the-whole-plan): old names stay readable while anything outside reads them | Nothing outside the phase's held files reads or sets any of the nine; no test touches any of the 20. One script sets `_well_measure` and reads `_well_last` | no alias property is kept for the old names; the script is re-pointed in its reader's commit ([how the old names keep working](#how-the-old-names-keep-working)) |
| — | `geometry.py` also binds `_doors` as a module (`from .shapes import doors as _doors`, step 468) | the check reads attribute nodes (`x._doors`), never bare names |

## The trace

Every read and write of each attribute, by an AST read of `generators/`, `analyzer/`, `server/`, `scripts/` and `tests/` (attribute nodes on any object, and `getattr`/`setattr`/`hasattr` with the name as a string), checked by hand. "geo" is `generators/geometry.py`; mesh modules by name. R is a read, W a write (including a mutation such as `.add`).

**The passage's six**, set by `add_corridor` (geo 1017 to 1110):

| Attribute | Writers | Readers | Set, cleared | Goes to |
|---|---|---|---|---|
| `_opening` | geo 1063 | `corridors._add_rough_leg` 303 (`getattr`, None) | set before `_emit_route`; None at 1086 | `passage.opening` |
| `_doors` | geo 1068 (`_door_planes`, also the local `doors`) | geo `_emit_route` 1321 (a seam's slope share); `corridors._add_winding_leg` 510; `openings._door_runout` 452 and `_door_at` 458, called by `_leg_mouthed` (geo 1384), `_add_straight_leg` (241, 242), `_add_rough_leg` (284, 285), `_add_winding_leg` (507); all `getattr`, `()` | set before; `()` at 1087. The post-passes take the local `doors` | `passage.doors` |
| `_mouths` | geo 1070 (`_corridor_mouths`, which registers each room's wall material) | geo 1092, 1097 (add_corridor's close and flare loops); geo `_leg_mouthed` 1377 (`getattr`, None); `corridors._add_rough_leg` 328, `_add_winding_leg` 514, 578 (`getattr`, `{}`) | set before; `{}` at 1099, after the loops | `passage.mouths` |
| `_mouths_done` | geo 1071 (a new set); `corridors._add_rough_leg` 348 and `_add_winding_leg` 610 (`.add`, only for a key found in `_mouths`) | geo 1093, 1098 | set before; never cleared | `passage.mouths_done` |
| `_shaft_wall` | geo 1072 (`_bridged_wall`, which registers the bridged room's wall material) | `bridges._add_bridge_span` 72 (`getattr`, None), called only by `_add_bridge_leg` | set before; None at 1088 | `passage.shaft_wall` |
| `_cuts` | geo 1074 (`_junction_cuts`) | geo `_add_leg` 1353 (`getattr`, `()`) | set before; `()` at 1089 | `passage.cuts` |

**The build's hand-offs:**

| Attribute | Writers | Readers | Set, cleared | Goes to |
|---|---|---|---|---|
| `_reveals` | geo `__init__` 635 (`{}`); `rooms._surround_doors` 1019 (from `add_room`) | `openings._wrap_reveals` 227 (from `add_corridor`) | per builder; never cleared | `ctx.reveals` |
| `_plane_runs` | geo 651 (`{}`); `rooms.add_outline_room` 1453 (`.setdefault().append`) | `openings._close_mouth` 369 (from `add_corridor`) | per builder | `ctx.plane_runs` |
| `_breach_rims` | geo 644 (`{}`); `openings._add_breach_rim` 624 (from `add_corridor` through `_add_opening`), a tuple holding a `Random` | `openings.add_breach_break` 640 (`build_mesh`, after every corridor), which draws from that `Random` | per builder | `ctx.breach_rims` |

**The memos**, each worked out once per spec a builder builds:

| Attribute | Writers | Readers | Set, cleared | Goes to |
|---|---|---|---|---|
| `_mouth_cache` | geo 646 (`{}`); `corridors._junctions` 82, `openings._room_mouths` 399, `_room_flares` 421 | the same three (81 to 83, 398 to 400, 420 to 422) | per builder, keyed `(id(spec), ...)` | `ctx.mouth_cache` |
| `_grids_key`, `_grids` | `floors._floor_grids` 32 | `floors._floor_grids` 31 (`getattr`, None), 33 | first use, per spec | `ctx.grids_key`, `ctx.grids` |
| `_covers_key`, `_covers` | `floors._covers_of` 228 (a test patches `_covers_of` on the class) | `floors._covers_of` 226 (`getattr`, None), 229 | first use, per spec | `ctx.covers_key`, `ctx.covers` |
| `_halls_key`, `_halls` | `floors._cover_hall` 241, after it calls `mb._covers_of(spec)` | `floors._cover_hall` 238 (`getattr`, None), 242 | first use, per spec | `ctx.halls_key`, `ctx.halls` |

**A planned stair's own state:**

| Attribute | Writers | Readers | Set, cleared | Goes to |
|---|---|---|---|---|
| `_fall_of` | geo `_shaft_water` 1159, 1160 (made `{}` on first use, then an entry per water material), evaluated as `_emit_route`'s `shaft=` argument | `shafts.build_shaft` 574 (`getattr`, `{}`) | first use; per builder | `ctx.fall_of` |
| `_well_rec` | `stairs._add_planned_stair` 277 (`[]` for a bare well), 287 (None, in a `finally`) | `stairs._stair_piece` 40 (`getattr`, None); `_add_planned_stair` 287 | around one stair's lanes | `ctx.well_rec` |
| `_well_last` | `stairs._add_planned_stair` 289 | `shapes.flights.well_gaps` 592, `scripts/well_drop_survey.py` 132 (`getattr`, None) | after a bare well's lanes; never cleared | `ctx.well_last` |
| `_well_measure` | `shapes.flights.well_gaps` 590, `scripts/well_drop_survey.py` 130, each on a builder of its own | `stairs._add_planned_stair` 290 (`getattr`, False) | set by the gauge's caller | `ctx.well_measure` |

**What stays on the builder:** its store, `vertices`, `polygons`, `materials`, `_material_index` and `_uv_scale` (step 8 changes their types), and the class attribute `_EDGE_SIDE`. Nothing else sets an attribute on a builder: `ladders.py`, `outdoor_dungeon.py`, `outline_contract.py`, `room_context.py`, `layout.py`, `routing.py` and `edit_tint.py` call it or its statics only.

## The context

A new module, `generators/mesh/context.py`, importing only the standard library:

```python
@dataclass
class BuildContext:
    """What a build keeps besides its mesh, from the builder's making to its end."""
    # hand-offs
    reveals: Dict[tuple, Dict[str, object]] = field(default_factory=dict)
    plane_runs: Dict[Tuple[int, float, float], List[tuple]] = field(default_factory=dict)
    breach_rims: Dict[str, tuple] = field(default_factory=dict)
    # memos, keyed as today
    mouth_cache: Dict[tuple, object] = field(default_factory=dict)
    grids_key: Optional[int] = None
    grids: Optional[dict] = None
    covers_key: Optional[int] = None
    covers: Optional[dict] = None
    halls_key: Optional[int] = None
    halls: Optional[dict] = None
    # a planned stair's
    fall_of: Dict[int, int] = field(default_factory=dict)
    well_measure: bool = False
    well_rec: Optional[list] = None
    well_last: Optional[tuple] = None


@dataclass(frozen=True)
class PassageContext:
    """One corridor's values, for the parts of its passage."""
    opening: Optional[tuple]
    doors: Sequence[tuple]
    mouths: Mapping[Tuple[int, float], tuple]
    mouths_done: Set[Tuple[int, float]]
    shaft_wall: Optional[int]
    cuts: Sequence[tuple]


#: No corridor in flight: the values a reader saw before the first corridor or after one.
NO_PASSAGE = PassageContext(None, (), MappingProxyType({}), frozenset(), None, ())
```

The comments over today's `__init__` lines move to the fields. `PassageContext` is frozen: its fields are set once; `mouths_done` is still added to in place. `NO_PASSAGE`'s containers are read-only, so a write through it raises at once instead of leaking from one call into the next.

**Where they are made.** `MeshBuilder.__init__` makes `self.ctx = BuildContext()`; it lives as long as the builder, which is one build (the memos keep their `id(spec)` keys, as today). `add_corridor` makes the `PassageContext` where it sets the six today, after `start = len(self.polygons)`, its fields given in today's order, and passes it to `_emit_route(..., passage=passage)`; the close and flare loops read the local. It goes when `add_corridor` returns, which is its clearing.

**How readers get them.** The build's values: `mb.ctx.<field>`, read where the old attribute was read. The passage's: an argument. Each of the 11 functions that read it, or call one that does, takes a last parameter `passage=None` and starts with `if passage is None: passage = NO_PASSAGE`:

| Module | Functions |
|---|---|
| `geometry` (on `MeshBuilder`) | `_emit_route`, `_add_leg`, `_leg_mouthed` |
| `mesh/corridors.py` | `_add_straight_leg`, `_add_rough_leg`, `_add_winding_leg` |
| `mesh/openings.py` | `_door_runout`, `_door_at` |
| `mesh/bridges.py` | `_add_bridge_leg`, `_add_bridge_span` |
| `mesh/stairs.py` | `_add_planned_stair` |

Every call from one of them (or from `add_corridor`) to another passes `passage=passage` by keyword: 27 calls (`_emit_route` 1; in it `_add_winding_leg` 5, `_add_planned_stair` 1, `_add_bridge_leg` 1, `_add_leg` 3; in `_add_leg` `_add_leg` 2, `_leg_mouthed` 1, `_add_rough_leg` 1, `_add_straight_leg` 1; `_door_runout` 2 each in `_leg_mouthed`, `_add_straight_leg` and `_add_rough_leg`; `_door_at` 1 in `_add_winding_leg`; `_add_straight_leg` 1 and `_add_bridge_span` 1 in `_add_bridge_leg`; `_add_straight_leg` 2 in `_add_planned_stair`). Calls into the rest of the stair (`shafts.build_shaft`, `ladders.build_well`, `ladders.build_leg`, the pit, spiral and flight builders) pass nothing: none reads a passage value. Calls from outside a corridor (the outdoor dungeon's throat, `well_gaps`, the survey, the tests) pass nothing and see `NO_PASSAGE`.

`context.py` imports only the standard library, so a family module imports `NO_PASSAGE` from it at its top: the one name of ours a mesh module imports at load ([step 467's module style](../S-467-mesh-families/design.md#the-module-style) otherwise stands). `geometry.py` imports `BuildContext`, `PassageContext` and `NO_PASSAGE` on one line after its `from .mesh import ...` lines.

**Why this shape.** The plan's step 4 makes each passage body "a module with one build function that takes the context": an argument is what those bodies take, and threading it now is the part of step 4 that touches every hop, done while no body moves. Keeping the passage on `mb.ctx` instead would keep today's coupling, any function able to read whether a corridor is in flight, under a new name. The build's values can't be an argument without changing a dozen callers that make public calls one at a time, and they live as long as the builder, so they sit on it, once. Step 4 can give `PassageContext` a `build` field if a body needs the hand-offs; nothing in step 3 does.

## How the old names keep working

Only inside the step, for the tasks that run side by side, never past its merge:

- **Task 1** makes `ctx` and, in `__init__`, binds the four hand-off and memo dicts made there to the same objects under their old names (`self._reveals = self.ctx.reveals`, and `_breach_rims`, `_mouth_cache`, `_plane_runs`). Tasks 2 and 3 can then switch readers and writers in any order, and no task but 1 and 6 touches `__init__`. They are mutated in place only (`[k] =`, `.setdefault`), never rebound, so both names always show one dict.
- **Task 5's first commit** makes the `PassageContext` and sets the old six from its fields, the same objects (`self._mouths = passage.mouths`, `self._mouths_done = passage.mouths_done`), keeping today's resets; its later commits switch the readers, then drop the old sets and resets.
- **Lazily made attributes** (`_fall_of`, the three memo pairs, the well gauge) switch writer and readers in one commit each.
- **Task 6** deletes the `__init__` aliases.
- No property or `__getattr__` keeps an old name alive after the step: nothing outside reads one, and a live alias would hide a reader the step missed. The survey script, the one outside caller, is re-pointed in the commit that re-points its reader, `well_gaps` ([`LESSONS.md`](../../../../LESSONS.md), "A move out of `geometry` stops a test's patch reaching the moved code": an attribute a script sets stops reaching a reader that moved the same way, silently).

## What can change the bytes

Each case where state is set, cleared or read at a different moment than it looks:

1. **Material order.** `_corridor_mouths` and `_bridged_wall` register materials (`material_id`) as they compute `_mouths` and `_shaft_wall`; `_seam` and `_shaft_water` do too, as `_emit_route`'s arguments, after. The `PassageContext` must be built where the six were set, its fields in today's order (opening, doors, mouths, a new set, shaft wall, cuts), before the call's arguments are worked out. A different order renumbers materials: every polygon's material and the material list change.
2. **`_mouths` outlives the other four, and `_mouths_done` is never reset.** The loops after `_emit_route` read both; nothing later does. Traced: `_trim_door_ends` takes the local `doors`; `_wrap_reveals`, `_lay_corridor_grid`, `_lay_door_sills`, `_add_corridor_flood`, `_cover_hall`, `_trim_breach_head`, `_add_opening` and `add_junction` read none of the six and call no leg; `_door_runout` and `_door_at` are called only by the legs and `_leg_mouthed`. So a local that lives to `add_corridor`'s end gives the same reads.
3. **Reads with no corridor in flight.** Before a builder's first corridor the six don't exist and readers use their `getattr` defaults: None, `()`, `{}` (None in `_leg_mouthed`, where `not mouths` reads both alike), None, `()`. After one they hold the reset values, the same; the stale `_mouths_done` is read by no one outside its corridor. `NO_PASSAGE` must hold exactly those values. Who reads with none: the outdoor dungeon's throat (`_add_straight_leg`, after the dungeon's corridors), `well_gaps` and the survey (`_add_planned_stair` on a fresh builder), `tests/test_wall_texel.py` and `tests/test_winding_mesh.py` (legs on a fresh builder).
4. **A missed hop.** A function called inside a corridor without `passage` sees `NO_PASSAGE` where it saw the corridor's values, and only the builds that reach that path change: a dug ramp's or a cramped stair's straight leg (`_add_planned_stair` to `_add_straight_leg`, flat to its doors' planes, step 304), a Bridge's shaft walls (`_add_bridge_span`'s `shaft_wall`), a seam's slope share in `_emit_route`, a rough leg's jambs across a frame or breach (`opening`), a leg split at a junction (`cuts`), a mouth's splay. The check's call rule covers every hop; the fresh check counts each reader entered with a live passage over the full list.
5. **Shared objects during the move.** While both names exist they must be one object, never a copy: `_mouths_done.add` through one must show through the other, and `_breach_rims` holds the `Random` that `add_breach_break` draws from.
6. **Lazy defaults.** A field's default must equal the `getattr` default it replaces: `fall_of` `{}`, the three `_key`s None, `well_rec` None, `well_measure` False, `well_last` None. `_cover_hall` calls `mb._covers_of(spec)` before it sets the halls, through the class (a test patches it there): keep the call as it is.
7. **The well gauge.** `well_gaps` and the survey set `_well_measure` and read `_well_last` on a builder they made. Re-pointed apart from `_add_planned_stair`, the gauge would build the well's walls (slower) and find no record: an empty gap map, so every open well's drop reads nothing, silently.
8. **Failure mid-corridor.** No caller catches an exception from `add_corridor` or `build_mesh` and builds on with the same builder, so the old code's stale values after a raise (it has no `finally`) can't be read; the local passage changes nothing there.

## The move order

Each line is one `Move:` commit, `python scripts/equiv.py check --fast` before it:

- **Task 1**: `generators/mesh/context.py`, its part-map line, `scripts/check_context.py`; then `__init__` makes `ctx` with the four aliases, and `geometry.py`'s import line.
- **Task 2** (hand-offs): `_reveals` (rooms 1019, openings 227); `_plane_runs` (rooms 1453, openings 369); `_breach_rims` (openings 624, 640). One commit, or one each.
- **Task 3** (memos): `_mouth_cache` (corridors 81 to 83, openings 398 to 400, 420 to 422); the three pairs in `floors.py`.
- **Task 4** (a planned stair's): `_fall_of` (geo 1159, 1160; shafts 574); then the gauge (stairs 40, 277 to 290; flights 590 to 592; the survey 130 to 132).
- **Task 5** (the passage): (a) `PassageContext` made in `add_corridor`, the old six set from it, the 11 functions given `passage=None` and the 27 calls passing it, every reader still on the old names; (b) the readers switched: `geometry`'s three, then `corridors`, then `openings`, `bridges`, `stairs` (one commit each or together); (c) the old sets and resets dropped from `add_corridor`, its loops reading the local.
- **Task 6**: the `__init__` aliases go; `python scripts/check_context.py` with no part exits 0.

## The check

Task 1 adds `scripts/check_context.py`, which holds [the trace](#the-trace)'s table: each old attribute, its part (`handoffs`, `memos`, `stairs`, `passage`) and its new home (`BuildContext.<field>` or `PassageContext.<field>`), and the 11 passage functions with their modules.

- `python scripts/check_context.py <part>` exits 0 when no file under `generators/`, `analyzer/`, `server/`, `scripts/` (but itself) or `tests/`, nor `main.py`, has an attribute node with one of the part's old names, nor a `getattr`, `setattr`, `hasattr` or `delattr` naming one in a string; an alias line in `MeshBuilder.__init__` is allowed until task 6. It also checks each new home is a field of its class (imported). For `passage` it also checks each of the 11 functions has a `passage` parameter defaulting to None, and every call from one of them, or from `add_corridor`, to another passes `passage=` (an AST read of `geometry.py` and `generators/mesh/`). It names what fails.
- `python scripts/check_context.py` with no part checks all four and also: `MeshBuilder.__init__` sets only the store and `ctx`; no method of `MeshBuilder` sets `self.<name>`, and no code under those folders sets `mb.<name>` (nor `setattr` on a builder), for a name outside the store and `ctx`; `generators/mesh/context.py` imports only the standard library; `NO_PASSAGE`'s containers are read-only. Exit 0 is the step's own "done", and the phase's "no per-corridor attribute set on it" check, naming what may stay.
- Exits 1 when something fails, 2 for a part it doesn't know, as `check_mesh.py` and `check_shapes.py` do. The AST reads come first; the repo is imported only for the field checks, so a broken import shows as one line.

[`scripts/check_mesh.py`](../../../../../scripts/check_mesh.py) is unchanged: no method moves, and its 16 staying methods still stay.

## Running the tasks side by side

Tasks 2 to 5 touch disjoint lines of every shared file, and task 1 makes everything they would share (the module, the check, the part-map line, `geometry.py`'s import line and the `__init__` aliases):

| File | Task 2 | Task 3 | Task 4 | Task 5 |
|---|---|---|---|---|
| `geometry.py` | — | — | 1158 to 1160 (`_shaft_water`) | 1017 to 1110 (`add_corridor`), 1218 to 1385 (`_emit_route`, `_add_leg`, `_leg_mouthed`) |
| `mesh/openings.py` | 217 to 230, 353 to 372, 580 to 645 | 394 to 422 | — | 449 to 458, the top import |
| `mesh/corridors.py` | — | 77 to 83 | — | 209 to 640, the top import |
| `mesh/stairs.py` | — | — | 29 to 45, 270 to 295 | 144 to 180, the top import |
| others | `mesh/rooms.py` 1019, 1453 | `mesh/floors.py` 27 to 33, 222 to 245 | `shafts.py` 574, `shapes/flights.py` 590 to 592, the survey | `mesh/bridges.py` 34 to 80 |

- **One step branch.** The lead makes `agent/s470` from master; task 1 runs on it; each of tasks 2 to 5 runs in a worktree forked from it after task 1 (`./scripts/new-worktree.ps1 -Branch agent/s470-<part> -BaseBranch agent/s470`), and the lead merges it back into `agent/s470`, never into master. Task 6 runs on the step branch after all four.
- **One wave**, at most three quick tiers at once (about 6.7 GB each): task 5, the longest, with 2 and 3; task 4 when one of them is in. The lead merges them into the step branch in task order, running `python scripts/equiv.py check --fast` after each merge.
- **The batch.** When task 6 is in, the lead runs the full corpus, the gate tier and the full tier on the step branch's tip under the heavy lock, then merges it into master and pushes.

## The proof

- `python scripts/equiv.py check --fast` before every `Move:` commit, with no re-record and no warning that the list took over 15% longer than recorded. A difference is a bug in the move. If splitting the move once into smaller `Move:` commits doesn't find it, the task stops and reports ([rule 8](../../../../REARCHITECTURE.md#rules-for-the-whole-plan)); this step has no `Behaviour:` commit.
- `python scripts/check_commits.py` over the task's commits finds none bad (the hook runs it too).
- `python -c "import generators.geometry"` and `python -c "import generators.mesh.context"` in a fresh process after each task: `geometry` now loads `mesh.context` at its top.
- The tests that build a corridor or call a leg on a fresh builder (`tests/test_wall_texel.py`, `test_winding_mesh.py`, `test_rough_corridors.py`, `test_wind_route_mesh.py`, `test_transition_mesh.py`, `test_covered_floors.py`, `test_stair_geometry.py`, `test_well_drop_survey.py`) run in the quick tier; the well gauge's two run alone at the end of task 4.
- At the end, the full corpus under the heavy lock (`python scripts/heavy.py run -- python scripts/equiv.py check`), by the lead before the merge and again by the fresh check after it.
