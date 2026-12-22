# Requirements — S-468 Shapes (roadmap step 468)

> **STATUS: roadmap step 468, drafted 2026-12-22 for the lead to open.**
> Serves: Priority 0; G-5
> Task index: [`tasks.md`](tasks.md) (card format). Design: [`design.md`](design.md). Decisions: [`archive.md`](archive.md). Pillar: [P-9 Engineering](../../PLAN.md).

## Introduction

The second step of [phase 5](../../../../REARCHITECTURE.md#phase-5-split-meshbuilder) of the re-architecture, "Shared geometry goes to `shapes`". It follows [step 467](../S-467-mesh-families/tasks.md), which moved `MeshBuilder`'s methods into one module per family under `generators/mesh/`.

What step 467 left in [`generators/geometry.py`](../../../../../generators/geometry.py) is mostly planning, not mesh: how a planned stair lies on its route (with its spirals, pit ramps and wells), where a Bridge's deck runs, where a corridor cuts a room's wall, and the route helpers the layout, the gate and the exporters call on `MeshBuilder` as if it were a library. The walk gate imports ten names from `geometry` for these, three of them private. The part map ([`scripts/parts.toml`](../../../../../scripts/parts.toml)) already has a `shapes` part for "geometry both the generator and the gate need", which may import only `model` and `scene`. This step moves the planners into a new package in that part, `generators/shapes/`, and builds there the one classifier that names a passage's worked-out shape, so the Sidecar and the maps read one answer. Every commit is a `Move:`: no build changes.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-468-req-1"></a>S-468-Req-1 | Each name in [`design.md`](design.md#what-moves-where)'s table is defined in its `generators/shapes/` module and nowhere else; `python scripts/check_shapes.py` exits 0 | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-468-req-2"></a>S-468-Req-2 | Every build comes out byte for byte as before: the fast corpus before every commit, the full corpus at the end, with no re-record | [P-9-Req-1](../../PLAN.md#p-9-req-1) |
| <a id="s-468-req-3"></a>S-468-Req-3 | Every name a module, script or test reaches on `generators.geometry`, `MeshBuilder`, `generators.builder`, `generators.shafts`, `generators.topology.embed` or `analyzer.traverse` still resolves to the same object until phase 5's last re-export commit ([rule 6](../../../../REARCHITECTURE.md#rules-for-the-whole-plan)); every test or script patch of a moved name still changes what reads it | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-468-req-4"></a>S-468-Req-4 | The fast list's build time stays within 15% of its recorded time (the plan's speed guard) | [P-9-Req-4](../../PLAN.md#p-9-req-4) |
| <a id="s-468-req-5"></a>S-468-Req-5 | One classifier, `passage_shape` in `generators/shapes/passages.py`, names a corridor's worked-out shape; the Sidecar's connector record and the stair marks both maps draw take their labels from it, and no build changes | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-468-req-6"></a>S-468-Req-6 | The part map places every new module in `shapes`. The walk gate imports from `generators.geometry` only `mouth_strips`, and no private name. The known list loses the lines that existed only for moved names and gains only the two knots [`design.md`](design.md#the-part-map) names | [P-9-Req-7](../../PLAN.md#p-9-req-7) |

## Held files

While phase 5 runs, only its tasks edit these (the lead names them in [`AGENTS.md`](../../../../../AGENTS.md), "The re-architecture", at integration): `generators/geometry.py`, `generators/room_layouts.py`, `generators/room_features.py`, `generators/mesh/` (the phase's) and `generators/shapes/` (new in this step). This step edits only `geometry.py` of the first three.

It also edits, a few lines each, files outside the phase's hold: `generators/builder.py` (the classifier's source), `analyzer/traverse.py`, `generators/routing.py`, `generators/sqlexport.py`, `generators/eqmap.py` (their imports), `generators/shafts.py` and `generators/topology/embed.py` (a constant each, and `shaft_fits`, imported back), and the tests and script that patch moved names. Each task's `Owns` names its lines.

## Not in this step

- The build context and passage bodies and modifiers as modules: steps 3 and 4. The corridor funnel (`add_corridor`, `_emit_route`, `_add_leg` and the rest) stays on `MeshBuilder`.
- A room's mouths and raced doors (`room_mouths`, `mouth_strips`, `door_flare`, `room_doors` and their draws). They read race rules (`semantics`) and the layout's corner margin, so in `shapes` they would add two knots for one gate import; they stay in `geometry.py` ([`design.md`](design.md#where-the-plan-and-the-code-differ)).
- Switching the gate, edits, the layout or decor to the classifier. It is made available; each takes it when next touched ([`design.md`](design.md#what-reads-the-label)).
- Renaming the moved names (their leading underscores stay) and removing geometry's re-exports and `MeshBuilder`'s alias lines: phase 5's last re-export commit.
- Any change to how a stair, bridge or door is planned ([rule 1](../../../../REARCHITECTURE.md#rules-for-the-whole-plan): move, don't rewrite).
