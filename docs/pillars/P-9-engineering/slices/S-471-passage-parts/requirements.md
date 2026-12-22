# Requirements — S-471 Passage parts (roadmap step 471)

> **STATUS: roadmap step 471, drafted 2026-12-22 for the lead to open once [step 470](../S-470-build-context/tasks.md) closes.**
> Serves: Priority 0; G-5
> Task index: [`tasks.md`](tasks.md) (card format). Design: [`design.md`](design.md). Decisions: [`archive.md`](archive.md). Pillar: [P-9 Engineering](../../PLAN.md).

## Introduction

The fourth step of [phase 5](../../../../REARCHITECTURE.md#phase-5-split-meshbuilder) of the re-architecture, "Passage bodies and modifiers as modules". It follows [step 467](../S-467-mesh-families/tasks.md) (the builder's methods by family into `generators/mesh/`), [step 468](../S-468-shapes/tasks.md) (the shared planners into `generators/shapes/`) and [step 470](../S-470-build-context/tasks.md) (a `BuildContext` on the builder as `mb.ctx`, and a `PassageContext` passed down the corridor funnel as `passage`).

A passage is a body plus modifiers. Today the code that builds one is spread over the funnel in [`generators/geometry.py`](../../../../../generators/geometry.py) (`add_corridor`, `_emit_route`, `_add_leg` and four helpers), two family modules that each hold several parts ([`generators/mesh/corridors.py`](../../../../../generators/mesh/corridors.py): the straight, rough and winding legs, the bend squares, the junction and the end wall; [`generators/mesh/openings.py`](../../../../../generators/mesh/openings.py): mouths, door trims, reveals, the frame and breach opening and the hidden wall), and parts of [`generators/mesh/stairs.py`](../../../../../generators/mesh/stairs.py) and [`generators/mesh/bridges.py`](../../../../../generators/mesh/bridges.py). Several parts also sit inline in the funnel: a Seam's split, a junction's split, a planned stair's layout call, a mouth's close and the frame's jamb line. This step gives each part its own module in a new package, `generators/mesh/passage/`, behind the funnel that exists, and leaves the funnel only ordering the parts. Every commit is a `Move:`: no build changes.

The funnel keeps what [phase 5](../../../../REARCHITECTURE.md#phase-5-split-meshbuilder) says it keeps: the order of the parts, the carry-leg rule, the looks either side of a Seam and the bend squares. Each part's module has the functions the funnel calls; [`design.md`](design.md#the-layout) lists them. After this step phase 5 stops, so phase 4d's steps 2 to 8 can run (the owner's second stopping point in the phase).

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-471-req-1"></a>S-471-Req-1 | Each passage part's code lives in its module under `generators/mesh/passage/`, as [`design.md`](design.md#the-layout)'s table says: every function the table lists is defined once, in that module, and nowhere else in `generators/geometry.py` or `generators/mesh/`. `python scripts/check_passage.py` exits 0 | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-471-req-2"></a>S-471-Req-2 | Every build comes out byte for byte as before: the fast corpus before every commit, the full corpus at the end, with no re-record | [P-9-Req-1](../../PLAN.md#p-9-req-1) |
| <a id="s-471-req-3"></a>S-471-Req-3 | The funnel (`add_corridor`, `_emit_route`, `_add_leg`, in `generators/mesh/passage/route.py`) holds no part's code: it calls only the parts' functions, the shared planners and the builder's `material_id`, in today's order, reads no field of `passage` and touches no polygon or vertex. `python scripts/check_passage.py route` exits 0 | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-471-req-4"></a>S-471-Req-4 | Each function made from the funnel's inline code that reads a corridor's values, or calls one that does, takes `passage=None` and passes it on; `python scripts/check_context.py` exits 0 with them in its table | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-471-req-5"></a>S-471-Req-5 | The fast list's build time stays within 15% of its recorded time (the plan's speed guard) | [P-9-Req-4](../../PLAN.md#p-9-req-4) |
| <a id="s-471-req-6"></a>S-471-Req-6 | No name a test or script reads goes ([rule 6](../../../../REARCHITECTURE.md#rules-for-the-whole-plan)): every `MeshBuilder` member at the step's start resolves at its end, the moved ones to their new module's function. The tests' patches still reach the moved code: it calls the builder's methods through `mb.` (the class patches on `add_corridor`, `_add_breach_rim`, `_add_breach_spill`, `_lay_door_sills`, `_covers_of`) and reads `generators.geometry`'s names inside its bodies (the patches on `geometry.well_pick`) | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-471-req-7"></a>S-471-Req-7 | The part map places every new module in the `generators` part beside the other `generators.mesh` lines; the known list gains no line. `generators/mesh/corridors.py` and `generators/mesh/openings.py`, emptied by the moves, are deleted in a commit of their own ([rule 4](../../../../REARCHITECTURE.md#rules-for-the-whole-plan)) | [P-9-Req-7](../../PLAN.md#p-9-req-7) |

## Held files

While phase 5 runs, only its tasks edit these (the lead names them in [`AGENTS.md`](../../../../../AGENTS.md), "The re-architecture", at integration): `generators/geometry.py`, `generators/room_layouts.py`, `generators/room_features.py`, `generators/mesh/` and `generators/shapes/`. This step edits `geometry.py` and `generators/mesh/` (adding `generators/mesh/passage/`); not `room_layouts.py`, `room_features.py` or `generators/shapes/`.

Outside the hold it edits only [`scripts/parts.toml`](../../../../../scripts/parts.toml) (the new modules' lines, and the two deleted ones'), [`scripts/check_mesh.py`](../../../../../scripts/check_mesh.py) and [`scripts/check_context.py`](../../../../../scripts/check_context.py) (where they look for a moved function), and adds `scripts/check_passage.py`. It edits none of the files phase 4d's later steps will hold (`generators/semantics.py`, `districts.py`, `liquid_looks.py`, `ladder.py`, `ai/schema.py`, `styles/texture_recipes.json`), nor [`generators/ladders.py`](../../../../../generators/ladders.py), [`generators/shafts.py`](../../../../../generators/shafts.py), [`generators/shapes/flights.py`](../../../../../generators/shapes/flights.py) or [`scripts/well_drop_survey.py`](../../../../../scripts/well_drop_survey.py), which call a moved function through its builder alias. One moved function reads two names from phase 4d's files (`_shaft_water`: `liquid_looks.fall_material`, `semantics.FLOOD_MATERIAL`); it reads them inside its body, as today, from `generators/mesh/passage/stair.py` instead of `geometry.py`, both held by phase 5.

## Not in this step

- A stored corridor kind, a registry of bodies, or a shared signature for them. The dispatch stays an explicit, ordered chain in `_emit_route` and `_add_leg` ([`design.md`](design.md#where-the-plan-and-the-code-differ)).
- Taking the modifiers that live inside a body out of it: a mouth's splay and a frame's or breach's jamb line inside the rough and winding legs, and each body's flat run-out to its doors. They move with their body ([`design.md`](design.md#where-the-plan-and-the-code-differ)).
- The planned stair's pieces (flights, lanes, the spiral in `mesh/stairs.py`; the pit ramp in `mesh/pits.py`), the water column (`shafts.py`) and the ladder's mesh (`ladders.py`): each is already a module `_add_planned_stair` or the funnel calls.
- The corridor passes that belong to other families: the corridor's floor grid, its door sills and its cover (`mesh/floors.py`) and its flood (`mesh/liquids.py`). `add_corridor` still calls them in today's order.
- A drop's sill: the room builds it (`mesh/rooms.py`, the wall under a drop's door), not the passage.
- New names for the moved functions (a `build` in each module), new fields on `PassageContext`, or the funnel's arguments (route, Seam, bridge plan, shaft, ladder, winds, path) joining it. [Rule 1](../../../../REARCHITECTURE.md#rules-for-the-whole-plan): move, don't rewrite.
- Feature kinds as a table, a feature's stored form, scene types and stage hand-offs: phase 5's steps 5 to 9, after phase 4d's steps 2 to 8.
