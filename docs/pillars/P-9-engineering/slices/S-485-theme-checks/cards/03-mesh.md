# 3 — A test holds the world mesh the same with and without a pack of texture sheets

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
[S-485-Req-4](../requirements.md#s-485-req-4) and [S-485-Req-5](../requirements.md#s-485-req-5): [`tests/test_pack_sheet_build.py`](../../../../../../tests/test_pack_sheet_build.py) gains one test, on the module's own fixture `builds`, that reads the world mesh from the build with no pack and from the build with a pack of texture sheets, and holds positions and triangles the same ([`design.md`](../design.md#the-mesh-comparison)). No new build. On the step branch `agent/s485`. One `Move:` commit; the bytes hold because the task edits a test file only.

## Done when
- [ ] The new test takes both archives from `builds` (line 95), reads each one's terrain file with [`core/ter.py`](../../../../../../core/ter.py) (`TerFile.from_bytes`), and holds: the same number of vertices and every position equal, exactly; the same number of triangles and every triangle's three corners equal; every triangle's material name equal. It also holds that there is at least one vertex and one triangle, so an empty mesh can't pass.
- [ ] It compares what the archive holds, not the spec: the bytes come from `arc.get(<the terrain file's name>)` of each build, as the file's other tests read their pictures.
- [ ] It names what it is for in its docstring: phase 4d's rule that a surface look can't move a vertex ([`docs/REARCHITECTURE.md`](../../../../../REARCHITECTURE.md#phase-4d-themes-as-data-and-the-brief), "Three layers").
- [ ] `python scripts/heavy.py run -- python -m pytest tests/test_pack_sheet_build.py -q -n 0 --durations=5` passes: three tests, the two builds made once. The commit body gives the vertex and triangle counts and the module's time before and after (the new test adds a read, not a build).
- [ ] It can fail: in a scratch run, the same comparison between the plain build and a build at another seed fails on the first position that differs. Say how it was shown in the commit body; the scratch code is not committed.
- [ ] The two tests already in the file are not edited, and neither is `_build`, `_write_pack` or `builds`.
- [ ] `git diff --stat` for the commit names only this card's `Owns` and this card's Result. [`archive.md`](../archive.md) "Decisions" says what the test compares, on which builds, and what it does not cover (a themed zone; a pack that replaces every surface).
- [ ] `Move:` commit; `python scripts/heavy.py run -- python scripts/equiv.py check --fast` passes before it, with no re-record; `python scripts/check_commits.py master..HEAD` finds no bad commit.
- [ ] Quick tier: `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`. Gate and full: lead batch.

## Pitfalls
- **If the mesh differs, stop and tell the lead.** The plan says it: that is a finding to report, not a test to loosen. No tolerance, no sorted comparison, no skipped material.
- Reuse the shared build ([`AGENTS.md`](../../../../../../AGENTS.md), "Reuse a shared build"): the module fixture `builds` is the pair the plan asks for, a plain dungeon at seed 7 with no pack and with the fixture pack and a one-sheet pack. Don't add a build.
- `test_nothing_else_changes` (line 121) already holds every archive file but the wall's picture to the same bytes, so the terrain file's bytes are equal today. This test is not that one again: it reads the mesh and names positions and triangles, so it still holds the mesh if that byte comparison is ever narrowed.
- Find the terrain file by its ending in the archive's list (`arc.list_files()`), and hold that there is exactly one; don't write its name out.
- Compare columns as arrays (`TerFile.column`, or the records) with `np.array_equal`, not vertex by vertex in a Python loop.
- A triangle's material is an index into the file's materials: compare the names the indexes point at, and the index too if you like, but the name is what the rule is about.
- The module builds without keys and with its own patched caches; the new test only reads `builds`, so it needs no patch of its own.
- If the corpus differs, the cause is not this task (it edits a test only): stop and report.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): "Two `.eqg` writes are never byte-identical" (compare entries, not whole archives); commit message from a file in your worktree; absolute worktree paths for every edit.

## Result
✔ bf9194aa · quick ✔ 6096 passed; gate and full: lead batch
