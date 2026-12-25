# 2 — Every in-flight row settled

Index entry: [`tasks.md`](../tasks.md) task 2. The lead's, in the MAIN checkout.

## Goal
[S-490-Req-3](../requirements.md#s-490-req-3): the trackers say what is true. Four independent checkers read the rows against the code on 2026-12-24 and 2026-12-25; the lead applies their verdicts, each with its proof.

## Done when
- [ ] Each of the 42 rows is one of: moved to "Fixed" with the step and commit that fixed it; `open`, reworded to what is left; `parked` with its kind; or in flight under a step with an open task.
- [ ] `ROADMAP.md` "In flight" is a short list of the live steps and nothing else.
- [ ] Live slices' entries carry the new bullets where they need them (S-424, S-426, S-427). S-408 is dropped or reopened, with the reason in its archive.
- [ ] Other lines the checkers found untrue are corrected: [P-9-1](../../../OPEN.md#p-9-1) (there is a workflow folder), the client's doors in `docs/GUIDE.md` and P-3's `PLAN.md` (a door opened in the client on 2026-12-12), and `README.md`'s lines on stock models.
- [ ] `python scripts/task_status.py --check` reports nothing but another session's slices; `python scripts/open_summary.py --check`, `python scripts/roadmap_slices.py --check` and `python scripts/check_links.py` are clean.

## Pitfalls
- An item is fixed only when the code shows it, not because its step closed.

## Result
✔ this commit: the 42 rows settled (27 fixed, 4 overtaken, 4 built and waiting on their step's look, 7 still there and reworded), ten more that were built but still listed; `task_status.py --check` went from 94 problems to 3, all in steps 419 and 421
