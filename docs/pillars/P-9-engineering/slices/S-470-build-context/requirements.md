# Requirements — S-470 An explicit build context (roadmap step 470)

> **STATUS: roadmap step 470, drafted 2026-12-22 for the lead to open.**
> Serves: Priority 0; G-5
> Task index: [`tasks.md`](tasks.md) (card format). Design: [`design.md`](design.md). Decisions: [`archive.md`](archive.md). Pillar: [P-9 Engineering](../../PLAN.md).

## Introduction

The third step of [phase 5](../../../../REARCHITECTURE.md#phase-5-split-meshbuilder) of the re-architecture, "An explicit build context". It follows [step 467](../S-467-mesh-families/tasks.md), which moved `MeshBuilder`'s methods into one module per family under `generators/mesh/`, and [step 468](../S-468-shapes/tasks.md), which moved the shared planners to `generators/shapes/`.

While a build runs, the builder carries state that is not the mesh. `add_corridor` sets six values on it before it builds a passage and resets most of them after; the legs, bends, bridges and stairs it calls read them back off the builder with `getattr`, so what a leg sees depends on whether a corridor happens to be in flight. A room leaves three more for the corridors and the breaks that follow it, and eleven others are memos, a water column's falling-water materials and the open-well gauge, each set lazily with `getattr` defaults. This step makes that state explicit: one `BuildContext` the builder makes when it is made (`mb.ctx`), holding everything a build keeps across calls, and one `PassageContext` per corridor, made by `add_corridor` and passed as an argument, `passage`, to every function of the passage funnel that reads it. [Step 4](../../../../REARCHITECTURE.md#phase-5-split-meshbuilder) then makes the bodies and modifiers modules that take that context. Every commit is a `Move:`: no build changes.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-470-req-1"></a>S-470-Req-1 | No code reads or writes any of the 20 builder attributes in [`design.md`](design.md#the-trace)'s trace: their values live on `BuildContext` (`mb.ctx`) or `PassageContext` (`passage`), as its table says. `MeshBuilder`'s instance attributes are the mesh store and `ctx`, all made in `__init__`. `python scripts/check_context.py` exits 0 | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-470-req-2"></a>S-470-Req-2 | Every build comes out byte for byte as before: the fast corpus before every commit, the full corpus at the end, with no re-record | [P-9-Req-1](../../PLAN.md#p-9-req-1) |
| <a id="s-470-req-3"></a>S-470-Req-3 | Each function of the passage funnel that read a corridor's values takes a `passage` parameter, and every call to one of them from another passes it on; a call from outside a corridor (the outdoor dungeon's throat, the open-well gauge, the tests) passes none and sees the empty passage, the values it saw before | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-470-req-4"></a>S-470-Req-4 | The fast list's build time stays within 15% of its recorded time (the plan's speed guard) | [P-9-Req-4](../../PLAN.md#p-9-req-4) |
| <a id="s-470-req-5"></a>S-470-Req-5 | No test or script is left setting or reading an old attribute: the one that does today ([`scripts/well_drop_survey.py`](../../../../../scripts/well_drop_survey.py), the well gauge) is re-pointed in the same commit as its reader, and every test that builds a corridor or calls a leg passes unchanged | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-470-req-6"></a>S-470-Req-6 | The part map places the new module, `generators.mesh.context`, with the other `generators.mesh` modules; it imports only the standard library, and the known list gains no line | [P-9-Req-7](../../PLAN.md#p-9-req-7) |

## Held files

While phase 5 runs, only its tasks edit these (the lead names them in [`AGENTS.md`](../../../../../AGENTS.md), "The re-architecture", at integration): `generators/geometry.py`, `generators/room_layouts.py`, `generators/room_features.py`, `generators/mesh/` and `generators/shapes/`. This step edits `geometry.py`, `generators/mesh/` (and adds `mesh/context.py`) and one function of `generators/shapes/flights.py`; not `room_layouts.py` or `room_features.py`.

It also edits, a few lines each, files outside the phase's hold: [`generators/shafts.py`](../../../../../generators/shafts.py) (one read of the falling-water map), [`scripts/well_drop_survey.py`](../../../../../scripts/well_drop_survey.py) (its copy of the well gauge), [`scripts/parts.toml`](../../../../../scripts/parts.toml) (one line), and adds `scripts/check_context.py`. It edits none of the files phase 4d's later steps will hold (`generators/semantics.py`, `districts.py`, `liquid_looks.py`, `ladder.py`, `ai/schema.py`, `styles/texture_recipes.json`), nor `generators/ladders.py`. Each task's `Owns` names its lines.

## Not in this step

- Passage bodies and modifiers as modules: step 4. The funnel (`add_corridor`, `_emit_route`, `_add_leg`, `_leg_mouthed`, `_seam`, `_shaft_water`, `_bridged_wall`, `_ladder_leg`) stays on `MeshBuilder` as [`scripts/check_mesh.py`](../../../../../scripts/check_mesh.py) lists it; no method moves.
- The values `add_corridor` hands to `_emit_route` as arguments today (the route, the seam, the bridge plan, the shaft, the ladder, the winds and path). They are already explicit; step 4 decides whether they join the passage context.
- The mesh store (`vertices`, `polygons`, `materials`, `_material_index`, `_uv_scale`) and the class attribute `_EDGE_SIDE`: step 8 (scene types).
- Merging the memos or changing their keys (each stays keyed as it is, by `id(spec)`), giving the well gauge its own object, or any change to what a corridor reads ([rule 1](../../../../REARCHITECTURE.md#rules-for-the-whole-plan): move, don't rewrite).
