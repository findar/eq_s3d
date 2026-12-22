# 1 — The package, its part map lines and the method check

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
Everything the family tasks would otherwise share, so each of them touches only its own lines ([`design.md`](../design.md#running-the-tasks-side-by-side)): the package `generators/mesh/` with its nine family modules as stubs, `geometry.py`'s imports of them, their lines in the part map, and `scripts/check_mesh.py` ([S-467-Req-1](../requirements.md#s-467-req-1), [S-467-Req-5](../requirements.md#s-467-req-5)). Runs on the step branch `agent/s467`, which the lead makes from master after tagging `rearch-phase-5-start`.

## Done when
- [x] `generators/mesh/__init__.py` and `pits.py`, `bridges.py`, `floors.py`, `liquids.py`, `features.py`, `stairs.py`, `openings.py`, `corridors.py`, `rooms.py` exist, each with a docstring that names its family and nothing else; `__init__.py` imports none of them.
- [x] `geometry.py` imports the nine at its top (`from .mesh import pits as _pits`, and so on); nothing else in it changes.
- [x] `python scripts/check_parts.py` is clean: the ten modules are in the `generators` part, and the known list has no new line.
- [x] `scripts/check_mesh.py` holds the design's family table and stay list. `python scripts/check_mesh.py pits` exits 1 and names the four pit methods; `python scripts/check_mesh.py` lists all 99 family methods by family and exits 1; a family name it doesn't know is an error.
- [x] `python -c "import generators.mesh.pits"` and `python -c "import generators.geometry"` each succeed in a fresh process.
- [x] `Move:` commits only; `python scripts/equiv.py check --fast` passes before each, with no re-record; quick tier ✔; gate and full: lead batch.

## Pitfalls
- Check the design's table against the code first (`grep -n "    def " generators/geometry.py`): the repo can have moved since it was written. A method the table doesn't place is a question for the lead, not a guess.
- The Pages build ships `generators/` whole (`scripts/build_pages.py`, `PY_DIRS`), so the new folder needs no line there; the page's package list (`web/src/browser/worker.ts`) gets none either, since nothing new is imported.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): commit message from a file in your worktree.

## Result
✔ cbf8dcfa · 5846 passed; gate and full: lead batch
