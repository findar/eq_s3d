# 15 — A fresh session checks the step

Index entry: [`tasks.md`](../tasks.md) task 15.

## Goal
A session that did none of tasks 1 to 14 checks [S-471-Req-1](../requirements.md#s-471-req-1) to [S-471-Req-7](../requirements.md#s-471-req-7) itself, on master after the step branch's merge, over the step's range (from the merge's first parent to master). Phase 5 does not close here: its own "Done when" is checked after its last step, which comes after phase 4d's steps 2 to 8.

## Done when
- [x] Each line has its command and result in [`archive.md`](../archive.md) "Notes":
  - the full corpus with no re-record, in time: `python scripts/heavy.py run -- python scripts/equiv.py check`;
  - `python scripts/check_passage.py` exits 0; `python scripts/check_context.py` exits 0 with all six made functions found; `python scripts/check_mesh.py` exits 0 with 8 methods staying; `python scripts/check_shapes.py` exits 0;
  - `python scripts/check_parts.py` is clean, its known list unchanged from the step's start;
  - `python scripts/check_commits.py <start>..master` finds no bad commit, and every code commit of tasks 1 to 14 is a `Move:`; `mesh/corridors.py` and `mesh/openings.py` are deleted in a commit of their own;
  - one merge into master for tasks 1 to 14 (`git log --merges --first-parent <start>..master`);
  - the Pages smoke passes (the Pages workflow on GitHub for the merge).
- [x] The lead's batch gate and full runs are green, or their failures are known ones.

## Pitfalls
- Read the moves, not only the checks. Compare every moved function with its form at the step's start (an AST script in `F:\Dev Projects\eq_s3d-scratch\s471check\`), allowing only: `self` as `mb`, a relative import one dot deeper, re-aligned continuation lines, and a call to a moved sibling through `mb.`. Compare each made function's body with the inline lines it replaced ([the new functions](../design.md#the-new-functions)), allowing only `self.` as `mb.`, the `passage` line, and `return True`/`return False` where the inline code had `continue`/`return`/fell through. Any other difference is a finding, even with the corpus the same.
- Check the fall-throughs by hand ([what can change the bytes](../design.md#what-can-change-the-bytes), case 2): `build_stair` False exactly when `_layout_stair` gave None; `seam_route` True exactly when the old branch returned; `split_at_junction` True exactly when the old loop returned.
- Use task 2's reach count (in [`archive.md`](../archive.md) and its commit) and run it again over the full list: name each part no full-list build reaches; for those the corpus proves nothing, so run their card's tests alone (`-n 0`) and read the AST comparison twice.
- Prove the patches still reach ([`LESSONS.md`](../../../../../LESSONS.md), "A move out of `geometry` stops a test's patch reaching the moved code"): a spy on `geometry.well_pick` is called by a planned stair with no shaft; spies on `MeshBuilder._add_breach_rim`, `._add_breach_spill`, `.add_corridor` and `._lay_door_sills` are called by a build that reaches them. Run `tests/test_stair_geometry.py`, `tests/test_well_drop_survey.py`, `tests/test_transition_rules.py`, `tests/test_covered_floors.py` and `tests/test_outdoor_dungeon_throat.py` alone (`-n 0`), and `shapes.flights.well_gaps` for a corpus Switchback gives the same map as at the step's start.
- Check no name left `MeshBuilder`: every name it had at the step's start (`dir(MeshBuilder)` from `git show`, in its own process) is still an attribute, the same function as its module's.
- Delete the scratch folder when done.

## Result
✔ checked on master `2321b132` · corpus 47 of 47 (219 s against 216 s), the checks clean, no defect; batch over `2321b132`: gate 887 passed; full 8272 passed, 7 failed (6 MemoryError under another worktree's load, and the known y7 timing test), all 7 pass alone
