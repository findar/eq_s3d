# 11 — A fresh session checks the step

Index entry: [`tasks.md`](../tasks.md) task 11.

## Goal
A session that did none of tasks 1 to 10 checks [S-467-Req-1](../requirements.md#s-467-req-1) to [S-467-Req-5](../requirements.md#s-467-req-5) itself, on master after the step branch's merge, over `rearch-phase-5-start..master`. Phase 5 does not close here: its own "Done when" is checked after its last step.

## Done when
- [x] Each line has its command and result in [`archive.md`](../archive.md) "Notes":
  - the full corpus with no re-record, in time: `python scripts/heavy.py run -- python scripts/equiv.py check`;
  - `python scripts/check_mesh.py` exits 0, and `MeshBuilder` keeps a body only for the 23 methods [`design.md`](../design.md#what-stays-on-meshbuilder) lists;
  - `python scripts/check_parts.py` is clean, and its known list is no longer than at `rearch-phase-5-start`;
  - `python scripts/check_commits.py rearch-phase-5-start..master` finds no bad commit, and every commit of tasks 1 to 10 is a `Move:`;
  - one merge into master for tasks 1 to 10 (`git log --merges --first-parent rearch-phase-5-start..master`);
  - the Pages smoke passes (the Pages workflow on GitHub).
- [x] The lead's batch gate and full runs are green, or their failures are the known ones.

## Pitfalls
- Read the moves, not only the checks: for each family, compare every moved function's AST with its method's at `rearch-phase-5-start`, with `self` read as `mb` (a short script in `F:\Dev Projects\eq_s3d-scratch\s467check\`). Any other difference in a body is a finding, even with the corpus the same: code no corpus case reaches (a rare breach, a lavafall, a railed well) is not proven by it.
- Check that each patch the tests make still reaches the moved code: run `tests/test_stair_geometry.py`, `tests/test_covered_floors.py` and `tests/test_transition_rules.py` alone (`-n 0`).

## Result
✔ 64591110 · corpus 47/47 same, fast 38/38 in time; check_mesh, check_parts, check_commits clean; one merge; Pages green; 124 of 126 moved bodies AST-identical, 2 per Decisions; no name lost; full run's 2 failures known (hygiene fixed in 34157be4, y7 timing)
