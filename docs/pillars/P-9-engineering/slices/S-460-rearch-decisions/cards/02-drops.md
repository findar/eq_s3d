# 2 — Drop replaced looks and prompt-only slices

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-460-Req-3](../requirements.md#s-460-req-3). Give the task index a dropped state (`[~]`), then set it on every look step 437 found replaced (commit `7a834a61` names what replaced each), and on what is left of S-58, whose prompt words phase 4 removes.

## Done when
- [x] `python scripts/task_status.py` lists no human task that is in neither `LOOKS.md` nor its retire table; `python -m pytest tests/test_task_status.py -q` passes.

## Pitfalls
- A dropped look is not a passed one: never `[x]`. The slices' Close tasks stay open; each still needs its `DESIGN.md` and open items checked.

## Result
✔ 130db146 · 10 passed (test_task_status, test_flow_scripts)
