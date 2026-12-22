# 1 — The package and its part map lines

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
Everything the moves would otherwise share, so each touches only its own lines ([`design.md`](../design.md#running-the-tasks-side-by-side)): the package `generators/mesh/passage/` with `__init__.py` and its 16 modules, empty but for a docstring; their 17 lines in the part map; and `geometry.py`'s 16 import lines ([the layout](../design.md#the-layout); [S-471-Req-7](../requirements.md#s-471-req-7)). Runs on the step branch `agent/s471`, which the lead makes from master after [step 470](../../S-470-build-context/tasks.md) closes.

## Done when
- [x] `generators/mesh/passage/__init__.py` says what the package is (a passage is a body plus modifiers; one module per part; the funnel in `route.py`; [`design.md`](../design.md#the-layout)'s table in short) and, like `generators/mesh/__init__.py`, imports none of its modules.
- [x] The 16 modules exist: `route`, `straight`, `rough`, `winding`, `stair`, `ladder`, `bridge`, `bends`, `seam`, `junction`, `mouth`, `door_ends`, `reveal`, `opening`, `hidden`, `end_wall`. Each holds a docstring whose first line names its part and role (body, modifier per leg, per end or between passages, the route's, the funnel), then the module style (the builder first as `mb`; `geometry`'s names read inside the bodies; the builder's methods called through `mb.`), and `from __future__ import annotations`; nothing else. Each move task adds its own imports.
- [x] `geometry.py` has 16 new lines after `from .mesh.context import ...`, one per module in the order above or alphabetical, each `from .mesh.passage import <module> as _part_<module>  # noqa: F401`, a blank line either side.
- [x] `scripts/parts.toml` lists `generators.mesh.passage` and its 16 modules in the `generators` part, beside the other `generators.mesh` lines, with a comment on the package line ("a passage's parts and its funnel (phase 5 step 4)"). `python scripts/check_parts.py` is clean and its known list has no new line.
- [x] `python -c "import generators.geometry"`, `python -c "import generators.mesh.passage.route"` and `python -c "import generators.outdoor_dungeon"` each succeed in a fresh process; `python -m pytest tests/test_hygiene.py -q -n 0` passes (it resolves relative imports; `from .mesh.passage import ...` must not read as a deleted cave module).
- [x] `Move:` commits only; `python scripts/equiv.py check --fast` passes before each, with no re-record and no warning that it took over 15% longer than recorded; `python scripts/check_commits.py master..HEAD` finds none bad; quick tier ✔; gate and full: lead batch.

## Pitfalls
- Check [`design.md`](../design.md#the-trace)'s trace against the code first (`dc9b6d4c` is the commit it was read from; step 470's close may have moved lines). A part the table lacks, or a function it misplaces, is a question for the lead, not a guess.
- The `_part_` prefix is on purpose: `_seam` is a `MeshBuilder` method, and `_doors`, `_routes`, `_stairs`, `_bridges` and `_pits` already name modules in `geometry.py` ([step 468 decision](../../S-468-shapes/archive.md#decisions), task 1).
- An empty module that imports `NO_PASSAGE` would be an unused import to ruff: leave the imports to the tasks that use them.
- The Pages build ships `generators/` whole (`scripts/build_pages.py` walks it with `rglob`), so the package needs no line there.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): absolute worktree paths for every edit; commit message from a file in your worktree.

## Result
✔ 55f08a9a · quick ✔ 5846 passed; gate and full: lead batch
