# 1 — Record the decisions and the priority

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-460-Req-1](../requirements.md#s-460-req-1). Mark D-1 to D-7 decided in the plan's table; add the priority and change G-3 to "made from controls".

## Done when
- [x] `grep -c "Decided" docs/REARCHITECTURE.md` counts all seven rows; `grep -n "priority-0" GOALS.md` finds the priority; `python scripts/check_links.py` 0 broken.

## Pitfalls
- `GOALS.md` is the owner's: edit only what the owner said yes to.

## Result
✔ 130db146
