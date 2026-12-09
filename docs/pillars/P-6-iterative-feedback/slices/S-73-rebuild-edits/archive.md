# Archive — S-73 Rebuild and edits

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `set_topology` replans with a loop control in the layout (`ZonePlan.topology`, `shape_topology`, `trim_topology`) | `eeb8719e`, `e1e05dd6` |
| 2 | The shell key reads the regions; a moved shaft keeps its water (`layout.move_shaft_regions`) | `68b77187` |
| 3 | Acceptance: [step 73](../../../../acceptance/S-73-rebuild-edits.md) | `187a22d2` |

## Decisions

1. **Rebuild and edits is step 73** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **Topology is a plan field the layout reads (task 1).** `ZonePlan.topology`: "" or `branching` is the engine's graph as drawn, `linear` a spanning tree, `looped` more loops (`generators/layout.py` `shape_topology`, `trim_topology`, `LayoutGenerator._looped`: the same draw laid out again with more spare loops until it ends with more than as drawn). `set_topology {shape | delta}` replans at the parent's seeds like `set_verticality`; "fewer loops" steps back one along linear, branching, looped. Task 1's Owns widened to `ai/schema.py`, `ai/expand.py` (one line), `generators/layout.py` and `tests/test_edit_interpreter.py`, `tests/test_edits.py`: the card's goal needs the field and the control.
3. **P-6-2 was already fixed by step 50** (`rebuild.replay`; `tests/test_edits_rebuild.py`), verified on this branch (task 2). The shell key holds the spec's regions (P-2-17); a moved water column's region is rebuilt over its new stairwell, measured against the spec the edit started from, so an unmoved spec keeps its regions byte for byte (`layout.move_shaft_regions`, P-2-23).

## Follow-ups

- Small zones often have no room for a new loop (5-room graph dungeons, seeds 1-6: none): `more loops` then builds the same zone with a `topology_unchanged` warning, as a new version.
- An outdoor dungeon refuses `set_topology`: its layout runs under the hill (`generators/outdoor_dungeon.py`), which doesn't pass the plan's topology.
- The prompt planner's topology words still pick a rule set (step 58), not the new `topology` field.
