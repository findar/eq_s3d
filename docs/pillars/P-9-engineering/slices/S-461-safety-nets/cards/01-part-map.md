# 1 — The part map and the import checker

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-461-Req-2](../requirements.md#s-461-req-2). Name a part for each of the 141 modules, by the [target table](../../../../../REARCHITECTURE.md#target-shape) and its listed knots, and check every import, including those inside functions, against it. Record today's violations; the list may only shrink, so an entry that no longer happens also fails.

## Done when
- [x] `python scripts/check_parts.py` exits 0 on master and prints the count of recorded violations.
- [x] With one new violation added it exits 1 (a test proves it on a small made-up tree); a module with no part exits 1.
- [x] quick tier ✔; gate and full: lead batch.

## Pitfalls
- Relative imports (`from .x import y`, `from . import x`) must resolve to modules, not to the package.
- `TYPE_CHECKING` imports count too: they still tie the parts.

## Result
✔ 8c42a36e · quick ✔ 6140 passed (7 failures, the same without this change); gate and full: lead batch
