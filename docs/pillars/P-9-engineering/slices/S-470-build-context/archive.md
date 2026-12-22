# Archive — S-470 An explicit build context

## What landed

## Decisions

- Task 1: `check_context.py` allows an old name only as `self.<old> = self.ctx.<field>` in `MeshBuilder.__init__` (task 6 drops those; the no-part run still names them). Its builder scan takes `self` in `MeshBuilder`'s methods, `mb` and any name bound to `MeshBuilder(...)` as a builder, and leaves the 20 old names to the parts. `getattr`-like reads include attribute calls such as `monkeypatch.setattr`.
- Task 2: the two continuation lines under `mb.ctx.plane_runs.setdefault(` (rooms) and `mb.ctx.breach_rims[...] = (` (openings) are re-aligned to their brackets, as the card's first item says; the line breaks stay, so the diff is 9 lines, not the Pitfall's two.
- Task 4: two `Move:` commits, the falls then the gauge (writer and readers of each together); every `getattr(mb, "_well_*"/"_fall_of", default)` became a plain `mb.ctx.<field>` read, the fields' defaults being the old ones. The card's `_shaft_water` lines are 1155 and 1156 in the code, not 1159 and 1160. The fast corpus can't show the gauge, so it was proved by `well_gaps` on five open-well towers and `well_drop_survey.py --seeds 3 --races kobold,ogre --json` (229 rows), the same before and after (commit message).

## Follow-ups

## Notes
