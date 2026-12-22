# Archive — S-470 An explicit build context

## What landed

## Decisions

- Task 1: `check_context.py` allows an old name only as `self.<old> = self.ctx.<field>` in `MeshBuilder.__init__` (task 6 drops those; the no-part run still names them). Its builder scan takes `self` in `MeshBuilder`'s methods, `mb` and any name bound to `MeshBuilder(...)` as a builder, and leaves the 20 old names to the parts. `getattr`-like reads include attribute calls such as `monkeypatch.setattr`.
- Task 2: the two continuation lines under `mb.ctx.plane_runs.setdefault(` (rooms) and `mb.ctx.breach_rims[...] = (` (openings) are re-aligned to their brackets, as the card's first item says; the line breaks stay, so the diff is 9 lines, not the Pitfall's two.
- Task 3: the memos moved in one `Move:` commit (`_mouth_cache` and the three `floors.py` pairs together); the card's line numbers matched the code. The `floors.py` reads drop their `getattr(..., None)` for a plain `mb.ctx.<x>_key` read, since every caller is a `MeshBuilder` and each `_key` field defaults to None.

## Follow-ups

## Notes
