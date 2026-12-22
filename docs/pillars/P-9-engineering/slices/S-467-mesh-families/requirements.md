# Requirements — S-467 Mesh families (roadmap step 467)

> **STATUS: roadmap step 467, drafted 2026-12-21 for the lead to open.**
> Serves: Priority 0; G-5
> Task index: [`tasks.md`](tasks.md) (card format). Design: [`design.md`](design.md). Decisions: [`archive.md`](archive.md). Pillar: [P-9 Engineering](../../PLAN.md).

## Introduction

The first step of [phase 5](../../../../REARCHITECTURE.md#phase-5-split-meshbuilder) of the re-architecture, "Moves by family". The owner opened phase 5 on 2026-12-21, after the plan's first stopping point ([step 466](../S-466-texture-packs/tasks.md)).

Today every piece of a dungeon's mesh is a method of one class, `MeshBuilder` in [`generators/geometry.py`](../../../../../generators/geometry.py): 122 methods over about 5,700 lines of a 10,362-line file. Changing how a pit ramp or a breach is built means working inside that file. This step moves the methods into one module per family under a new package, `generators/mesh/`, as plain functions that take the builder first, as [`generators/ladders.py`](../../../../../generators/ladders.py) and [`generators/shafts.py`](../../../../../generators/shafts.py) already do. Every commit is a `Move:`: no build changes.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-467-req-1"></a>S-467-Req-1 | Each family's mesh code is one module in `generators/mesh/`, as functions that take the builder first. `MeshBuilder` keeps a body only for the methods [`design.md`](design.md#what-stays-on-meshbuilder) lists as staying; `python scripts/check_mesh.py` names any other | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-467-req-2"></a>S-467-Req-2 | Every build comes out byte for byte as before: the fast corpus before every commit, the full corpus at the end, with no re-record | [P-9-Req-1](../../PLAN.md#p-9-req-1) |
| <a id="s-467-req-3"></a>S-467-Req-3 | Every name a module, script or test reaches on `generators.geometry` or on a builder still works, including the tests that patch one, until phase 5's last re-export commit ([rule 6](../../../../REARCHITECTURE.md#rules-for-the-whole-plan)) | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-467-req-4"></a>S-467-Req-4 | The fast list's build time stays within 15% of its recorded time (the plan's speed guard) | [P-9-Req-4](../../PLAN.md#p-9-req-4) |
| <a id="s-467-req-5"></a>S-467-Req-5 | The part map places every new module, and its list of known bad imports gets no new line | [P-9-Req-7](../../PLAN.md#p-9-req-7) |

## Held files

While phase 5 runs, only its tasks edit these (the lead names them in [`AGENTS.md`](../../../../../AGENTS.md), "The re-architecture", at integration):
`generators/geometry.py`, `generators/room_layouts.py`, `generators/room_features.py` (the whole phase's), and `generators/mesh/` (new in this step). This step edits only `geometry.py` of the three. Before the phase opens, the owner tells the other sessions (liquids, the rules format) that these files are held ([rule 2](../../../../REARCHITECTURE.md#rules-for-the-whole-plan)).

## Not in this step

- Shared geometry to `shapes` (the planners and helpers other parts call as a library, and the one passage-shape classifier): [step 2](../../../../REARCHITECTURE.md#phase-5-split-meshbuilder).
- The build context (the per-corridor values `add_corridor` keeps on the builder) and passage bodies and modifiers as modules: steps 3 and 4. The corridor funnel stays on `MeshBuilder` here ([`design.md`](design.md#what-stays-on-meshbuilder)).
- Feature kinds as a table, a stored feature form, and `place`: steps 5 to 7.
- Scene types in place of `core.ter` types, and the stage hand-offs: steps 8 and 9.
- Removing the alias lines this step leaves on `MeshBuilder`, and renaming the moved functions: phase 5's last re-export commit, with the test calls and patches rewritten.
- Any change to how a mesh is built ([rule 1](../../../../REARCHITECTURE.md#rules-for-the-whole-plan): move, don't rewrite).
