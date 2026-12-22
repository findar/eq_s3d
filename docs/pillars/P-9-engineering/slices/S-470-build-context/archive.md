# Archive — S-470 An explicit build context

## What landed

## Decisions

- Task 1: `check_context.py` allows an old name only as `self.<old> = self.ctx.<field>` in `MeshBuilder.__init__` (task 6 drops those; the no-part run still names them). Its builder scan takes `self` in `MeshBuilder`'s methods, `mb` and any name bound to `MeshBuilder(...)` as a builder, and leaves the 20 old names to the parts. `getattr`-like reads include attribute calls such as `monkeypatch.setattr`.
- Task 5: only the readers of a passage field normalise (`if passage is None: passage = NO_PASSAGE`): `_emit_route`, `_add_leg`, `_leg_mouthed`, `_add_rough_leg`, `_add_winding_leg`, `_door_runout`, `_door_at`, `_add_bridge_span`. The pass-through ones (`_add_straight_leg`, `_add_bridge_leg`, `_add_planned_stair`) hand `passage` on as given, so `stairs.py` gains no import (its `Owns` covers only the signature and the two calls). Over the fast list every one of the 11 is entered with a live passage; the calls with none are the well gauge's `_add_planned_stair` and the outdoor throat's straight leg.

## Follow-ups

## Notes
