# 1 — The package, its part map lines and the check

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
Everything the move tasks would otherwise share, so each touches only its own lines ([`design.md`](../design.md#running-the-tasks-side-by-side)): the package `generators/shapes/` with its ten modules as stubs, one placeholder import line per module in `geometry.py`, their lines in the part map, `scripts/check_shapes.py`, and `check_mesh.py`'s list of what stays ([S-468-Req-1](../requirements.md#s-468-req-1), [S-468-Req-6](../requirements.md#s-468-req-6)). Runs on the step branch `agent/s468`, which the lead makes from master.

## Done when
- [x] `generators/shapes/__init__.py` and `routes.py`, `tops.py`, `measures.py`, `flights.py`, `doors.py`, `spirals.py`, `bridges.py`, `pits.py`, `stairs.py`, `passages.py` exist, each with a docstring that says what it will hold and nothing else; `__init__.py` imports none of them.
- [x] `geometry.py` has, after its `from .mesh import ...` lines, one line per shapes module that will feed it (`from .shapes import routes as _routes  # noqa: F401`, and so on for `tops`, `flights`, `doors`, `spirals`, `bridges`, `pits`, `stairs`), a blank line between each two; nothing else in it changes.
- [x] `python scripts/check_parts.py` is clean: the eleven modules are in the `shapes` part, and the known list has no new line.
- [x] `scripts/check_shapes.py` holds the design's table ([what moves where](../design.md#what-moves-where), with each relocated name's old module) and does what [the check](../design.md#the-check) says. `python scripts/check_shapes.py routes` exits 1 and names the seven; `python scripts/check_shapes.py` lists every name by module and exits 1; a module name it doesn't know is an error (exit 2), as `check_mesh.py`'s family names are.
- [x] `scripts/check_mesh.py` lists the seven statics (`_waypoint_zs`, `_leg_ends`, `_bend_square`, `_seam_leg`, `_wall_point`, `_seg_len`, `_door_planes`) as moved to shapes, not staying; `python scripts/check_mesh.py` exits 0 both while they still have bodies and after.
- [x] `python -c "import generators.shapes.routes"` and `python -c "import generators.geometry"` each succeed in a fresh process.
- [x] `Move:` commits only; `python scripts/equiv.py check --fast` passes before each, with no re-record; quick tier ✔; gate and full: lead batch.

## Pitfalls
- Check the design's table against the code first: the repo can have moved since `4991c748`. A name the table places that `geometry.py` no longer defines, or a new top-level name in a moved range, is a question for the lead, not a guess.
- The part map's `shapes` part lists `generators.routing` and `generators.outline` already; add the new lines there, sorted, with one comment on the package line.
- The Pages build ships `generators/` whole (`scripts/build_pages.py`, `PY_DIRS`), so the new folder needs no line there; the page's package list (`web/src/browser/worker.ts`) gets none either.
- `check_shapes.py` imports `generators.geometry` only for the identity checks, after the AST checks, so a broken import shows as one clear line.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): commit message from a file in your worktree.

## Result
✔ 83329e54 · 5846 passed; gate and full: lead batch
