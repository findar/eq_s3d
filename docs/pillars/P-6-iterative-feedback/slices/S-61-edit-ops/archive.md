# Archive — S-61 More edit ops

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Three edit ops: Add_region and remove_region edit ops; Set_verticality replans at the parent's seeds | `a03c28e7`, `46bf990e` |
| 2 | Acceptance section: Acceptance file for the region and verticality edits | `0d529b54` |
| 3 | The look: dropped 2026-12-21: its problem is open item P-6-52 | — |

## Decisions

1. **More edit ops is step 61**. Opened from open items whose files no step in flight owns.
2. **`set_topology` stays "not yet supported"; `set_verticality` replans in the server** (the lead, 2026-11-30). The saved spec has no plan, so a verticality edit sets the request's `verticality` (`EditResult.plan`) and the server plans again at the parent's seeds, replaying its kept edits. Topology has no plan field and no loop control in the layout (`generators/layout.py`, step 38's), so it waits.
3. **Water floods a whole room, lava and ice are a pool** (`semantics._add_room_region`, the semantic pass's own rule). Water adds `liquid_water` and the surface mesh, so it builds in full; lava and ice build from the saved stages. Region ops are lasting ops (replayed by a `rooms_seed` rebuild); verticality rides in the request.

## Follow-ups

- `set_topology` still answers "not yet supported": it needs a topology field on the plan and a loop control in the layout ([P-6-1](../../OPEN.md#p-6-1), beside `add_room` and `remove_room`).
