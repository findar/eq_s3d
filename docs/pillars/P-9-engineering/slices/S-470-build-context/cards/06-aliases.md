# 6 — The old names go

Index entry: [`tasks.md`](../tasks.md) task 6.

## Goal
With tasks 2 to 5 merged into the step branch, the four aliases task 1 put in `MeshBuilder.__init__` go, so the builder's instance attributes are its store and `ctx` ([how the old names keep working](../design.md#how-the-old-names-keep-working); [S-470-Req-1](../requirements.md#s-470-req-1)). Runs on the step branch `agent/s470`.

## Done when
- [x] `__init__` makes `self.ctx` and the store (`vertices`, `polygons`, `_material_index`, `materials`, `_uv_scale`), nothing else; the `noqa: F401` on `geometry.py`'s context import goes if every name in it is now used.
- [x] `python scripts/check_context.py` (no part) exits 0: no old name anywhere, no attribute set on a builder outside the store and `ctx`, `mesh/context.py` on the standard library only, `NO_PASSAGE` read-only.
- [x] `python scripts/check_mesh.py` exits 0 with 16 methods staying; `python scripts/check_shapes.py` exits 0; `python scripts/check_parts.py` is clean with the known list as long as at the step's start.
- [x] `Move:` commit; `python scripts/equiv.py check --fast` passes before it, with no re-record and no warning that it took over 15% longer than recorded.
- [x] `python scripts/check_commits.py master..agent/s470` finds no bad commit, and every code commit of tasks 1 to 6 is a `Move:`.
- [x] Quick tier ✔ on the step branch's tip; gate, full and the full corpus: the lead's batch before the merge.

## Pitfalls
- If the no-part check names a reader or writer, it is one the trace missed or a task left: fix it in a `Move:` commit here, with the fast corpus first, and say so in the Result.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): commit message from a file in the checkout.

## Result
✔ 778c67ad · quick 5846 passed; check_context 20 of 20 gone; gate, full and full corpus: lead batch
