# 13 — A fresh session checks the step

Index entry: [`tasks.md`](../tasks.md) task 13.

## Goal
A session that did none of tasks 1 to 12 checks [S-468-Req-1](../requirements.md#s-468-req-1) to [S-468-Req-6](../requirements.md#s-468-req-6) itself, on master after the step branch's merge, over the step's range (from the merge's first parent to master). Phase 5 does not close here: its own "Done when" is checked after its last step.

## Done when
- [x] Each line has its command and result in [`archive.md`](../archive.md) "Notes":
  - the full corpus with no re-record, in time: `python scripts/heavy.py run -- python scripts/equiv.py check`;
  - `python scripts/check_shapes.py` exits 0, and `python scripts/check_mesh.py` exits 0 with 16 methods staying;
  - `python scripts/check_parts.py` is clean, its known list 66 lines, changed from the step's start by exactly the seven lines [the part map](../design.md#the-part-map) names;
  - `python scripts/check_commits.py <start>..master` finds no bad commit, and every code commit of tasks 1 to 12 is a `Move:`;
  - one merge into master for tasks 1 to 12 (`git log --merges --first-parent <start>..master`);
  - the Pages smoke passes (the Pages workflow on GitHub for the merge).
- [x] The lead's batch gate and full runs are green, or their failures are known ones.

## Pitfalls
- Read the moves, not only the checks. For each module, compare every moved definition's AST with its old form at the step's start (a short script in `F:\Dev Projects\eq_s3d-scratch\s468check\`), allowing only [the module style](../design.md#the-module-style)'s re-wirings: a call through `MeshBuilder` or `cls` to a `routes` function, `classmethod` and `staticmethod` dropped, an in-body import re-pointed, and `_vertical_block`'s and `_well_share`'s one more `.parent`. Any other difference is a finding, even with the corpus the same: code no corpus case reaches (a railed well, a giant's pit ramp, a hidden back door) is not proven by it.
- Check every name the step moved still resolves on its old module to the same object (rule 6), private ones included, across every file that reads it: tests, scripts, mesh modules.
- Check that each patch still reaches its reader: run `tests/test_stair_geometry.py`, `tests/test_well_drop_survey.py` and `tests/test_geometry_feature_tops.py` alone (`-n 0`), and read the patch lines against [the patches](../design.md#the-patches).
- Check the classifier: `passage_shape(c, rooms)` against the old `connector_record` and `stair_shape` (from the step's start, loaded from `git show`) over every corridor of the full list's builds; they must agree field for field.
- Delete the scratch folder when done.

## Result
Checks ✔ (archive Notes): corpus 47/47 the same, 217 s vs 216 s; no defect found, nothing fixed. Lead's batch on `5edfc929`: gate exit 0 (1399 s), full exit 1 (3880 s): 8256 passed, 1 failed, the known `test_y7_recipe_textures_add_at_most_2s` timing test, which passes alone (24.6 s).
