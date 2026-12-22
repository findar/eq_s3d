# 7 — A fresh session checks the step

Index entry: [`tasks.md`](../tasks.md) task 7.

## Goal
A session that did none of tasks 1 to 6 checks [S-470-Req-1](../requirements.md#s-470-req-1) to [S-470-Req-6](../requirements.md#s-470-req-6) itself, on master after the step branch's merge, over the step's range (from the merge's first parent to master). Phase 5 does not close here: its own "Done when" is checked after its last step.

## Done when
- [x] Each line has its command and result in [`archive.md`](../archive.md) "Notes":
  - the full corpus with no re-record, in time: `python scripts/heavy.py run -- python scripts/equiv.py check`;
  - `python scripts/check_context.py` exits 0; `python scripts/check_mesh.py` exits 0 with 16 methods staying; `python scripts/check_shapes.py` exits 0;
  - `python scripts/check_parts.py` is clean, its known list unchanged from the step's start;
  - `python scripts/check_commits.py <start>..master` finds no bad commit, and every code commit of tasks 1 to 6 is a `Move:`;
  - one merge into master for tasks 1 to 6 (`git log --merges --first-parent <start>..master`);
  - the Pages smoke passes (the Pages workflow on GitHub for the merge).
- [x] The lead's batch gate and full runs are green, or their failures are known ones.

## Pitfalls
- Read the moves, not only the checks. Compare every function the step edited with its form at the step's start (an AST script in `F:\Dev Projects\eq_s3d-scratch\s470check\`), allowing only: an old attribute read as its `mb.ctx` or `passage` field (the trace's table), the `passage=None` parameter, the `if passage is None: passage = NO_PASSAGE` line, `passage=passage` on the 27 calls, `add_corridor`'s context made in place of the six sets and its resets gone, and the `__init__` lines. Any other difference is a finding, even with the corpus the same.
- Prove each reader is still reached with a live passage: over the full list's builds, count (a wrapper in the scratch script, not a code change) the calls to each of the 11 functions whose `passage` is not `NO_PASSAGE` and has doors, mouths, an opening, a shaft wall or cuts where the old code had them, and that every corridor's `passage.doors` equals the old `_doors` at the same call (the old code in its own process, from `git show`). Name any reader no full-list build reaches with a live value; the corpus proves nothing for it.
- Check the no-corridor callers see `NO_PASSAGE`: the outdoor dungeon's throat, `shapes.flights.well_gaps` (its map for a corpus Switchback the same as at the step's start) and the survey; run `tests/test_well_drop_survey.py`, `tests/test_stair_geometry.py`, `tests/test_wall_texel.py` and `tests/test_winding_mesh.py` alone (`-n 0`).
- Check no test, script or module outside reads an old name the checks can't see (a name built from a string, a `vars(mb)` read): `grep -rnE "_(opening|mouths|mouths_done|shaft_wall|cuts|reveals|plane_runs|breach_rims|mouth_cache|fall_of|well_rec|well_last|well_measure|grids_key|covers_key|halls_key)\b"` over the repo, read by hand.
- Delete the scratch folder when done.

## Result
✔ dc9b6d4c · corpus 47 of 47 (223 s vs 216 s); 6,494 funnel calls the same old and new, all 11 live; no defect; gate 887 passed, full 8257 passed + P-9-46 flake
