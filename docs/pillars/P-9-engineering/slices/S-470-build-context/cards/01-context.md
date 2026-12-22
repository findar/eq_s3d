# 1 — The context module, the check and the builder's `ctx`

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
Everything tasks 2 to 5 would otherwise share, so each touches only its own lines ([`design.md`](../design.md#running-the-tasks-side-by-side)): `generators/mesh/context.py` with `BuildContext`, `PassageContext` and `NO_PASSAGE` as [the context](../design.md#the-context) gives them; its line in the part map; `scripts/check_context.py`; `geometry.py`'s import of the three; and `MeshBuilder.__init__` making `self.ctx` with the four aliases ([how the old names keep working](../design.md#how-the-old-names-keep-working); [S-470-Req-1](../requirements.md#s-470-req-1), [S-470-Req-6](../requirements.md#s-470-req-6)). Runs on the step branch `agent/s470`, which the lead makes from master.

## Done when
- [x] `generators/mesh/context.py` holds the two classes and `NO_PASSAGE` as the design writes them, with today's `__init__` comments on their fields; it imports only the standard library; `generators/mesh/__init__.py` still imports nothing.
- [x] `geometry.py` has one new line after its `from .mesh import ...` lines, `from .mesh.context import NO_PASSAGE, BuildContext, PassageContext  # noqa: F401`, a blank line either side.
- [x] `MeshBuilder.__init__` makes `self.ctx = BuildContext()` first, then the store as today, and binds `self._reveals`, `self._breach_rims`, `self._mouth_cache`, `self._plane_runs` to `self.ctx`'s dicts (one line each, the same objects); their old comments go to the fields.
- [x] `python scripts/check_parts.py` is clean: `generators.mesh.context` is in the `generators` part beside the other `generators.mesh` lines, and the known list has no new line.
- [x] `scripts/check_context.py` holds [the trace](../design.md#the-trace)'s table and does what [the check](../design.md#the-check) says. Now: `python scripts/check_context.py passage` exits 1 and names the six and the 11 functions with no `passage` parameter; `python scripts/check_context.py handoffs` exits 1 naming the readers in `rooms` and `openings` (not the `__init__` aliases); `python scripts/check_context.py` lists every old name by part and exits 1; an unknown part exits 2.
- [x] `python -c "import generators.mesh.context"` and `python -c "import generators.geometry"` each succeed in a fresh process.
- [x] `Move:` commits only; `python scripts/equiv.py check --fast` passes before each, with no re-record and no warning that it took over 15% longer than recorded; `python scripts/check_commits.py master..HEAD` finds none bad; quick tier ✔; gate and full: lead batch.

## Pitfalls
- Check the design's trace against the code first (`b9c1ccfe` is the commit it was read from): a reader or writer the table lacks is a question for the lead, not a guess, and goes in the check's table only once the lead agrees.
- `NO_PASSAGE`'s mapping must be read-only (`types.MappingProxyType({})`), its set a `frozenset`, so a write through it raises. Give `PassageContext`'s fields no defaults, so `add_corridor` (task 5) has to give all six, in order.
- The check reads attribute nodes, not names: `geometry.py` binds a module as `_doors` (step 468), which is not the builder's `_doors`.
- The Pages build ships `generators/` whole (`scripts/build_pages.py`, `PY_DIRS`), so the new module needs no line there, and `web/src/browser/worker.ts` none either.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): absolute worktree paths for every edit; commit message from a file in your worktree.

## Result
✔ 2e2c27b2 · 5846 passed; gate and full: lead batch
